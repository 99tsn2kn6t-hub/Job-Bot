"""
Verbesserte Scraper für private Job-Portale mit Multiple Strategies
"""

import requests
import json
import re
from datetime import datetime
from bs4 import BeautifulSoup
from urllib.parse import urlencode
import hashlib
import time

class PrivateJobTracker:
    def __init__(self, file='job_tracker.json'):
        self.file = file
        self.load()
    
    def load(self):
        try:
            with open(self.file, 'r') as f:
                data = json.load(f)
                self.jobs = data.get('jobs', [])
                self.last_checked = data.get('last_checked', '')
        except:
            self.jobs = []
            self.last_checked = ''
    
    def add_job(self, title, url, company, portal, description='', location=''):
        """Fügt einen privaten Job hinzu"""
        hash_id = hashlib.md5(f"{portal}-{title}-{company}".encode()).hexdigest()
        
        # Prüfe ob Job existiert
        for job in self.jobs:
            if job.get('hash') == hash_id:
                return False
        
        job = {
            'commune': location or 'Baden-Württemberg',
            'title': title,
            'url': url,
            'company': company,
            'portal': portal,
            'description': description,
            'source': 'private',
            'scraped_at': datetime.now().isoformat(),
            'hash': hash_id,
            'discovered_at': datetime.now().isoformat()
        }
        self.jobs.append(job)
        return True
    
    def save(self):
        data = {
            'jobs': self.jobs,
            'last_checked': datetime.now().isoformat()
        }
        with open(self.file, 'w') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


class JobFilter:
    def __init__(self):
        self.include = [
            'it', 'entwickler', 'programmier', 'software', 'java', 'python', 
            'sap', 'erp', 'logistik', 'supply chain', 'projekt', 'manager',
            'fullstack', 'backend', 'frontend', 'devops', 'cloud', 'aws', 'azure'
        ]
        self.exclude = [
            'pädagog', 'lehrer', 'erzieher', 'ausbildung', 'praktikum', 
            'teilzeit', 'minijob', 'student', 'aushilfe', 'werkstudent'
        ]
    
    def is_relevant(self, title, description='', job_type=''):
        """Prüft Relevanz eines Jobs"""
        text = f"{title} {description} {job_type}".lower()
        
        # Muss mindestens ein Include-Keyword haben
        if not any(kw in text for kw in self.include):
            return False
        
        # Darf kein Exclude-Keyword haben
        if any(kw in text for kw in self.exclude):
            return False
        
        # Nur Vollzeit (wenn angegeben)
        if 'teilzeit' in job_type.lower():
            return False
        
        return True


