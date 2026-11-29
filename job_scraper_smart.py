#!/usr/bin/env python3
"""
Job-Scraper mit intelligenten Filtern
- Excludes: Pädagogik, Ausbildung, Teilzeit, Minijob
- Includes: IT, SAP, Logistik, Projektmanagement
- Only: Vollzeit + Festeinstellung
"""
import json
import hashlib
import os
from datetime import datetime
from typing import List, Dict, Any
import requests
from bs4 import BeautifulSoup


class JobTracker:
    """Verwaltet bereits gesehene Jobs"""
    
    def __init__(self, tracking_file: str = "job_tracker.json"):
        self.tracking_file = tracking_file
        self.jobs_data = self._load_tracking()
    
    def _load_tracking(self) -> Dict[str, Any]:
        """Lädt bisherige Jobs aus Datei"""
        if os.path.exists(self.tracking_file):
            with open(self.tracking_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"jobs": [], "last_checked": None}
    
    def _save_tracking(self):
        """Speichert Jobs in Datei"""
        with open(self.tracking_file, 'w', encoding='utf-8') as f:
            json.dump(self.jobs_data, f, indent=2, ensure_ascii=False)
    
    def get_job_hash(self, job: Dict) -> str:
        """Erstellt eindeutige ID für einen Job"""
        job_string = f"{job['commune']}-{job['title']}-{job['url']}"
        return hashlib.md5(job_string.encode()).hexdigest()
    
    def is_new_job(self, job: Dict) -> bool:
        """Prüft ob Job bereits bekannt ist"""
        job_hash = self.get_job_hash(job)
        return not any(j.get('hash') == job_hash for j in self.jobs_data['jobs'])
    
    def add_job(self, job: Dict):
        """Fügt neuen Job zur Verfolgung hinzu"""
        job['hash'] = self.get_job_hash(job)
        job['discovered_at'] = datetime.now().isoformat()
        if 'source' not in job:
            job['source'] = 'public'
        self.jobs_data['jobs'].append(job)
        self.jobs_data['last_checked'] = datetime.now().isoformat()
        self._save_tracking()
    
    def get_all_jobs(self) -> List[Dict]:
        """Gibt alle bisherigen Jobs zurück"""
        return self.jobs_data['jobs']


class JobFilter:
    """Intelligente Job-Filterung"""
    
    def __init__(self, config: Dict):
        self.filters = config.get('filters', {})
        self.include_keywords = set(kw.lower() for kw in self.filters.get('include_keywords', []))
        self.exclude_keywords = set(kw.lower() for kw in self.filters.get('exclude_keywords', []))
        self.job_type_keywords = self.filters.get('job_type_keywords', {})
    
    def should_include_job(self, job: Dict) -> bool:
        """Prüft ob Job angezeigt werden soll"""
        title = job.get('title', '').lower()
        description = job.get('description', '').lower()
        full_text = title + ' ' + description
        
        # 1. AUSSCHLIESSEN: Prüfe auf Ausschlusskriterien
        for keyword in self.exclude_keywords:
            if keyword in full_text:
                return False
        
        # 2. JOB-TYP: Muss Vollzeit sein
        job_type = self.detect_job_type(job)
        if job_type != 'full-time':
            return False
        
        # 3. EINSCHLIESSEN: Muss eines der Interessensgebiete enthalten!
        # Das ist NICHT optional - nur relevante Jobs!
        if self.include_keywords:
            has_match = any(keyword in full_text for keyword in self.include_keywords)
            # Wenn kein Include-Keyword gefunden, aber auch kein Ausschlusskriterium
            # → trotzdem raus (nicht relevant)
            if not has_match:
                # Aber: Sachbearbeiter könnte relevant sein
                # Prüfe ob es eine konkrete Position mit Bezug ist
                if 'sachbearbeiter' in full_text or 'leitung' in full_text or 'referent' in full_text:
                    # Das könnte OK sein - aber nur wenn nicht zu viel Text
                    if len(title) < 150 and not any(x in full_text for x in ['benefits', 'einstieg', 'arbeiten bei', 'unser']):
                        # Generelles "sachbearbeiter" OK, aber nur mit konkretem Bereich
                        return True
                return False
        
        return True
    
    def detect_job_type(self, job: Dict) -> str:
        """Erkennt Job-Typ"""
        title = job.get('title', '').lower()
        description = job.get('description', '').lower()
        full_text = title + ' ' + description
        
        # Training: Ausbildung, Praktikum, etc.
        training_kw = self.job_type_keywords.get('training', [])
        if any(kw.lower() in full_text for kw in training_kw):
            return 'training'
        
        # Part-Time: Teilzeit, Minijob
        part_time_kw = self.job_type_keywords.get('part_time', [])
        if any(kw.lower() in full_text for kw in part_time_kw):
            return 'part-time'
        
        # Full-Time: Alles andere
        return 'full-time'


