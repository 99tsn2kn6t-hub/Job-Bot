# 🤖 Job-Bot Home Assistant Integration - Dateiübersicht

## 📂 Neue Dateien in diesem Update

### 🔧 Integration Scripts

#### `ha_integration.py` (9 KB)
**Zweck:** Verbindung zwischen Job-Bot und Home Assistant

**Funktionen:**
- ✅ Verbindung zu Home Assistant testen
- ✅ Jobs als State-Entities veröffentlichen
- ✅ Automatische Benachrichtigungen auf iPhone
- ✅ Event-System für Automationen

**Nutzung:**
```python
from ha_integration import HomeAssistantIntegration

ha = HomeAssistantIntegration(url='http://192.168.178.201:8123', token='TOKEN')
ha.test_connection()
ha.publish_jobs_to_ha(jobs)
ha.notify_new_jobs(new_jobs)
```

**Abhängigkeiten:**
- `requests` (HTTP Requests)

---

#### `job_bot_master.py` (12 KB)
**Zweck:** Zentrale Steuerung für Job-Bot

**Funktionen:**
- ✅ Komplette Prüfung durchführen (Scraper + HA + Email)
- ✅ Job-Tracker verwalten
- ✅ Statistiken generieren
- ✅ CLI für Debugging

**Nutzung:**
```bash
# Führe Prüfung durch
python3 job_bot_master.py check

# Zeige Zusammenfassung
python3 job_bot_master.py summary

# Liste Jobs auf
python3 job_bot_master.py list [gemeinde]

# Zeige neue Jobs
python3 job_bot_master.py new
```

**Features:**
- Logging zu Datei
- Fehlerbehandlung
- Statistiken pro Gemeinde
- JSON Persistence

---

#### `test_ha_integration.py` (13 KB)
**Zweck:** Validiere die komplette HA Integration

**Teste:**
- ✅ config.json existiert und ist vollständig
- ✅ Home Assistant Verbindung
- ✅ HA Services verfügbar
- ✅ State Entity Erstellung
- ✅ Event Funktion
- ✅ Email Konfiguration
- ✅ Gemeinden Konfiguration
- ✅ Integration Scripts vorhanden

**Nutzung:**
```bash
python3 test_ha_integration.py
```

**Ausgabe:**
```
✅ 9 Tests bestanden
⚠️  0 Warnungen
❌ 0 Fehler

🎉 Alles sieht gut aus!
```

---

### 📚 Dokumentation

#### `HA_INTEGRATION.md` (9.5 KB)
**Zweck:** Vollständige Setup-Anleitung für Home Assistant

**Inhalte:**
- 🔧 Installation (Docker/TrueNAS)
- ⚙️ Konfiguration
- 📱 iPhone Integration
- 🎨 Dashboard Setup
- 🤖 Automation Einrichtung
- 🔐 Sicherheit
- 🐛 Troubleshooting

**Best Practice:** Für detailliertes Verständnis lesen

---

#### `HA_QUICKSTART.md` (5.3 KB)
**Zweck:** Schnelle 5-Minuten-Anleitung

**Inhalte:**
- 🎯 10 kurze Schritte
- ⚡ Token erstellen
- 📱 iPhone Benachrichtigungen testen
- ✨ Dashboard einrichten
- 🔄 Automation testen

**Best Practice:** Für schnellen Start lesen

---

#### `IMPLEMENTATION_CHECKLIST.md` (9.2 KB)
**Zweck:** Schritt-für-Schritt Implementierungs-Guide

**Phasen:**
1. Vorbereitung ✅
2. HA Setup
3. Dateien aktualisieren
4. HA Konfiguration
5. Automationen
6. Scraper Integration
7. Tests
8. Monitoring

**Best Practice:** Abhaken während Implementierung

---

#### `home_assistant_dashboard.yaml` (6.7 KB)
**Zweck:** Vorkonfiguriertes Dashboard für Job-Bot

**Enthält:**
- 🎨 Title Cards
- 📊 Statistik Karten
- 🏢 Jobs pro Gemeinde
- 🎛️ Steuerung (An/Aus)
- 📈 Automatisch aktualisiert

**Nutzung:**
1. Datei Inhalt kopieren
2. HA Dashboard → Importieren
3. Fertig!

---

### 🔧 Konfiguration

#### `config_extended.json` (2.9 KB)
**Zweck:** Erweiterte Konfigurationsvorlage

**Neue Felder:**
- Home Assistant Einstellungen
- Scraper-Optionen
- Logging-Level
- Automation Schedule

**Best Practice:** Merge mit deiner config.json

---

## 🎯 Quick Navigation

### Ich möchte...

**...Home Assistant Setup verstehen**
→ Lese: `HA_INTEGRATION.md`

**...Schnell starten (5 Min)**
→ Lese: `HA_QUICKSTART.md`

**...Schritt-für-Schritt implementieren**
→ Folge: `IMPLEMENTATION_CHECKLIST.md`

**...Integration testen**
→ Führe aus: `python3 test_ha_integration.py`

**...Job-Bot zentral steuern**
→ Nutze: `job_bot_master.py`

**...Dashboard einrichten**
→ Importiere: `home_assistant_dashboard.yaml`

---

## 🔄 Workflow nach Installation

