#!/usr/bin/env python3
"""
Schneller Test für Job Scraper
"""
import json
from job_scraper import JobScraper, JobTracker

print("🧪 JOB-BOT TEST\n")
print("=" * 60)

# 1. Config laden
print("1️⃣  Loading config.json...")
try:
    with open('config.json', 'r') as f:
        config = json.load(f)
    print(f"   ✅ {len(config['communes'])} Kommunen konfiguriert")
    for c in config['communes']:
        print(f"      - {c['name']}")
except Exception as e:
    print(f"   ❌ Fehler: {e}")
    exit(1)

# 2. Tracker prüfen
print("\n2️⃣  Checking Job Tracker...")
try:
    tracker = JobTracker()
    all_jobs = tracker.get_all_jobs()
    print(f"   ✅ {len(all_jobs)} Jobs bisher gefunden")
except Exception as e:
    print(f"   ❌ Fehler: {e}")
    exit(1)

# 3. Scraper initialisieren
print("\n3️⃣  Initializing Scraper...")
try:
    scraper = JobScraper(config)
    print("   ✅ Scraper ready")
except Exception as e:
    print(f"   ❌ Fehler: {e}")
    exit(1)

# 4. Scrape starten
print("\n4️⃣  Starting scrape (3 Kommunen Test)...")
print("-" * 60)
try:
    # Nur 3 Kommunen zum Testen
    test_config = config.copy()
    test_config['communes'] = config['communes'][:3]
    test_scraper = JobScraper(test_config)
    test_scraper.scrape_all_communes()
    
    new_jobs = test_scraper.get_new_jobs()
    print("-" * 60)
    print(f"\n✨ Neue Jobs gefunden: {len(new_jobs)}")
    
    if new_jobs:
        print("\nDetails:")
        for job in new_jobs[:5]:  # Nur erste 5
            print(f"\n   📌 {job['title']}")
            print(f"      Kommune: {job['commune']}")
            print(f"      URL: {job['url']}")
    
except Exception as e:
    print(f"❌ Fehler: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

print("\n" + "=" * 60)
print("✅ TEST ERFOLGREICH!")
