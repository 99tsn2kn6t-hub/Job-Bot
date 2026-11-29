#!/usr/bin/env python3
"""
Selenium-basierter Job Scraper für private Portale
Nutzt Browser-Automation für JavaScript-basierte Seiten
"""

import json
import hashlib
import os
import time
from datetime import datetime
from typing import List, Dict, Any

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager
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


class StepStoneScraper:
    """Scraper für StepStone.de mit Selenium"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
        self.driver = None
        self.base_url = "https://www.stepstone.de/jobs"
    
    def _init_driver(self):
        """Initialisiere Chrome WebDriver"""
        if not HAS_SELENIUM:
            return False
        
        try:
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)')
            
            self.driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=options
            )
            return True
        except Exception as e:
            print(f"  ⚠ WebDriver-Fehler: {e}")
            return False
    
    def _quit_driver(self):
        """Schließe Browser"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
    
    def scrape(self):
        """Scrape StepStone mit Selenium"""
        print("[StepStone] Selenium-Scraping starten...")
        
        if not self._init_driver():
            print("  ⚠ Selenium nicht verfügbar")
            return
        
        try:
            keywords = ['IT', 'SAP', 'Logistik', 'Projektmanagement']
            jobs_found = 0
            
            for keyword in keywords:
                try:
                    # Navigiere zu Search-Seite
                    url = f"{self.base_url}/?kw={keyword}&l=Baden-Württemberg&sort=0"
                    print(f"  🔍 Suche: {keyword}")
                    
                    self.driver.get(url)
                    time.sleep(2)  # Warte auf JavaScript
                    
                    # Warte auf Job-Listings
                    wait = WebDriverWait(self.driver, 5)
                    job_elements = wait.until(
                        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "a.jobtitle"))
                    )
                    
                    # Extrahiere bis zu 5 Jobs pro Keyword
                    for job_elem in job_elements[:5]:
                        try:
                            title = job_elem.text.strip()
                            job_url = job_elem.get_attribute('href')
                            
                            if not job_url or not title:
                                continue
                            
                            # Extrahiere Company
                            company = 'Unknown'
                            try:
                                company_elem = job_elem.find_element(
                                    By.XPATH, 
                                    ".//ancestor::div[@class='job-item']//a[@class='company-name']"
                                )
                                company = company_elem.text.strip()
                            except:
                                pass
                            
                            # Kurzbeschreibung
                            description = ''
                            try:
                                desc_elem = job_elem.find_element(
                                    By.XPATH,
                                    ".//ancestor::div[@class='job-item']//p[@class='job-snippet']"
                                )
                                description = desc_elem.text.strip()[:200]
                            except:
                                pass
                            
                            # Filter prüfen
                            if not self.filter.is_relevant(title, description, keyword):
                                continue
                            
                            # Job hinzufügen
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
                        
                        except Exception as e:
                            pass
                    
                    time.sleep(1)  # Rate limiting
                
                except Exception as e:
                    print(f"    ⚠ Fehler bei '{keyword}': {e}")
            
            print(f"  ✓ StepStone: {jobs_found} Jobs")
        
        finally:
            self._quit_driver()


class MonsterScraper:
    """Scraper für Monster.de mit Selenium"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
        self.driver = None
        self.base_url = "https://www.monster.de/jobs/suche"
    
    def _init_driver(self):
        """Initialisiere Chrome WebDriver"""
        if not HAS_SELENIUM:
            return False
        
        try:
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)')
            
            self.driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=options
            )
            return True
        except Exception as e:
            print(f"  ⚠ WebDriver-Fehler: {e}")
            return False
    
    def _quit_driver(self):
        """Schließe Browser"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
    
    def scrape(self):
        """Scrape Monster mit Selenium"""
        print("[Monster] Selenium-Scraping starten...")
        
        if not self._init_driver():
            print("  ⚠ Selenium nicht verfügbar")
            return
        
        try:
            keywords = ['IT', 'SAP', 'Logistik']
            jobs_found = 0
            
            for keyword in keywords:
                try:
                    url = f"{self.base_url}/?q={keyword}&where=Baden-Württemberg"
                    print(f"  🔍 Suche: {keyword}")
                    
                    self.driver.get(url)
                    time.sleep(2)
                    
                    # Warte auf Job-Items
                    wait = WebDriverWait(self.driver, 5)
                    job_items = wait.until(
                        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div[data-jobid]"))
                    )
                    
                    for item in job_items[:5]:
                        try:
                            # Titel
                            title_elem = item.find_element(By.CSS_SELECTOR, "h2")
                            title = title_elem.text.strip()
                            
                            # URL
                            job_url = ''
                            try:
                                link_elem = item.find_element(By.CSS_SELECTOR, "a")
                                job_url = link_elem.get_attribute('href')
                            except:
                                pass
                            
                            if not title or not job_url:
                                continue
                            
                            # Company
                            company = 'Unknown'
                            try:
                                company_elem = item.find_element(By.CSS_SELECTOR, "div.company")
                                company = company_elem.text.strip()
                            except:
                                pass
                            
                            # Beschreibung
                            description = ''
                            try:
                                desc_elem = item.find_element(By.CSS_SELECTOR, "p.job-snippet-description")
                                description = desc_elem.text.strip()[:200]
                            except:
                                pass
                            
                            if not self.filter.is_relevant(title, description, keyword):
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
                        
                        except Exception as e:
                            pass
                    
                    time.sleep(1)
                
                except Exception as e:
                    print(f"    ⚠ Fehler bei '{keyword}': {e}")
            
            print(f"  ✓ Monster: {jobs_found} Jobs")
        
        finally:
            self._quit_driver()


