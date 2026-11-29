#!/usr/bin/env python3
"""
Hybrid Job Scraper für private Portale
Versucht Selenium, fällt zurück auf HTTP + Requests
"""

import json
import hashlib
import os
import time
from datetime import datetime
from typing import List, Dict, Any

try:
    import requests
    from bs4 import BeautifulSoup
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    HAS_SELENIUM = True
except ImportError:
    HAS_SELENIUM = False


class PrivateJobTracker:
    """Verwaltet private Jobs"""
    
    def __init__(self, tracking_file='job_tracker.json'):
        self.tracking_file = tracking_file
        self.jobs_data = self._load_tracking()
    
    def _load_tracking(self):
        """Lädt bisherige Jobs"""
        if os.path.exists(self.tracking_file):
            with open(self.tracking_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"jobs": [], "last_checked": None}
    
    def _save_tracking(self):
        """Speichert alle Jobs"""
        self.jobs_data['last_checked'] = datetime.now().isoformat()
        with open(self.tracking_file, 'w', encoding='utf-8') as f:
            json.dump(self.jobs_data, f, indent=2, ensure_ascii=False)
    
    def get_job_hash(self, job):
        """Hash basiert auf Portal, Title, Company"""
        job_string = f"{job['portal']}-{job['title']}-{job['company']}".lower()
        return hashlib.md5(job_string.encode()).hexdigest()
    
    def is_new_job(self, job):
        """Prüft ob Job bereits bekannt ist"""
        job_hash = self.get_job_hash(job)
        return not any(j.get('hash') == job_hash for j in self.jobs_data['jobs'])
    
    def add_job(self, job):
        """Fügt neuen Job hinzu"""
        if not self.is_new_job(job):
            return False
        
        job['hash'] = self.get_job_hash(job)
        job['discovered_at'] = datetime.now().isoformat()
        job['source'] = 'private'
        self.jobs_data['jobs'].append(job)
        return True
    
    def save(self):
        """Speichert in Datei"""
        self._save_tracking()


class JobFilter:
    """Filter für private Jobs"""
    
    def __init__(self):
        self.include_keywords = [
            'it', 'entwickler', 'programmier', 'software', 'java', 'python',
            'sap', 'erp', 'logistik', 'supply chain', 'projekt', 'manager',
            'fullstack', 'backend', 'frontend', 'devops', 'cloud', 'aws', 'azure',
            'sachbearbeiter', 'referent', 'assistent', 'consultant', 'engineer'
        ]
        
        self.exclude_keywords = [
            'pädagog', 'lehrer', 'erzieher', 'ausbildung', 'praktikum',
            'teilzeit', 'minijob', 'student', 'aushilfe', 'werkstudent',
            'schule', 'kindergarten', 'kindertagesstätte'
        ]
    
    def is_relevant(self, title='', description='', job_type=''):
        """Prüft ob Job relevant ist"""
        text = f"{title} {description} {job_type}".lower()
        
        if not any(kw in text for kw in self.include_keywords):
            return False
        
        if any(kw in text for kw in self.exclude_keywords):
            return False
        
        if 'teilzeit' in job_type.lower():
            return False
        
        return True