```
Daily (3x)
│
├─ 08:00 → job_scraper.py → ha_integration.py → Home Assistant
├─ 14:00 → (gleich wie oben)
└─ 20:00 → (gleich wie oben)
           ↓
       HA Dashboard aktualisiert
           ↓
       iPhone Benachrichtigung
           ↓
       job_tracker.json aktualisiert
```

---

## 📦 Abhängigkeiten

**Neue Python Packages:**
```
requests       # Home Assistant API Calls
json          # Already included
logging       # Already included
datetime      # Already included
os            # Already included
```

**Installation:**
```bash
pip install requests
```

---

## 🔐 Sicherheit

### WICHTIG: Niemals committen!
- ⚠️ HA_TOKEN
- ⚠️ Gmail App Password
- ⚠️ GitHub Token

### Stattdessen: Umgebungsvariablen
```bash
export HA_URL=http://192.168.178.201:8123
export HA_TOKEN=your_token_here
```

### .gitignore
```
.env
config.json (wenn Secrets enthält)
job_tracker.json
job_bot.log
```

---

## 🚀 Integration mit GitHub Actions

### Automatisch täglich:

`.github/workflows/job-bot.yml`
```yaml
name: Job-Bot Daily Check
on:
  schedule:
    - cron: '0 8,14,20 * * *'  # 3x täglich

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
      - run: pip install -r requirements.txt
      - run: python3 job_scraper.py
      - run: python3 ha_integration.py
        env:
          HA_URL: ${{ secrets.HA_URL }}
          HA_TOKEN: ${{ secrets.HA_TOKEN }}
```

---

## 📊 Dateigrößen

| Datei | Größe | Typ |
|-------|-------|-----|
| ha_integration.py | 9 KB | Python |
| job_bot_master.py | 12 KB | Python |
| test_ha_integration.py | 13 KB | Python |
| HA_INTEGRATION.md | 9.5 KB | Doku |
| HA_QUICKSTART.md | 5.3 KB | Doku |
| IMPLEMENTATION_CHECKLIST.md | 9.2 KB | Doku |
| home_assistant_dashboard.yaml | 6.7 KB | YAML |
| config_extended.json | 2.9 KB | Config |
| **Total** | **~67 KB** | - |

---

## ✨ Features Matrix

| Feature | Datei | Status |
|---------|-------|--------|
| HA Verbindung | ha_integration.py | ✅ |
| Event System | ha_integration.py | ✅ |
| Entity Creation | ha_integration.py | ✅ |
| Benachrichtigungen | ha_integration.py | ✅ |
| Zentrale Steuerung | job_bot_master.py | ✅ |
| Job Tracking | job_bot_master.py | ✅ |
| Logging | job_bot_master.py | ✅ |
| Integration Tests | test_ha_integration.py | ✅ |
| Connection Test | test_ha_integration.py | ✅ |
| Config Validation | test_ha_integration.py | ✅ |
| Dashboard | home_assistant_dashboard.yaml | ✅ |
| Automation Templates | HA_INTEGRATION.md | ✅ |
| iOS Integration | HA_QUICKSTART.md | ✅ |

---

## 🎓 Lernpfad

**Tag 1:**
1. Lese: HA_QUICKSTART.md (5 Min)
2. Führe aus: test_ha_integration.py
3. Lese: HA_INTEGRATION.md (20 Min)

**Tag 2:**
1. Folge: IMPLEMENTATION_CHECKLIST.md Phase 1-3
2. Teste: python3 test_ha_integration.py
3. Setup: Home Assistant Dashboard

**Tag 3:**
1. Folge: IMPLEMENTATION_CHECKLIST.md Phase 4-8
2. Teste: Automationen manuell
3. Monitore: job_bot.log

**Tag 4+:**
1. Scraper Integration
2. GitHub Pages für alte Jobs
3. Weitere Gemeinden hinzufügen

---

## 🐛 Häufige Fehler

### "ModuleNotFoundError: requests"
```bash
pip install requests
```

### "Cannot connect to Home Assistant"
- Prüfe: http://192.168.178.201:8123 erreichbar?
- Prüfe: Firewall Port 8123?
- Prüfe: Home Assistant läuft?

### "Invalid token"
- Erneuere: Long-Lived Access Token in HA
- Update: GitHub Secrets

### "No notify service"
- Starte: Home Assistant neu
- Prüfe: Mobile App einmal öffnet (Initialisierung)

---

## 🔄 Version History

| Version | Datum | Änderungen |
|---------|-------|-----------|
| 1.0 | 2024-11-28 | Initial Release |
| 1.1 | 2024-11-29 | HA Integration hinzugefügt |
| 1.2 | 2024-11-29 | Test Script + Docs |

---

## 📞 Support

**Wenn etwas nicht funktioniert:**

1. ✅ Führe aus: `python3 test_ha_integration.py`
2. 📖 Lese: Troubleshooting in HA_INTEGRATION.md
3. 🔍 Prüfe: job_bot.log
4. 📢 Öffne: GitHub Issue mit Fehlermeldung

---

**Viel Erfolg mit Job-Bot! 🚀**

Fragen? → GitHub Issues
Support? → HA Community Forum
Fehler gefunden? → Pull Request 😊
