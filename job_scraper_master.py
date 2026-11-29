"""
Master Job Scraper - Kombiniert öffentliche Stellen und private Jobs
Lädt beide Sources in eine job_tracker.json
"""

import subprocess
import json
from datetime import datetime

def run_public_scraper():
    """Führe öffentlichen Scraper aus"""
    print("\n" + "="*60)
    print("🏢 ÖFFENTLICHE STELLEN (Kommunen)")
    print("="*60)
    result = subprocess.run(['python3', 'job_scraper_smart.py'], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr and 'NotOpenSSLWarning' not in result.stderr:
        print("Fehler:", result.stderr)
    return True

def run_private_scraper():
    """Führe privaten API-Scraper aus"""
    print("\n" + "="*60)
    print("🏭 PRIVATE JOBS (Wirtschaft)")
    print("="*60)
    result = subprocess.run(['python3', 'job_scraper_private_api.py'], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr and 'NotOpenSSLWarning' not in result.stderr:
        print("Fehler:", result.stderr)
    return True

def main():
    print("\n" + "="*70)
    print("🤖 JOB-BOT MASTER SCRAPER")
    print("   Öffentliche Stellen + Private Jobs kombiniert")
    print("="*70)
    
    # Führe beide Scraper aus
    run_public_scraper()
    run_private_scraper()
    
    # Finale Statistik
    try:
        with open('job_tracker.json', 'r') as f:
            data = json.load(f)
            jobs = data.get('jobs', [])
            public = [j for j in jobs if j.get('source') == 'public']
            private = [j for j in jobs if j.get('source') == 'private']
            
            print("\n" + "="*70)
            print("📊 ZUSAMMENFASSUNG")
            print("="*70)
            print(f"✓ Öffentliche Stellen:  {len(public)} Jobs")
            print(f"✓ Private Jobs:         {len(private)} Jobs")
            print(f"✓ INSGESAMT:            {len(jobs)} Jobs")
            print(f"✓ Zuletzt aktualisiert: {data.get('last_checked', 'N/A')}")
            print("="*70 + "\n")
    except Exception as e:
        print(f"Fehler beim Laden der Job-Statistik: {e}")

if __name__ == '__main__':
    main()