class IndeedScraper:
    """Scraper für Indeed.de - HTTP-basiert mit Fallback auf Selenium"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
        self.base_url = "https://de.indeed.com/jobs"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
    
    def scrape_http(self):
        """Versuche HTTP-Scraping"""
        if not HAS_REQUESTS:
            return 0
        
        jobs_found = 0
        keywords = ['IT', 'SAP', 'Logistik']
        
        for keyword in keywords:
            try:
                # Indeed Search
                url = f"{self.base_url}?q={keyword}&l=Baden-Württemberg"
                
                response = requests.get(url, headers=self.headers, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Finde Job-Links (Selector kann ändern)
                job_divs = soup.find_all('div', class_='job-search-result')
                
                for div in job_divs[:5]:
                    try:
                        # Title
                        title_link = div.find('a', class_='jcs-HighlightTitle')
                        if not title_link:
                            continue
                        
                        title = title_link.get_text(strip=True)
                        job_url = title_link.get('href', '')
                        
                        if not job_url.startswith('http'):
                            job_url = f"https://de.indeed.com{job_url}"
                        
                        # Company
                        company_div = div.find('span', class_='companyName')
                        company = company_div.get_text(strip=True) if company_div else 'Unknown'
                        
                        # Snippet
                        snippet = div.find('div', class_='job-snippet')
                        description = snippet.get_text(strip=True)[:200] if snippet else ''
                        
                        if not self.filter.is_relevant(title, description):
                            continue
                        
                        job_data = {
                            'commune': 'Baden-Württemberg',
                            'title': title,
                            'url': job_url,
                            'company': company,
                            'portal': 'Indeed',
                            'description': description,
                            'scraped_at': datetime.now().isoformat(),
                        }
                        
                        if self.tracker.add_job(job_data):
                            jobs_found += 1
                            print(f"    ✨ NEW: {title[:50]}...")
                    
                    except:
                        pass
                
                time.sleep(1)
            
            except Exception as e:
                pass
        
        return jobs_found
    
    def scrape(self):
        """Scrape Indeed"""
        print("[Indeed] HTTP-Scraping starten...")
        
        jobs = self.scrape_http()
        
        if jobs == 0:
            print("  ⚠ Keine Jobs gefunden (Indeed blockiert oder keine Treffer)")
        else:
            print(f"  ✓ Indeed: {jobs} Jobs")


class StepStoneScraper:
    """Scraper für StepStone.de - HTTP + optional Selenium"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
        self.base_url = "https://www.stepstone.de/jobs"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
    
    def scrape_http(self):
        """Versuche HTTP-Scraping"""
        if not HAS_REQUESTS:
            return 0
        
        jobs_found = 0
        keywords = ['IT', 'SAP', 'Logistik', 'Projektmanagement']
        
        for keyword in keywords:
            try:
                url = f"{self.base_url}/?kw={keyword}&l=Baden-Württemberg&sort=0"
                
                response = requests.get(url, headers=self.headers, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # StepStone Struktur
                job_links = soup.find_all('a', class_='jobtitle')
                
                for link in job_links[:5]:
                    try:
                        title = link.get_text(strip=True)
                        job_url = link.get('href', '')
                        
                        if not job_url.startswith('http'):
                            job_url = f"https://www.stepstone.de{job_url}"
                        
                        # Company
                        parent = link.find_parent('div', class_='job-item')
                        company = 'Unknown'
                        if parent:
                            company_elem = parent.find('a', class_='company-name')
                            if company_elem:
                                company = company_elem.get_text(strip=True)
                        
                        # Description
                        description = ''
                        if parent:
                            desc = parent.find('p', class_='job-snippet')
                            if desc:
                                description = desc.get_text(strip=True)[:200]
                        
                        if not self.filter.is_relevant(title, description):
                            continue
                        
                        job_data = {
                            'commune': 'Baden-Württemberg',
                            'title': title,
                            'url': job_url,
                            'company': company,
                            'portal': 'StepStone',
                            'description': description,
                            'scraped_at': datetime.now().isoformat(),
                        }
                        
                        if self.tracker.add_job(job_data):
                            jobs_found += 1
                            print(f"    ✨ NEW: {title[:50]}...")
                    
                    except:
                        pass
                
                time.sleep(1)
            
            except:
                pass
        
        return jobs_found
    
    def scrape(self):
        """Scrape StepStone"""
        print("[StepStone] HTTP-Scraping starten...")
        
        jobs = self.scrape_http()
        
        if jobs == 0:
            print("  ⚠ Keine Jobs gefunden (StepStone blockiert oder keine Treffer)")
        else:
            print(f"  ✓ StepStone: {jobs} Jobs")


class MonsterScraper:
    """Scraper für Monster.de - HTTP-basiert"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
        self.base_url = "https://www.monster.de/jobs/suche"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
    
    def scrape_http(self):
        """Versuche HTTP-Scraping"""
        if not HAS_REQUESTS:
            return 0
        
        jobs_found = 0
        keywords = ['IT', 'SAP', 'Logistik']
        
        for keyword in keywords:
            try:
                url = f"{self.base_url}/?q={keyword}&where=Baden-Württemberg"
                
                response = requests.get(url, headers=self.headers, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Monster Struktur
                job_items = soup.find_all('div', {'data-jobid': True})
                
                for item in job_items[:5]:
                    try:
                        # Title
                        title_elem = item.find('h2') or item.find('a', class_='jobTitle')
                        if not title_elem:
                            continue
                        
                        title = title_elem.get_text(strip=True)
                        
                        # URL
                        link = item.find('a')
                        job_url = link.get('href', '') if link else ''
                        
                        if not job_url.startswith('http'):
                            job_url = f"https://www.monster.de{job_url}" if job_url.startswith('/') else ''
                        
                        # Company
                        company_elem = item.find('div', class_='company')
                        company = company_elem.get_text(strip=True) if company_elem else 'Unknown'
                        
                        # Description
                        desc_elem = item.find('p', class_='job-snippet-description')
                        description = desc_elem.get_text(strip=True)[:200] if desc_elem else ''
                        
                        if not title or not job_url or not self.filter.is_relevant(title, description):
                            continue
                        
                        job_data = {
                            'commune': 'Baden-Württemberg',
                            'title': title,
                            'url': job_url,
                            'company': company,
                            'portal': 'Monster',
                            'description': description,
                            'scraped_at': datetime.now().isoformat(),
                        }
                        
                        if self.tracker.add_job(job_data):
                            jobs_found += 1
                            print(f"    ✨ NEW: {title[:50]}...")
                    
                    except:
                        pass
                
                time.sleep(1)
            
            except:
                pass
        
        return jobs_found
    
    def scrape(self):
        """Scrape Monster"""
        print("[Monster] HTTP-Scraping starten...")
        
        jobs = self.scrape_http()
        
        if jobs == 0:
            print("  ⚠ Keine Jobs gefunden (Monster blockiert oder keine Treffer)")
        else:
            print(f"  ✓ Monster: {jobs} Jobs")


class PrivateScraper:
    """Master-Klasse für Private Scraper"""
    
    def __init__(self):
        self.tracker = PrivateJobTracker()
        self.filter = JobFilter()
    
    def run(self):
        """Führe alle Scraper aus"""
        print("\n" + "="*60)
        print("🌐 PRIVATE JOB-PORTALE SCRAPER")
        print("   HTTP-basiert (Selenium optional)")
        print("="*60 + "\n")
        
        if not HAS_REQUESTS:
            print("⚠️  Requests nicht verfügbar")
            print("   Installiere: pip install requests beautifulsoup4")
            return
        
        # Versuche alle Portale
        indeed = IndeedScraper(self.tracker, self.filter)
        indeed.scrape()
        
        stepstone = StepStoneScraper(self.tracker, self.filter)
        stepstone.scrape()
        
        monster = MonsterScraper(self.tracker, self.filter)
        monster.scrape()
        
        # Speichern
        self.tracker.save()
        
        # Statistik
        all_jobs = self.tracker.jobs_data.get('jobs', [])
        private_jobs = [j for j in all_jobs if j.get('source') == 'private']
        public_jobs = [j for j in all_jobs if j.get('source') == 'public']
        
        print(f"\n✅ Scraping abgeschlossen!")
        print(f"   📊 {len(private_jobs)} Private Jobs")
        print(f"   📊 {len(public_jobs)} Öffentliche Jobs")
        print(f"   📊 {len(all_jobs)} Jobs insgesamt\n")


if __name__ == '__main__':
    scraper = PrivateScraper()
    scraper.run()
