#!/usr/bin/env python3
"""
Job-Bot - Kompletter Integration Script
Scraper + Email + Home Assistant in einem
"""

import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

# Importiere deine Scraper-Module
# from job_scraper import JobScraper
# from email_notifier import EmailNotifier
from ha_integration import HomeAssistantIntegration


class JobBotMaster:
    """Zentrale Steuerung für Job-Bot"""
    
    def __init__(self, config_file: str = 'config.json'):
        """Initialisiere Job-Bot"""
        self.config = self._load_config(config_file)
        self.setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Initialisiere Komponenten
        self.ha = None
        if self.config.get('homeassistant', {}).get('enabled'):
            self.ha = self._init_home_assistant()
        
        self.job_tracker = self._load_job_tracker()
        
    def _load_config(self, config_file: str) -> dict:
        """Lade Konfiguration"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.error(f'Konfiguration nicht gefunden: {config_file}')
            return {}
    
    def setup_logging(self):
        """Richte Logging ein"""
        log_config = self.config.get('logging', {})
        
        if not log_config.get('enabled', True):
            return
        
        log_level = getattr(
            logging,
            log_config.get('level', 'INFO').upper(),
            logging.INFO
        )
        
        # File Handler
        log_file = log_config.get('file', 'job_bot.log')
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(log_level)
        
        # Console Handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Root Logger
        root_logger = logging.getLogger()
        root_logger.setLevel(log_level)
        root_logger.addHandler(file_handler)
        root_logger.addHandler(console_handler)
    
    def _init_home_assistant(self) -> Optional[HomeAssistantIntegration]:
        """Initialisiere Home Assistant Integration"""
        try:
            ha_config = self.config.get('homeassistant', {})
            ha_url = os.getenv('HA_URL', ha_config.get('url'))
            ha_token = os.getenv('HA_TOKEN', ha_config.get('token'))
            
            if not ha_url or not ha_token:
                self.logger.warning('Home Assistant Konfiguration unvollständig')
                return None
            
            ha = HomeAssistantIntegration(ha_url, ha_token)
            
            if ha.test_connection():
                self.logger.info('✅ Home Assistant verbunden')
                return ha
            else:
                self.logger.error('❌ Kann nicht zu Home Assistant verbinden')
                return None
                
        except Exception as e:
            self.logger.error(f'Home Assistant Initialisierungsfehler: {e}')
            return None
    
    def _load_job_tracker(self) -> dict:
        """Lade Job-Tracker"""
        tracker_file = 'job_tracker.json'
        
        if os.path.exists(tracker_file):
            try:
                with open(tracker_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.warning(f'Fehler beim Laden von {tracker_file}: {e}')
        
        return {
            'jobs': [],
            'last_check': None,
            'total_checks': 0,
            'statistics': {}
        }
    
    def save_job_tracker(self):
        """Speichere Job-Tracker"""
        try:
            with open('job_tracker.json', 'w', encoding='utf-8') as f:
                json.dump(self.job_tracker, f, indent=2, ensure_ascii=False)
            self.logger.info('Job-Tracker gespeichert')
        except Exception as e:
            self.logger.error(f'Fehler beim Speichern von job_tracker.json: {e}')
    
    def run_full_check(self) -> bool:
        """Führe vollständige Prüfung durch"""
        self.logger.info('=' * 60)
        self.logger.info('🤖 Job-Bot Prüfung gestartet')
        self.logger.info('=' * 60)
        
        try:
            # Schritt 1: Scrape neue Jobs
            self.logger.info('1️⃣  Scrape Jobs...')
            jobs = self._scrape_all_jobs()
            
            if not jobs:
                self.logger.warning('Keine Jobs gefunden')
                return False
            
            # Schritt 2: Vergleiche mit alten Jobs
            self.logger.info('2️⃣  Vergleiche mit gespeicherten Jobs...')
            new_jobs, all_jobs = self._identify_new_jobs(jobs)
            
            # Schritt 3: Update Tracker
            self.logger.info('3️⃣  Update Tracker...')
            self.job_tracker['jobs'] = all_jobs
            self.job_tracker['last_check'] = datetime.now().isoformat()
            self.job_tracker['total_checks'] += 1
            self.save_job_tracker()
            
            # Schritt 4: Home Assistant Update
            if self.ha:
                self.logger.info('4️⃣  Update Home Assistant...')
                self.ha.publish_jobs_to_ha(all_jobs)
                
                if new_jobs:
                    self.logger.info('5️⃣  Sende Benachrichtigungen...')
                    self.ha.notify_new_jobs(new_jobs)
            
            # Schritt 5: Email-Benachrichtigung (optional)
            if self.config.get('email', {}).get('enabled'):
                self.logger.info('6️⃣  Sende E-Mail...')
                self._send_email_notification(new_jobs)
            
            # Statistiken
            self.logger.info('=' * 60)
            self.logger.info(f'✅ Prüfung abgeschlossen')
            self.logger.info(f'   📊 Gesamt Jobs: {len(all_jobs)}')
            self.logger.info(f'   🆕 Neue Jobs: {len(new_jobs)}')
            self.logger.info(f'   📅 Nächste Prüfung: Siehe Automation')
            self.logger.info('=' * 60)
            
            return True
            
        except Exception as e:
            self.logger.error(f'Fehler bei Prüfung: {e}', exc_info=True)
            return False
    
    def _scrape_all_jobs(self) -> List[Dict]:
        """Scrape Jobs von allen Gemeinden"""
        all_jobs = []
        
        # TODO: Implementiere Scraper basierend auf deinem job_scraper.py
        # Beispiel:
        # scraper = JobScraper(self.config)
        # for commune_id, commune_config in self.config.get('communes', {}).items():
        #     jobs = scraper.scrape(commune_config)
        #     all_jobs.extend(jobs)
        
        return all_jobs
    
    def _identify_new_jobs(self, scraped_jobs: List[Dict]) -> tuple:
        """Identifiziere neue Jobs"""
        existing_jobs = {job.get('url'): job for job in self.job_tracker.get('jobs', [])}
        
        new_jobs = []
        all_jobs = []
        
        for job in scraped_jobs:
            job_url = job.get('url')
            
            if job_url in existing_jobs:
                # Alten Job aktualisieren
                existing_job = existing_jobs[job_url]
                existing_job['is_new'] = False
                existing_job['last_seen'] = datetime.now().isoformat()
                all_jobs.append(existing_job)
            else:
                # Neuer Job
                job['is_new'] = True
                job['found_at'] = datetime.now().isoformat()
                new_jobs.append(job)
                all_jobs.append(job)
        
        return new_jobs, all_jobs
    
    def _send_email_notification(self, new_jobs: List[Dict]) -> bool:
        """Sende E-Mail-Benachrichtigung"""
        # TODO: Implementiere Email-Versand
        # from email_notifier import EmailNotifier
        # notifier = EmailNotifier(self.config)
        # return notifier.send_new_jobs(new_jobs)
        
        self.logger.info('📧 E-Mail-Versand würde hier stattfinden')
        return True
    
    def get_jobs_by_commune(self, commune: str = None) -> List[Dict]:
        """Hole Jobs einer bestimmten Gemeinde"""
        jobs = self.job_tracker.get('jobs', [])
        
        if commune:
            jobs = [j for j in jobs if j.get('commune', '').lower() == commune.lower()]
        
        return jobs
    
    def get_new_jobs(self) -> List[Dict]:
        """Hole alle neuen Jobs"""
        jobs = self.job_tracker.get('jobs', [])
        return [j for j in jobs if j.get('is_new', False)]
    
    def get_statistics(self) -> dict:
        """Hole Statistiken"""
        jobs = self.job_tracker.get('jobs', [])
        
        stats = {
            'total_jobs': len(jobs),
            'new_jobs': len([j for j in jobs if j.get('is_new', False)]),
            'by_commune': {},
            'last_check': self.job_tracker.get('last_check'),
            'total_checks': self.job_tracker.get('total_checks', 0)
        }
        
        # Gruppiere nach Gemeinde
        for job in jobs:
            commune = job.get('commune', 'Unbekannt')
            if commune not in stats['by_commune']:
                stats['by_commune'][commune] = {'total': 0, 'new': 0}
            
            stats['by_commune'][commune]['total'] += 1
            if job.get('is_new'):
                stats['by_commune'][commune]['new'] += 1
        
        return stats
    
    def print_summary(self):
        """Drucke Zusammenfassung"""
        stats = self.get_statistics()
        
        print('\n' + '=' * 60)
        print('📊 Job-Bot Zusammenfassung')
        print('=' * 60)
        print(f'🔍 Letzte Prüfung: {stats["last_check"]}')
        print(f'📋 Gesamtprüfungen: {stats["total_checks"]}')
        print(f'\n📈 Statistiken:')
        print(f'   Gesamt Jobs: {stats["total_jobs"]}')
        print(f'   Neue Jobs: {stats["new_jobs"]}')
        print(f'\n🏢 Nach Gemeinde:')
        
        for commune, data in sorted(stats['by_commune'].items()):
            print(f'   • {commune}: {data["total"]} Job(s), {data["new"]} neu')
        
        print('=' * 60 + '\n')


def main():
    """Hauptfunktion"""
    import sys
    
    # Parse Argumente
    command = sys.argv[1] if len(sys.argv) > 1 else 'check'
    
    # Initialisiere Bot
    bot = JobBotMaster()
    
    if command == 'check':
        # Führe Prüfung durch
        success = bot.run_full_check()
        sys.exit(0 if success else 1)
    
    elif command == 'summary':
        # Zeige Zusammenfassung
        bot.print_summary()
    
    elif command == 'list':
        # Liste Jobs auf
        commune = sys.argv[2] if len(sys.argv) > 2 else None
        jobs = bot.get_jobs_by_commune(commune)
        
        print(f'\n📋 Jobs {f"in {commune}" if commune else "gesamt"}: {len(jobs)}\n')
        
        for job in jobs[:10]:  # Top 10
            new_badge = '🆕' if job.get('is_new') else '  '
            print(f'{new_badge} {job.get("title", "Unbekannt")}')
            print(f'   📍 {job.get("commune")}')
            print(f'   🔗 {job.get("url")}')
            print()
    
    elif command == 'new':
        # Zeige neue Jobs
        new_jobs = bot.get_new_jobs()
        print(f'\n🆕 Neue Jobs: {len(new_jobs)}\n')
        
        for job in new_jobs:
            print(f'✨ {job.get("title")}')
            print(f'   📍 {job.get("commune")}')
            print(f'   📅 {job.get("found_at")}')
            print()
    
    else:
        print(f'Unbekannter Befehl: {command}')
        print('\nVerfügbare Befehle:')
        print('  check    - Führe Job-Prüfung durch')
        print('  summary  - Zeige Zusammenfassung')
        print('  list     - Liste alle Jobs auf (optional: Gemeinde)')
        print('  new      - Zeige neue Jobs')


if __name__ == '__main__':
    main()
