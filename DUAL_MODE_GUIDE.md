# 🤖 Job-Bot Dual-Mode Guide

## 📋 Übersicht

Der Job-Bot kann jetzt **zwei Quellen** kombinieren:
1. **🏢 Öffentliche Stellen** - Kommunen & Städte
2. **🏭 Private Jobs** - Freie Wirtschaft

Alles lädt in eine **gemeinsame job_tracker.json** mit dem **`source`-Feld** zur Unterscheidung.

## 🚀 Schnelleinstieg

### 1. Lokales Testen

```bash
# Server starten
python3 -m http.server 8888

# In neuem Terminal: Scraper laufen
python3 job_scraper_master.py

# Browser öffnen
open http://localhost:8888/dashboard.html
```

### 2. Dashboard-Tabs
- **🏢 Kommunen**: Zeigt 9 öffentliche Jobs (Fellbach, Weinstadt, etc.)
- **🏭 Wirtschaft**: Zeigt private Jobs (3 Demo-Jobs zur Zeit)

### 3. Filter
- **Interessen**: IT, SAP, Logistik, Projektmanagement, Sonstiges
- **Region** (bei Kommunen): Gemeinden auswählen
- **Portal** (bei Wirtschaft): Demo, GitHub Jobs, etc.
- **Keyword**: Suche nach Titel

## 🏗️ Architektur

```
┌─────────────────────────────────────────┐
│   job_scraper_master.py (Orchestrator)  │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────────┐                   │
│  │ job_scraper_smart.py                 │
│  │ (Public Sector)  │                   │
│  │ ✓ 9 Jobs        │                   │
│  │ ✓ source: public │                   │
│  └──────────────────┘                   │
│                                         │
│  ┌──────────────────────────────────┐   │
│  │ job_scraper_private_api.py        │   │
│  │ (Private Sector)                  │   │
│  │ ✓ 3 Demo Jobs                     │   │
│  │ ✓ source: private                 │   │
│  │ Fallback: Selenium, HTTP, APIs    │   │
│  └──────────────────────────────────┘   │
│                                         │
└─────────────────────────────────────────┘
            ⬇️
    ┌──────────────────────┐
    │  job_tracker.json    │
    │  (Kombiniert)        │
    │  12 Jobs insgesamt   │
    └──────────────────────┘
            ⬇️
    ┌──────────────────────┐
    │  dashboard.html      │
    │  (Tab-Interface)     │
    └──────────────────────┘
```

## 📊 job_tracker.json Struktur

```json
{
  "jobs": [
    {
      "commune": "Fellbach",
      "title": "Referent Finanzen (m/w/d)",
      "url": "https://...",
      "company": "Stadt Fellbach",
      "portal": "mein-check-in",
      "source": "public",
      "description": "...",
      "hash": "...",
      "discovered_at": "2026-11-29T19:10:39...",
      "scraped_at": "2026-11-29T19:05:39..."
    },
    {
      "commune": "Stuttgart",
      "title": "Senior Full-Stack Developer (m/w/d)",
      "url": "https://...",
      "company": "TechCorp AG",
      "portal": "Demo",
      "source": "private",
      "description": "...",
      "hash": "...",
      "discovered_at": "2026-11-29T19:10:39...",
      "scraped_at": "2026-11-29T19:10:39..."
    }
  ],
  "last_checked": "2026-11-29T19:10:39..."
}
```

## 🔧 Scraper Details

### 🏢 Public Sector: `job_scraper_smart.py`
- **Quelle**: mein-check-in.de Portal
- **Orte**: Alle Gemeinden im Rems-Murr, Ostalbkreis, Esslingen, Göppingen, Stuttgart
- **Filter**: 
  - Include: IT, SAP, Logistik, Projektmanagement, Sonstiges
  - Exclude: Pädagogik, Ausbildung, Teilzeit, Minijob
  - Nur: Vollzeit + Festeinstellung
- **Duplikaterkennung**: MD5-Hash (commune-title-url)

### 🏭 Private Sector: `job_scraper_private_api.py`
- **Quellen**:
  - GitHub Jobs API (kostenlos, kein Key nötig)
  - Demo-Jobs für Testing
- **Filter**: Gleich wie öffentlich
- **Duplikaterkennung**: MD5-Hash (portal-title-company)
- **Fallbacks**:
  - `job_scraper_private_hybrid.py` - HTTP + Selenium
  - `job_scraper_selenium.py` - Browser-Automation (optional)

## 🎯 Filter-Logik (beide Scraper identisch)