class IndeedScraper:
    """Scraper für Indeed.de mit Selenium"""
    
    def __init__(self, tracker, filter_obj):
        self.tracker = tracker
        self.filter = filter_obj
        self.driver = None
        self.base_url = "https://de.indeed.com/jobs"
    
    def _init_driver(self):
        """Initialisiere Chrome WebDriver"""
        if not HAS_SELENIUM:
            return False
        
        try:
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)')
            
            self.driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=options
            )
            return True
        except Exception as e:
            print(f"  ⚠ WebDriver-Fehler: {e}")
            return False
    
    def _quit_driver(self):
        """Schließe Browser"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
    
    def scrape(self):
        """Scrape Indeed mit Selenium"""
        print("[Indeed] Selenium-Scraping starten...")
        
        if not self._init_driver():
            print("  ⚠ Selenium nicht verfügbar")
            return
        
        try:
            keywords = ['IT', 'SAP', 'Logistik', 'Projektmanagement']
            jobs_found = 0
            
            for keyword in keywords:
                try:
                    # Indeed Search URL
                    url = f"{self.base_url}?q={keyword}&l=Baden-Württemberg"
                    print(f"  🔍 Suche: {keyword}")
                    
                    self.driver.get(url)
                    time.sleep(2)
                    
                    # Warte auf Job-Links
                    wait = WebDriverWait(self.driver, 5)
                    job_links = wait.until(
                        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "span.hiringCompanyName"))
                    )
                    
                    # Finde job cards
                    job_cards = self.driver.find_elements(By.CSS_SELECTOR, "div.job_seen_beacon")
                    
                    for card in job_cards[:5]:
                        try:
                            # Titel
                            title_elem = card.find_element(By.CSS_SELECTOR, "h2 span")
                            title = title_elem.text.strip()
                            
                            # URL aus Link
                            link_elem = card.find_element(By.CSS_SELECTOR, "a[data-jk]")
                            job_url = link_elem.get_attribute('href')
                            
                            if not job_url:
                                job_url = f"https://de.indeed.com{link_elem.get_attribute('href')}" if link_elem.get_attribute('href').startswith('/') else ''
                            
                            if not title or not job_url:
                                continue
                            
                            # Company
                            company = 'Unknown'
                            try:
                                company_elem = card.find_element(By.CSS_SELECTOR, "span.hiringCompanyName")
                                company = company_elem.text.strip()
                            except:
                                pass
                            
                            # Snippet/Beschreibung
                            description = ''
                            try:
                                desc_elem = card.find_element(By.CSS_SELECTOR, "div.job-snippet")
                                description = desc_elem.text.strip()[:200]
                            except:
                                pass
                            
                            if not self.filter.is_relevant(title, description, keyword):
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
                        
                        except Exception as e:
                            pass
                    
                    time.sleep(1)
                
                except Exception as e:
                    print(f"    ⚠ Fehler bei '{keyword}': {e}")
            
            print(f"  ✓ Indeed: {jobs_found} Jobs")
        
        finally:
            self._quit_driver()


class SeleniumPrivateScraper:
    """Master-Klasse für Selenium-basierte Private Scraper"""
    
    def __init__(self):
        self.tracker = PrivateJobTracker()
        self.filter = JobFilter()
    
    def run(self):
        """Führe alle Scraper aus"""
        print("\n" + "="*60)
        print("🌐 SELENIUM BROWSER-AUTOMATION SCRAPER")
        print("   Echte Scraper für private Job-Portale")
        print("="*60 + "\n")
        
        if not HAS_SELENIUM:
            print("⚠️  Selenium/Chrome nicht verfügbar")
            print("   Installiere: pip install selenium webdriver-manager")
            return
        
        # Indeed
        indeed = IndeedScraper(self.tracker, self.filter)
        indeed.scrape()
        
        # StepStone
        stepstone = StepStoneScraper(self.tracker, self.filter)
        stepstone.scrape()
        
        # Monster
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
    scraper = SeleniumPrivateScraper()
    scraper.run()
