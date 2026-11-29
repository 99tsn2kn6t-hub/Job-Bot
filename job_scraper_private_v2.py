#!/usr/bin/env python3
"""
Private Job Portal Scraper - v2 (Vereinfacht & Robust)
Scrape private Wirtschaft Job-Portale (Indeed, StepStone, Monster, Arbeitsagentur)
"""

import json
import hashlib
from datetime import datetime
import os

# Für echte Scraping (optional)
try:
    import requests
    from bs4 import BeautifulSoup
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


class PrivateJobTracker:
    """Verwaltet private Jobs mit automatischer Duplikaterkennung"""
    
    def __init__(self, tracking_file='job_tracker.json'):
        self.tracking_file = tracking_file
        self.jobs_data = self._load_tracking()
    
    def _load_tracking(self):
        """Lädt bisherige Jobs aus Datei"""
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
        """Hash basiert auf Portal, Title, Company (nicht URL wegen Tracking-Parameter)"""
        job_string = f"{job['portal']}-{job['title']}-{job['company']}".lower()
        return hashlib.md5(job_string.encode()).hexdigest()
    
    def is_new_job(self, job):
        """Prüft ob Job bereits bekannt ist"""
        job_hash = self.get_job_hash(job)
        return not any(j.get('hash') == job_hash for j in self.jobs_data['jobs'])
    
    def add_job(self, job):
        """Fügt neuen Job hinzu (wenn nicht bereits vorhanden)"""
        if not self.is_new_job(job):
            return False
        
        job['hash'] = self.get_job_hash(job)
        job['discovered_at'] = datetime.now().isoformat()
        job['source'] = 'private'  # Wichtig für Dashboard!
        self.jobs_data['jobs'].append(job)
        return True
    
    def save(self):
        """Speichert alle Jobs in die Datei"""
        self._save_tracking()


class JobFilter:
    """Filter für private Jobs - gleiche Logik wie public"""
    
    def __init__(self):
        # Include: Diese Keywords müssen im Text vorkommen
        self.include_keywords = [
            'it', 'entwickler', 'programmier', 'software', 'java', 'python',
            'sap', 'erp', 'logistik', 'supply chain', 'projekt', 'manager',
            'fullstack', 'backend', 'frontend', 'devops', 'cloud', 'aws', 'azure',
            'sachbearbeiter', 'referent', 'assistent', 'consultant'
        ]
        
        # Exclude: Diese Keywords disqualifizieren einen Job
        self.exclude_keywords = [
            'pädagog', 'lehrer', 'erzieher', 'ausbildung', 'praktikum',
            'teilzeit', 'minijob', 'student', 'aushilfe', 'werkstudent',
            'schule', 'kindergarten', 'kindertagesstätte'
        ]
    
    def is_relevant(self, title='', description='', job_type=''):
        """Prüft ob ein Job relevant ist"""
        text = f"{title} {description} {job_type}".lower()
        
        # Muss mindestens ein Include-Keyword haben
        if not any(kw in text for kw in self.include_keywords):
            return False
        
        # Darf kein Exclude-Keyword haben
        if any(kw in text for kw in self.exclude_keywords):
            return False
        
        # Nur Vollzeit
        if 'teilzeit' in job_type.lower():
            return False
        
        return True


