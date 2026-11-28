#!/usr/bin/env python3
"""
Job Bot für Rems-Murr Kreis
Scrapeut täglich Stellenangebote aus Kommunen-Websites
"""

import json
import hashlib
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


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
        """Gibt alle bisherigen Jobs zurück (für Archiv)"""
        return self.jobs_data['jobs']


class JobScraper:
    """Scrapeut Stellenangebote von verschiedenen Websites"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.tracker = JobTracker()
        self.new_jobs = []
    
    def scrape_all_communes(self):
        """Scrapeut alle Kommunen"""
        for commune_config in self.config['communes']:
            print(f"🔍 Scrape: {commune_config['name']}")
            jobs = self.scrape_commune(commune_config)
            
            for job in jobs:
                if self.tracker.is_new_job(job):
                    self.new_jobs.append(job)
                    self.tracker.add_job(job)
                    print(f"  ✨ Neu: {job['title']}")
    
    def scrape_commune(self, commune_config: Dict) -> List[Dict]:
        """Scrapeut eine einzelne Kommune"""
        try:
            response = requests.get(
                commune_config['url'],
                timeout=10,
                headers={'User-Agent': 'Mozilla/5.0'}
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'lxml')
            jobs = []
            
            # Versuche Jobs mit dem konfigurierten Selector zu finden
            job_elements = soup.select(commune_config.get('job_selector', '.job'))
            
            for element in job_elements:
                try:
                    title_elem = element.select_one(
                        commune_config.get('title_selector', '.title')
                    )
                    link_elem = element.select_one(
                        commune_config.get('link_selector', 'a')
                    )
                    
                    if title_elem and link_elem:
                        title = title_elem.get_text(strip=True)
                        url = link_elem.get('href', '')
                        
                        # Relative URLs zu absoluten machen
                        if url.startswith('/'):
                            url = commune_config['url'].split('/karriere')[0] + url
                        elif not url.startswith('http'):
                            url = commune_config['url'] + '/' + url
                        
                        job = {
                            'commune': commune_config['name'],
                            'title': title,
                            'url': url,
                            'scraped_at': datetime.now().isoformat()
                        }
                        
                        # Optional: Beschreibung
                        desc_elem = element.select_one(
                            commune_config.get('description_selector', '.description')
                        )
                        if desc_elem:
                            job['description'] = desc_elem.get_text(strip=True)[:200]
                        
                        jobs.append(job)
                
                except Exception as e:
                    print(f"  ⚠️ Fehler bei Job-Element: {e}")
                    continue
            
            return jobs
        
        except requests.RequestException as e:
            print(f"  ❌ Fehler beim Abrufen: {e}")
            return []
    
    def get_new_jobs(self) -> List[Dict]:
        """Gibt neue Jobs seit letztem Check zurück"""
        return self.new_jobs


class NotificationManager:
    """Versendet Benachrichtigungen per E-Mail und Home Assistant"""
    
    def __init__(self, config: Dict):
        self.config = config
    
    def notify_new_jobs(self, jobs: List[Dict]):
        """Versendet Benachrichtigungen für neue Jobs"""
        if not jobs:
            print("ℹ️ Keine neuen Jobs gefunden")
            return
        
        print(f"📧 Versende Benachrichtigungen für {len(jobs)} neue Job(s)")
        
        # E-Mail
        self._send_email(jobs)
        
        # Home Assistant
        self._send_to_homeassistant(jobs)
    
    def _send_email(self, jobs: List[Dict]):
        """Versendet E-Mail mit neuen Jobs"""
        try:
            sender = self.config['email']['sender']
            recipient = self.config['email']['recipient']
            app_password = self.config['email']['app_password']
            
            # HTML-Email erstellen
            html_body = self._create_email_html(jobs)
            
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🎯 {len(jobs)} neue Stellenangebot(e) im Rems-Murr Kreis"
            msg['From'] = sender
            msg['To'] = recipient
            
            msg.attach(MIMEText(html_body, 'html'))
            
            # Versenden via Gmail
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(sender, app_password)
                server.send_message(msg)
            
            print("✅ E-Mail versendet")
        
        except Exception as e:
            print(f"❌ E-Mail-Fehler: {e}")
    
    def _create_email_html(self, jobs: List[Dict]) -> str:
        """Erstellt HTML für E-Mail"""
        job_html = ""
        for job in jobs:
            job_html += f"""
            <div style="margin: 15px 0; padding: 15px; border-left: 4px solid #007bff; background: #f8f9fa;">
                <h3 style="margin: 0 0 5px 0; color: #333;">
                    <strong>{job['title']}</strong>
                </h3>
                <p style="margin: 5px 0; color: #666;">
                    <strong>Kommunn:</strong> {job['commune']} | 
                    <a href="{job['url']}" style="color: #007bff; text-decoration: none;">Jetzt ansehen →</a>
                </p>
                {f'<p style="margin: 5px 0; color: #666;">{job.get("description", "")}</p>' if job.get("description") else ""}
            </div>
            """
        
        return f"""
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: #007bff; color: white; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
                h1 {{ margin: 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎯 Neue Stellenangebote</h1>
                    <p>Rems-Murr Kreis - {datetime.now().strftime('%d.%m.%Y %H:%M')}</p>
                </div>
                {job_html}
                <p style="margin-top: 30px; color: #999; font-size: 12px;">
                    <em>Automatische Benachrichtigung vom Job-Bot</em>
                </p>
            </div>
        </body>
        </html>
        """
    
    def _send_to_homeassistant(self, jobs: List[Dict]):
        """Versendet Benachrichtigung an Home Assistant"""
        try:
            ha_url = self.config['homeassistant']['url']
            ha_token = self.config['homeassistant']['token']
            
            # Webhook für Custom Integration
            webhook_url = f"{ha_url}/api/webhook/job_bot_notification"
            
            headers = {
                'Authorization': f'Bearer {ha_token}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'title': f"🎯 {len(jobs)} neue Stellenangebot(e)",
                'message': f"Neue Jobs im Rems-Murr Kreis gefunden!",
                'data': {
                    'jobs': jobs,
                    'timestamp': datetime.now().isoformat()
                }
            }
            
            response = requests.post(webhook_url, json=payload, headers=headers, timeout=10)
            if response.status_code == 200:
                print("✅ Home Assistant benachrichtigt")
            else:
                print(f"⚠️ Home Assistant Fehler: {response.status_code}")
        
        except Exception as e:
            print(f"⚠️ Home Assistant-Fehler: {e}")


def main():
    """Hauptfunktion"""
    # Config laden
    with open('config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    print("=" * 50)
    print("🤖 Job Bot - Rems-Murr Kreis")
    print("=" * 50)
    
    # Scrapen
    scraper = JobScraper(config)
    scraper.scrape_all_communes()
    
    # Benachrichtigungen
    notifier = NotificationManager(config)
    new_jobs = scraper.get_new_jobs()
    notifier.notify_new_jobs(new_jobs)
    
    print("=" * 50)
    print(f"✅ Fertig! {len(new_jobs)} neue Job(s) gefunden")
    print("=" * 50)


if __name__ == '__main__':
    main()