class StepStoneScraper:
    """Scraper für StepStone.de"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
        self.base_url = "https://www.stepstone.de/jobs"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'
        }
    
    def scrape(self):
        print("[StepStone] Scraping starten...")
        
        keywords = ['IT', 'SAP', 'Logistik', 'Projektmanagement']
        
        for keyword in keywords:
            try:
                # StepStone URL mit Parametern
                url = f"{self.base_url}/?kw={keyword}&l=Baden-Württemberg&sort=0"
                
                response = requests.get(url, headers=self.headers, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Typische StepStone Struktur
                job_links = soup.find_all('a', class_='jobtitle')
                
                for link in job_links[:8]:
                    try:
                        title = link.get_text(strip=True)
                        job_url = link.get('href', '')
                        
                        if not job_url.startswith('http'):
                            job_url = f"https://www.stepstone.de{job_url}"
                        
                        # Extrahiere Company wenn möglich
                        parent = link.find_parent('div', class_='job-item')
                        company_elem = parent.find('a', class_='company-name') if parent else None
                        company = company_elem.get_text(strip=True) if company_elem else 'Unknown'
                        
                        # Kurzbeschreibung
                        desc_elem = parent.find('p', class_='job-snippet') if parent else None
                        description = desc_elem.get_text(strip=True)[:200] if desc_elem else ''
                        
                        if self.filter.is_relevant(title, description):
                            if self.tracker.add_job(
                                title=title,
                                url=job_url,
                                company=company,
                                portal='StepStone',
                                description=description,
                                location='Baden-Württemberg'
                            ):
                                print(f"  ✓ {title[:50]}... ({company})")
                    
                    except Exception as e:
                        pass
                
                time.sleep(1)  # Rate limiting
            
            except Exception as e:
                print(f"  ⚠ StepStone '{keyword}' error: {e}")


class MonsterScraper:
    """Scraper für Monster.de"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
        self.base_url = "https://www.monster.de/jobs/suche"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'
        }
    
    def scrape(self):
        print("[Monster] Scraping starten...")
        
        keywords = ['IT', 'SAP', 'Logistik']
        
        for keyword in keywords:
            try:
                url = f"{self.base_url}/?q={keyword}&where=Baden-Württemberg"
                
                response = requests.get(url, headers=self.headers, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Monster Struktur mit data-attributes
                job_items = soup.find_all('div', {'data-jobid': True})
                
                for item in job_items[:8]:
                    try:
                        # Titel
                        title_link = item.find('h2') or item.find('a', class_='jobTitle')
                        if not title_link:
                            continue
                        
                        title = title_link.get_text(strip=True)
                        job_url = title_link.get('href', '') if title_link.name == 'a' else ''
                        
                        if not job_url:
                            link = item.find('a')
                            job_url = link.get('href', '') if link else ''
                        
                        # Company
                        company_elem = item.find('div', class_='company')
                        company = company_elem.get_text(strip=True) if company_elem else 'Unknown'
                        
                        # Description snippet
                        desc_elem = item.find('p', class_='job-snippet-description')
                        description = desc_elem.get_text(strip=True)[:200] if desc_elem else ''
                        
                        if self.filter.is_relevant(title, description):
                            if self.tracker.add_job(
                                title=title,
                                url=job_url,
                                company=company,
                                portal='Monster',
                                description=description,
                                location='Baden-Württemberg'
                            ):
                                print(f"  ✓ {title[:50]}... ({company})")
                    
                    except:
                        pass
                
                time.sleep(1)
            
            except Exception as e:
                print(f"  ⚠ Monster '{keyword}' error: {e}")


class LinkedInJobsScraper:
    """Scraper für LinkedIn Jobs"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
        self.base_url = "https://www.linkedin.com/jobs/search"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'
        }
    
    def scrape(self):
        print("[LinkedIn] Scraping starten...")
        # Note: LinkedIn ist anti-scraper, daher vereinfacht
        print("  ⚠ LinkedIn API-basierter Zugriff erforderlich (optional)")


class PrivateScraper:
    def __init__(self):
        self.tracker = PrivateJobTracker()
        self.filter = JobFilter()
    
    def run(self):
        print("\n" + "="*60)
        print("🔍 Private Job-Portale Scraper (Verbessert)")
        print("="*60 + "\n")
        
        # StepStone
        stepstone = StepStoneScraper(self.tracker, self.filter)
        stepstone.scrape()
        
        # Monster
        monster = MonsterScraper(self.tracker, self.filter)
        monster.scrape()
        
        # LinkedIn (vereinfacht)
        linkedin = LinkedInJobsScraper(self.tracker, self.filter)
        linkedin.scrape()
        
        # Speichern
        self.tracker.save()
        
        # Statistik
        private_jobs = [j for j in self.tracker.jobs if j.get('source') == 'private']
        public_jobs = [j for j in self.tracker.jobs if j.get('source') == 'public']
        
        print(f"\n✅ Scraping abgeschlossen!")
        print(f"   📊 {len(private_jobs)} Private Jobs")
        print(f"   📊 {len(public_jobs)} Öffentliche Jobs")
        print(f"   📊 {len(self.tracker.jobs)} Jobs insgesamt\n")


if __name__ == '__main__':
    scraper = PrivateScraper()
    scraper.run()