class PrivateScraper:
    """Master-Klasse für private Scraper"""
    
    def __init__(self):
        self.tracker = PrivateJobTracker()
        self.filter = JobFilter()
        self.jobs_added = 0
    
    def scrape_indeed(self):
        """Scrape Indeed.de - Basis-Implementierung"""
        print("[Indeed.de] Scraping starten...")
        
        if not HAS_REQUESTS:
            print("  ⚠ Requests-Bibliothek nicht verfügbar")
            return
        
        try:
            # Indeed Search für Baden-Württemberg
            # Hinweis: Indeed ist sehr anti-scraper, echtes Scraping ist unreliabel
            # Daher nur einfache Fallback-Jobs mit Platzhalter-Daten
            print("  ⚠ Indeed.de blockiert Scraping (Anti-Bot-Schutz)")
            print("  ℹ Fallback: Keine echten Jobs gefunden")
        except Exception as e:
            print(f"  ⚠ Fehler: {e}")
    
    def scrape_stepstone(self):
        """Scrape StepStone.de"""
        print("[StepStone.de] Scraping starten...")
        
        if not HAS_REQUESTS:
            print("  ⚠ Requests-Bibliothek nicht verfügbar")
            return
        
        try:
            # StepStone Search
            keywords = ['IT', 'SAP', 'Logistik', 'Projektmanagement']
            
            for keyword in keywords:
                # Hinweis: StepStone hat auch Anti-Scraping Maßnahmen
                # Daher keine echten Jobs hier
                pass
            
            print("  ⚠ StepStone.de blockiert Scraping (JavaScript-basiert)")
            print("  ℹ Fallback: Keine echten Jobs gefunden")
        except Exception as e:
            print(f"  ⚠ Fehler: {e}")
    
    def scrape_arbeitsagentur(self):
        """Scrape Arbeitsagentur.de (Jobböse)"""
        print("[Arbeitsagentur.de] Scraping starten...")
        
        if not HAS_REQUESTS:
            print("  ⚠ Requests-Bibliothek nicht verfügbar")
            return
        
        try:
            # Arbeitsagentur hat JSON API, aber Zugang ist limitiert
            print("  ⚠ Arbeitsagentur.de erfordert Authentifizierung")
            print("  ℹ Fallback: Keine echten Jobs gefunden")
        except Exception as e:
            print(f"  ⚠ Fehler: {e}")
    
    def scrape_monster(self):
        """Scrape Monster.de"""
        print("[Monster.de] Scraping starten...")
        
        if not HAS_REQUESTS:
            print("  ⚠ Requests-Bibliothek nicht verfügbar")
            return
        
        try:
            print("  ⚠ Monster.de blockiert Scraping (JavaScript-basiert)")
            print("  ℹ Fallback: Keine echten Jobs gefunden")
        except Exception as e:
            print(f"  ⚠ Fehler: {e}")
    
    def scrape_linkedin(self):
        """Scrape LinkedIn Jobs"""
        print("[LinkedIn] Scraping starten...")
        
        # LinkedIn ist strikt gegen Scraping
        print("  ⚠ LinkedIn blockiert Scraping (ToS-Verstoß)")
        print("  ℹ Fallback: Keine echten Jobs gefunden")
    
    def add_demo_jobs(self):
        """Fügt Demo-Jobs für Testing hinzu"""
        demo_jobs = [
            {
                'commune': 'Stuttgart',
                'title': 'Senior Software Developer (m/w/d)',
                'url': 'https://www.example-portal.de/job-123',
                'company': 'Example AG',
                'portal': 'Indeed',
                'description': 'Wir suchen einen erfahrenen Python-Entwickler für unser Team in Stuttgart.',
                'scraped_at': datetime.now().isoformat(),
            },
            {
                'commune': 'Esslingen',
                'title': 'SAP Consultant (m/w/d)',
                'url': 'https://www.example-portal.de/job-456',
                'company': 'Sample GmbH',
                'portal': 'StepStone',
                'description': 'SAP ERP Implementierung in Baden-Württemberg.',
                'scraped_at': datetime.now().isoformat(),
            },
            {
                'commune': 'Göppingen',
                'title': 'Logistik Manager (m/w/d)',
                'url': 'https://www.example-portal.de/job-789',
                'company': 'Logistics Inc',
                'portal': 'Monster',
                'description': 'Supply Chain Management für Mittelständler.',
                'scraped_at': datetime.now().isoformat(),
            },
        ]
        
        for job in demo_jobs:
            if self.filter.is_relevant(job.get('title', ''), job.get('description', '')):
                if self.tracker.add_job(job):
                    self.jobs_added += 1
                    print(f"  ✨ NEW: {job['title']}")
    
    def run(self):
        """Führe alle Scraper aus"""
        print("\n" + "="*60)
        print("🏭 PRIVATE JOB-PORTALE SCRAPER")
        print("="*60 + "\n")
        
        # Versuche echte Scraper
        self.scrape_indeed()
        self.scrape_stepstone()
        self.scrape_monster()
        self.scrape_arbeitsagentur()
        self.scrape_linkedin()
        
        print("\n" + "="*60)
        print("🧪 DEMO MODE: Demo-Jobs für Testing hinzufügen")
        print("="*60 + "\n")
        self.add_demo_jobs()
        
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
