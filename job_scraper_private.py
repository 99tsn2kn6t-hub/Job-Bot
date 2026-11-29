"""
Scraper für private Job-Portale (Indeed, StepStone, Monster, Arbeitsagentur, LinkedIn)
Fokus: Baden-Württemberg, IT/SAP/Logistik/Projektmanagement
"""

import requests
import json
import re
from datetime import datetime
from bs4 import BeautifulSoup
from urllib.parse import urlencode
import hashlib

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
        hash_id = hashlib.md5(f"{portal}-{title}-{url}".encode()).hexdigest()
        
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


class PrivateScraper:
    def __init__(self):
        self.tracker = PrivateJobTracker()
        self.keywords = {
            'include': ['it', 'entwickler', 'programmier', 'sap', 'logistik', 'projekt', 
                       'python', 'java', 'fullstack', 'devops', 'cloud', 'supply chain'],
            'exclude': ['pädagog', 'lehrer', 'erzieher', 'ausbildung', 'praktikum', 
                       'teilzeit', 'minijob', 'student', 'aushilfe']
        }
        self.regions = ['Baden-Württemberg', 'BW', 'Stuttgart', 'Rems-Murr', 
                       'Esslingen', 'Göppingen', 'Ostalbkreis']
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def should_include_job(self, title, description=''):
        """Prüft ob Job den Kriterien entspricht"""
        text = f"{title} {description}".lower()
        
        # Muss mindestens ein Include-Keyword enthalten
        has_include = any(kw in text for kw in self.keywords['include'])
        if not has_include:
            return False
        
        # Darf kein Exclude-Keyword enthalten
        has_exclude = any(kw in text for kw in self.keywords['exclude'])
        if has_exclude:
            return False
        
        return True
    
    def scrape_indeed(self):
        """Scrape von Indeed.de"""
        print("[Indeed] Scraping starten...")
        base_url = "https://de.indeed.com/jobs"
        
        search_terms = [
            'IT Entwickler Baden-Württemberg',
            'SAP Baden-Württemberg',
            'Logistik Manager Baden-Württemberg',
            'Projektmanagement Baden-Württemberg'
        ]
        
        for term in search_terms:
            try:
                params = {
                    'q': term,
                    'l': 'Baden-Württemberg',
                    'sort': 'date',
                    'limit': 25
                }
                url = f"{base_url}?{urlencode(params)}"
                
                response = requests.get(url, headers=self.headers, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Indeed Struktur: job cards mit data-jk Attribut
                job_cards = soup.find_all('div', {'data-jk': True})
                
                for card in job_cards[:10]:  # Limit auf 10 pro Suche
                    try:
                        title = card.find('h2', class_='jobTitle')
                        if not title:
                            continue
                        
                        title_text = title.get_text(strip=True)
                        
                        company = card.find('span', class_='companyName')
                        company_text = company.get_text(strip=True) if company else 'Unknown'
                        
                        job_url = card.find('a', class_='jcs-JobTitle')
                        job_link = job_url.get('href', '') if job_url else ''
                        
                        if not job_link.startswith('http'):
                            job_link = f"https://de.indeed.com{job_link}"
                        
                        # Extrahiere Beschreibung wenn möglich
                        description = card.find('div', class_='snippet')
                        desc_text = description.get_text(strip=True) if description else ''
                        
                        if self.should_include_job(title_text, desc_text):
                            if self.tracker.add_job(
                                title=title_text,
                                url=job_link,
                                company=company_text,
                                portal='Indeed',
                                description=desc_text,
                                location='Baden-Württemberg'
                            ):
                                print(f"  ✓ {title_text} ({company_text})")
                    
                    except Exception as e:
                        print(f"  ✗ Card parsing error: {e}")
                        continue
            
            except Exception as e:
                print(f"  ✗ Indeed scraping error for '{term}': {e}")
                continue
    
    def scrape_arbeitsagentur(self):
        """Scrape von Arbeitsagentur.de / BA Jobs"""
        print("[Arbeitsagentur] Scraping starten...")
        
        # BA hat bessere strukturierte API/Suche
        base_url = "https://www.arbeitsagentur.de/jobsuche"
        
        search_terms = [
            {'q': 'IT', 'region': 'Baden-Württemberg'},
            {'q': 'SAP', 'region': 'Baden-Württemberg'},
            {'q': 'Logistik', 'region': 'Baden-Württemberg'},
        ]
        
        for search in search_terms:
            try:
                params = {
                    'q': search['q'],
                    'ps': 25
                }
                url = f"{base_url}?{urlencode(params)}"
                
                response = requests.get(url, headers=self.headers, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # BA Struktur ist komplexer, daher vereinfacht
                job_items = soup.find_all('article', class_='result')
                
                for item in job_items[:10]:
                    try:
                        title_elem = item.find('h2') or item.find('a', class_='result-title')
                        if not title_elem:
                            continue
                        
                        title = title_elem.get_text(strip=True)
                        job_link = title_elem.get('href', '') if title_elem.name == 'a' else ''
                        
                        if not job_link:
                            link = item.find('a')
                            job_link = link.get('href', '') if link else ''
                        
                        company = item.find('div', class_='result-company')
                        company_text = company.get_text(strip=True) if company else 'Unknown'
                        
                        description = item.find('div', class_='result-info')
                        desc_text = description.get_text(strip=True)[:200] if description else ''
                        
                        if self.should_include_job(title, desc_text):
                            if self.tracker.add_job(
                                title=title,
                                url=job_link,
                                company=company_text,
                                portal='Arbeitsagentur.de',
                                description=desc_text,
                                location='Baden-Württemberg'
                            ):
                                print(f"  ✓ {title} ({company_text})")
                    
                    except Exception as e:
                        print(f"  ✗ Item parsing error: {e}")
                        continue
            
            except Exception as e:
                print(f"  ✗ Arbeitsagentur scraping error: {e}")
                continue
    
    def run(self):
        """Führe alle Scraper aus"""
        print("\n" + "="*60)
        print("🔍 Private Job-Portale Scraper")
        print("="*60 + "\n")
        
        self.scrape_indeed()
        self.scrape_arbeitsagentur()
        # weitere Portale können hinzugefügt werden
        
        self.tracker.save()
        
        print(f"\n✅ Scraping abgeschlossen!")
        print(f"   📊 {len(self.tracker.jobs)} Jobs insgesamt in tracker")
        print(f"   🕐 Letzte Aktualisierung: {self.tracker.last_checked}\n")


if __name__ == '__main__':
    scraper = PrivateScraper()
    scraper.run()
