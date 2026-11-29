#!/usr/bin/env python3
"""
Verbesserter Job-Scraper mit flexibleren Selektoren
"""
import json
import hashlib
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import requests
from bs4 import BeautifulSoup
import re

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
        self.jobs_data['jobs'].append(job)
        self.jobs_data['last_checked'] = datetime.now().isoformat()
        self._save_tracking()
    
    def get_all_jobs(self) -> List[Dict]:
        """Gibt alle bisherigen Jobs zurück"""
        return self.jobs_data['jobs']


class JobScraper:
    """Verbesserte Job-Scraping mit flexiblen Selektoren"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.tracker = JobTracker()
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
            
            for job in jobs:
                if self.tracker.is_new_job(job):
                    self.new_jobs.append(job)
                    self.tracker.add_job(job)
                    print(f"  ✨ NEW: {job['title']}")
            
            if not jobs:
                print(f"  ℹ️ Keine Jobs gefunden")
    
    def scrape_commune(self, commune_config: Dict) -> List[Dict]:
        """Scrape eine einzelne Kommune mit flexibler Erkennung"""
        try:
            response = self.session.get(
                commune_config['url'],
                timeout=10
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            jobs = []
            
            # Versuche verschiedene Strategien
            # Strategy 1: Verwende konfigurierte Selektoren
            if 'job_selector' in commune_config:
                jobs = self._extract_with_selector(
                    soup, commune_config, commune_config['url']
                )
            
            # Strategy 2: Fallback - automatische Erkennung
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
                    # Versuche Title zu finden
                    title_elem = element.select_one(config.get('title_selector', '.title'))
                    if not title_elem:
                        # Fallback: erste Link oder Text
                        title_elem = element.select_one('a') or element
                    
                    title = title_elem.get_text(strip=True) if title_elem else None
                    
                    # Versuche URL zu finden
                    link_elem = element.select_one(config.get('link_selector', 'a'))
                    if not link_elem:
                        link_elem = element.find('a')
                    
                    url = link_elem.get('href') if link_elem else None
                    
                    if title and url:
                        # Normalize URL
                        url = self._normalize_url(url, base_url)
                        
                        job = {
                            'commune': config['name'],
                            'title': title[:100],
                            'url': url,
                            'scraped_at': datetime.now().isoformat()
                        }
                        jobs.append(job)
                
                except Exception as e:
                    continue
            
            return jobs
        except:
            return []
    
    def _auto_detect_jobs(self, soup, config, base_url):
        """Automatische Erkennung von Job-Listings"""
        jobs = []
        
        # Suche nach Links, die "stellenangebot", "ausschreibung", "job" enthalten
        job_keywords = ['stellenangebot', 'ausschreibung', 'job', 'position', 'vacancy']
        
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            text = link.get_text(strip=True)
            
            # Prüfe ob Link zu Job-Seite führt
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
                
                # Prüfe auf Duplikate
                if not any(j['url'] == job['url'] for j in jobs):
                    jobs.append(job)
        
        return jobs
    
    def _normalize_url(self, url: str, base_url: str) -> str:
        """Mache relative URLs zu absoluten"""
        if url.startswith('http'):
            return url
        elif url.startswith('/'):
            # Extrahiere Domain aus base_url
            from urllib.parse import urlparse, urljoin
            return urljoin(base_url, url)
        else:
            from urllib.parse import urljoin
            return urljoin(base_url, url)
    
    def get_new_jobs(self) -> List[Dict]:
        """Gibt neue Jobs zurück"""
        return self.new_jobs


if __name__ == '__main__':
    # Test
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    scraper = JobScraper(config)
    scraper.scrape_all_communes()
    
    print(f"\n✨ Gesamt neue Jobs: {len(scraper.get_new_jobs())}")