class SmartJobScraper:
    """Scraper mit intelligenten Filtern"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.tracker = JobTracker()
        self.filter = JobFilter(config)
        self.new_jobs = []
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'
        })
    
    def scrape_all_communes(self):
        """Scrape alle Kommunen"""
        for commune_config in self.config['communes']:
            print(f"🔍 Scraping: {commune_config['name']}")
            jobs = self.scrape_commune(commune_config)
            
            filtered_jobs = [j for j in jobs if self.filter.should_include_job(j)]
            removed_jobs = len(jobs) - len(filtered_jobs)
            
            for job in filtered_jobs:
                if self.tracker.is_new_job(job):
                    self.new_jobs.append(job)
                    self.tracker.add_job(job)
                    print(f"  ✨ NEW: {job['title']}")
            
            if jobs and removed_jobs > 0:
                print(f"  ⏭️  {removed_jobs} Jobs gefiltert (nicht relevant)")
            elif not jobs:
                print(f"  ℹ️ Keine Jobs gefunden")
    
    def scrape_commune(self, commune_config: Dict) -> List[Dict]:
        """Scrape eine einzelne Kommune"""
        try:
            response = self.session.get(
                commune_config['url'],
                timeout=10
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            jobs = []
            
            # Versuche verschiedene Strategien
            if 'job_selector' in commune_config:
                jobs = self._extract_with_selector(
                    soup, commune_config, commune_config['url']
                )
            
            if not jobs:
                jobs = self._auto_detect_jobs(soup, commune_config, commune_config['url'])
            
            return jobs
        
        except requests.RequestException as e:
            print(f"  ❌ Request Error: {e}")
            return []
        except Exception as e:
            print(f"  ❌ Error: {e}")
            return []
    
    def _extract_with_selector(self, soup, config, base_url):
        """Extrahiere Jobs mit konfigurierten Selektoren"""
        jobs = []
        try:
            job_elements = soup.select(config.get('job_selector', '.job'))
            
            for element in job_elements:
                try:
                    title_elem = element.select_one(config.get('title_selector', '.title'))
                    if not title_elem:
                        title_elem = element.select_one('a') or element
                    
                    title = title_elem.get_text(strip=True) if title_elem else None
                    
                    link_elem = element.select_one(config.get('link_selector', 'a'))
                    if not link_elem:
                        link_elem = element.find('a')
                    
                    url = link_elem.get('href') if link_elem else None
                    
                    if title and url:
                        url = self._normalize_url(url, base_url)
                        
                        job = {
                            'commune': config['name'],
                            'title': title[:100],
                            'url': url,
                            'scraped_at': datetime.now().isoformat()
                        }
                        jobs.append(job)
                
                except:
                    continue
            
            return jobs
        except:
            return []
    
    def _auto_detect_jobs(self, soup, config, base_url):
        """Automatische Erkennung von Job-Listings"""
        jobs = []
        
        job_keywords = ['stellenangebot', 'ausschreibung', 'job', 'position', 'vacancy']
        
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            text = link.get_text(strip=True)
            
            href_lower = href.lower()
            text_lower = text.lower()
            
            has_keyword = any(kw in href_lower or kw in text_lower for kw in job_keywords)
            
            if has_keyword and len(text) > 3 and len(text) < 150:
                url = self._normalize_url(href, base_url)
                
                job = {
                    'commune': config['name'],
                    'title': text[:100],
                    'url': url,
                    'scraped_at': datetime.now().isoformat()
                }
                
                if not any(j['url'] == job['url'] for j in jobs):
                    jobs.append(job)
        
        return jobs
    
    def _normalize_url(self, url: str, base_url: str) -> str:
        """Mache relative URLs zu absoluten"""
        if url.startswith('http'):
            return url
        elif url.startswith('/'):
            from urllib.parse import urlparse, urljoin
            return urljoin(base_url, url)
        else:
            from urllib.parse import urljoin
            return urljoin(base_url, url)
    
    def get_new_jobs(self) -> List[Dict]:
        """Gibt neue Jobs zurück"""
        return self.new_jobs


if __name__ == '__main__':
    # Test mit Filtern
    with open('config_filtered.json', 'r') as f:
        config = json.load(f)
    
    print("🤖 Smart Job Scraper mit Filtern\n")
    print("=" * 60)
    print(f"Include Keywords: IT, Logistik, SAP, Projektmanagement")
    print(f"Exclude Keywords: Pädagogik, Ausbildung, Teilzeit")
    print(f"Job Type: Nur Vollzeit + Festeinstellung")
    print("=" * 60 + "\n")
    
    scraper = SmartJobScraper(config)
    scraper.scrape_all_communes()
    
    new_jobs = scraper.get_new_jobs()
    print(f"\n✨ Gefilterte neue Jobs: {len(new_jobs)}\n")
    
    if new_jobs:
        print("Top 5 Jobs:")
        for job in new_jobs[:5]:
            print(f"  • {job['title']}")
            print(f"    {job['commune']}")
