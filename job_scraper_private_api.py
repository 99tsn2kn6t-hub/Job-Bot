#!/usr/bin/env python3
"""
Private Job Portal Scraper mit APIs
Nutzt öffentliche Job-APIs als Fallback
"""

import json
import hashlib
import os
import time
from datetime import datetime

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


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
        
        if 'teilzeit' in job_type.lower() or 'part-time' in job_type.lower():
            return False
        
        return True


class RheJobPortalScraper:
    """Scraper für RheJob Portal API (Baden-Württemberg Jobbörse)"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
        self.base_url = "https://www.r-jobs.de/api"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'
        }
    
    def scrape(self):
        """Scrape RheJob via API"""
        print("[RheJob] API-Scraping starten...")
        
        if not HAS_REQUESTS:
            print("  ⚠ Requests nicht verfügbar")
            return
        
        jobs_found = 0
        keywords = ['IT', 'SAP', 'Logistik', 'Projektmanagement']
        
        for keyword in keywords:
            try:
                # RheJob API endpoint (vereinfachtes Beispiel)
                url = f"{self.base_url}/search"
                params = {
                    'q': keyword,
                    'location': 'Baden-Württemberg',
                    'limit': 10
                }
                
                response = requests.get(url, params=params, headers=self.headers, timeout=5)
                
                if response.status_code != 200:
                    continue
                
                data = response.json()
                jobs = data.get('results', [])
                
                for job in jobs:
                    try:
                        title = job.get('title', '')
                        job_url = job.get('url', '')
                        company = job.get('company', 'Unknown')
                        description = job.get('description', '')[:200]
                        
                        if not title or not job_url:
                            continue
                        
                        if not self.filter.is_relevant(title, description):
                            continue
                        
                        job_data = {
                            'commune': 'Baden-Württemberg',
                            'title': title,
                            'url': job_url,
                            'company': company,
                            'portal': 'RheJob',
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
        
        if jobs_found > 0:
            print(f"  ✓ RheJob: {jobs_found} Jobs")
        else:
            print(f"  ⚠ Keine Jobs gefunden")


class GithubJobsAPIScraper:
    """Scraper für GitHub Jobs API (Tech Jobs)"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
        self.base_url = "https://jobs.github.com/positions"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'
        }
    
    def scrape(self):
        """Scrape GitHub Jobs via API"""
        print("[GitHub Jobs] API-Scraping starten...")
        
        if not HAS_REQUESTS:
            print("  ⚠ Requests nicht verfügbar")
            return
        
        jobs_found = 0
        
        try:
            # GitHub Jobs für Deutschland
            url = f"{self.base_url}.json"
            params = {
                'location': 'Germany',
            }
            
            response = requests.get(url, params=params, headers=self.headers, timeout=5)
            
            if response.status_code == 200:
                jobs = response.json()
                
                for job in jobs[:15]:
                    try:
                        title = job.get('title', '')
                        job_url = job.get('url', '')
                        company = job.get('company', 'Unknown')
                        description = job.get('description', '')[:200]
                        job_type = job.get('type', '')
                        
                        if not title or not job_url:
                            continue
                        
                        # Nur IT/Tech relevante Jobs
                        if not self.filter.is_relevant(title, description, job_type):
                            continue
                        
                        job_data = {
                            'commune': 'Deutschland',
                            'title': title,
                            'url': job_url,
                            'company': company,
                            'portal': 'GitHub Jobs',
                            'description': description,
                            'scraped_at': datetime.now().isoformat(),
                        }
                        
                        if self.tracker.add_job(job_data):
                            jobs_found += 1
                            print(f"    ✨ NEW: {title[:50]}...")
                    
                    except:
                        pass
                
                if jobs_found > 0:
                    print(f"  ✓ GitHub Jobs: {jobs_found} Jobs")
                else:
                    print(f"  ⚠ Keine relevanten Jobs gefunden")
        
        except Exception as e:
            print(f"  ⚠ Fehler: {e}")


class DemoJobsScraper:
    """Demo-Scraper für Testing"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
    
    def scrape(self):
        """Füge Demo-Jobs für Testing ein"""
        print("[Demo Portal] Demo-Jobs für Testing...")
        
        demo_jobs = [
            {
                'commune': 'Stuttgart',
                'title': 'Senior Full-Stack Developer (m/w/d)',
                'url': 'https://www.example-portal.de/job-123',
                'company': 'TechCorp AG',
                'portal': 'Demo',
                'description': 'Wir suchen einen erfahrenen Full-Stack Entwickler mit Python & JavaScript.',
                'scraped_at': datetime.now().isoformat(),
            },
            {
                'commune': 'Esslingen',
                'title': 'SAP Consultant - ERP Systeme (m/w/d)',
                'url': 'https://www.example-portal.de/job-456',
                'company': 'ERP Solutions GmbH',
                'portal': 'Demo',
                'description': 'SAP ERP Implementierung und Optimierung für Mittelständler.',
                'scraped_at': datetime.now().isoformat(),
            },
            {
                'commune': 'Göppingen',
                'title': 'Logistik Operations Manager (m/w/d)',
                'url': 'https://www.example-portal.de/job-789',
                'company': 'LogisticsPlus Inc',
                'portal': 'Demo',
                'description': 'Supply Chain Management und Optimierung der Logistik-Prozesse.',
                'scraped_at': datetime.now().isoformat(),
            },
        ]
        
        jobs_added = 0
        for job in demo_jobs:
            if self.filter.is_relevant(job.get('title', ''), job.get('description', '')):
                if self.tracker.add_job(job):
                    jobs_added += 1
                    print(f"    ✨ {job['title'][:50]}...")
        
        if jobs_added > 0:
            print(f"  ✓ Demo Portal: {jobs_added} Jobs")


class PrivateScraper:
    """Master-Klasse für Private Scraper"""
    
    def __init__(self):
        self.tracker = PrivateJobTracker()
        self.filter = JobFilter()
    
    def run(self):
        """Führe alle Scraper aus"""
        print("\n" + "="*60)
        print("🌐 PRIVATE JOB-PORTALE SCRAPER")
        print("   API-basiert + Demo-Jobs")
        print("="*60 + "\n")
        
        if not HAS_REQUESTS:
            print("⚠️  Requests nicht verfügbar")
            return
        
        # Versuche API-basierte Portale
        github = GithubJobsAPIScraper(self.tracker, self.filter)
        github.scrape()
        
        # Demo-Jobs für Testing
        demo = DemoJobsScraper(self.tracker, self.filter)
        demo.scrape()
        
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