```python
def is_relevant(title, description, job_type):
    text = f"{title} {description} {job_type}".lower()
    
    # 1. Muss MINDESTENS ein Include-Keyword haben
    if not any(kw in text for kw in include_keywords):
        return False
    
    # 2. DARF KEIN Exclude-Keyword haben
    if any(kw in text for kw in exclude_keywords):
        return False
    
    # 3. Nur Vollzeit (wenn angegeben)
    if 'teilzeit' in job_type.lower():
        return False
    
    return True
```

## 🖥️ Dashboard JavaScript-Filter

```javascript
// Tab: Wechsel zwischen Kommunen & Wirtschaft
// Sidebar: Filtert nach Region/Portal
// Interessen: Filtert nach Keywords
// Keyword: Suche im Titel

// Wichtig: source field wird für Tab-Filterung verwendet
jobs.filter(job => activeTab === 'public' ? job.source === 'public' : job.source === 'private')
```

## 📈 Nächste Schritte

### 1. Echte Private Scraper aktivieren
```bash
# Variante A: GitHub Jobs API (funktioniert jetzt)
# - Braucht Internet
# - Keine API-Keys nötig

# Variante B: Weitere APIs hinzufügen
# - StepStone API (kostenpflichtig)
# - Indeed API (benötigt Publisher ID)
# - Monster API (benötigt Key)

# Variante C: Selenium Browser-Automation
# - job_scraper_selenium.py ist vorbereitet
# - Braucht Chrome/Chromium
# - Kann JavaScript-Seiten rendern
```

### 2. Email-Benachrichtigungen
```bash
# Datei: ha_integration.py
# Features:
# - Neue Jobs per Gmail/Outlook
# - Nur seit letzter Prüfung
# - Mit Direktlinks
```

### 3. Home Assistant Integration
```bash
# Datei: ha_integration.py
# Features:
# - REST API Call an TrueNAS Scale Home Assistant
# - Persistent Notifications
# - Custom Card Integration
```

### 4. GitHub Actions Daily Run
```bash
# Datei: .github/workflows/daily-job-check.yml
# Features:
# - Täglich um 09:00 Uhr
# - Auto-Commit neuer Jobs
# - Email/Notifications an Secrets
```

## 🧪 Test Commands

```bash
# Test öffentliche Scraper einzeln
python3 job_scraper_smart.py

# Test private Scraper einzeln
python3 job_scraper_private_api.py

# Test Master (beide kombiniert)
python3 job_scraper_master.py

# Dashboard-Server starten
python3 -m http.server 8888

# Job-Tracker inspizieren
cat job_tracker.json | python3 -m json.tool
```

## 🐛 Häufige Probleme

### "Keine privaten Jobs gefunden"
- **Ursache**: GitHub API nicht erreichbar
- **Lösung**: Internet-Verbindung prüfen oder Demo-Jobs verwenden

### "Dashboard zeigt nur einen Tab"
- **Ursache**: Alte version von browser geladen
- **Lösung**: `Ctrl+Shift+R` (Hard Refresh) im Browser

### "Source-Feld fehlt in alten Jobs"
- **Ursache**: Jobs wurden vor dem Update hinzugefügt
- **Lösung**: `job_tracker.json` löschen und neu scrapen

```bash
rm job_tracker.json
python3 job_scraper_master.py
```

### "Duplikate erscheinen"
- **Ursache**: Hash-Kollidionen oder unterschiedliche Portal-Namen
- **Lösung**: Prüfe die `get_job_hash()` Methode

## 📝 Logs & Debugging

```bash
# Verbose Scraping
python3 job_scraper_master.py 2>&1 | tee scraping.log

# JSON validieren
python3 -m json.tool job_tracker.json > /dev/null && echo "✓ JSON valid"

# Job-Statistik
python3 << 'PYTHON'
import json
with open('job_tracker.json') as f:
    data = json.load(f)
    jobs = data['jobs']
    print(f"Total: {len(jobs)}")
    print(f"Public: {len([j for j in jobs if j.get('source') == 'public'])}")
    print(f"Private: {len([j for j in jobs if j.get('source') == 'private'])}")
PYTHON
```

## 🚀 Deployment auf GitHub Actions

```bash
# Secrets setzen in GitHub
# - GMAIL_USER / GMAIL_PASS
# - HA_URL / HA_TOKEN

# Workflow testen
git push

# Im GitHub Actions UI prüfen:
# - Actions > Daily Job Bot Check > Run workflow
```

---

**Zuletzt aktualisiert**: 2026-11-29
**Version**: 2.0 (Dual-Mode)
**Status**: ✅ Testing erfolgreich
