# 🎯 Job-Bot Home Assistant - Implementierungs-Checkliste

## Phase 1️⃣: Vorbereitung ✅ (Erledigt)

- [x] Home Assistant auf TrueNAS Scale installiert
- [x] Home Assistant läuft auf 192.168.178.201:8123
- [x] iPhone App installiert
- [x] GitHub Repository "Job-Bot" erstellt
- [x] GitHub Secrets konfiguriert

---

## Phase 2️⃣: Home Assistant Setup (Jetzt!)

### Schritt 1: Long-Lived Access Token erstellen

- [ ] Home Assistant öffnen: http://192.168.178.201:8123
- [ ] Profil-Symbol oben rechts → Einstellungen
- [ ] Scroll down → "Long-Lived Access Tokens"
- [ ] "Create token" → Name: "Job-Bot"
- [ ] Token kopieren und speichern ⚠️

### Schritt 2: GitHub Secrets aktualisieren

- [ ] Job-Bot Repository → Settings
- [ ] "Secrets and variables" → "Actions"
- [ ] Secret hinzufügen:
  - Name: `HA_URL`
  - Value: `http://192.168.178.201:8123`
- [ ] Secret hinzufügen:
  - Name: `HA_TOKEN`
  - Value: *Dein Token von oben*

### Schritt 3: Integration Script testen

```bash
# In Job-Bot Verzeichnis:
python3 test_ha_integration.py
```

- [ ] Alle Tests bestanden ✅
- [ ] Oder: Fehler beheben und nochmal testen

---

## Phase 3️⃣: Dateien aktualisieren

### Schritt 4: config.json anpassen

```json
{
  "homeassistant": {
    "enabled": true,
    "url": "http://192.168.178.201:8123",
    "token": "{{ HA_TOKEN }}",
    "notify_service": "notify.mobile_app_iphone"
  }
}
```

- [ ] config.json aktualisiert

### Schritt 5: Python Scripts hinzufügen

- [ ] `ha_integration.py` → Job-Bot Verzeichnis
- [ ] `job_bot_master.py` → Job-Bot Verzeichnis
- [ ] `test_ha_integration.py` → Job-Bot Verzeichnis

### Schritt 6: Dokumentation hinzufügen

- [ ] `HA_INTEGRATION.md` → docs/
- [ ] `HA_QUICKSTART.md` → docs/
- [ ] `home_assistant_dashboard.yaml` → docs/

---

## Phase 4️⃣: Home Assistant Konfiguration

### Schritt 7: Configuration hinzufügen

**Methode A: GUI (einfacher)**
1. Home Assistant → Settings → Developer Tools
2. YAML Editor oder Configuration Reload

**Methode B: Datei (fortgeschritten)**
1. SSH zu TrueNAS
2. Datei: `/mnt/pool/config/configuration.yaml`

```yaml
# Am Ende der Datei hinzufügen:

shell_command:
  jobbot_run_scraper: "cd /mnt/pool/job-bot && python3 job_scraper.py && python3 ha_integration.py"

input_boolean:
  jobbot_notifications_enabled:
    name: "Job-Bot Benachrichtigungen"
    icon: mdi:bell
    initial: true
```

- [ ] configuration.yaml aktualisiert
- [ ] Home Assistant neu gestartet

### Schritt 8: Dashboard erstellen

**Option A: Automatisch importieren**
1. Home Assistant Dashboard
2. Optionen → Importieren
3. `home_assistant_dashboard.yaml` Inhalt kopieren
4. Fertig!

**Option B: Manuell erstellen**
1. Dashboard → Erstellen → Leeres Dashboard
2. Cards hinzufügen (siehe `HA_INTEGRATION.md`)

- [ ] Dashboard erstellt und sichtbar

---

## Phase 5️⃣: Automationen

### Schritt 9: Tägliche Prüfung einrichten

**In Home Assistant:**

1. Automations → Erstellen
2. Name: `🤖 Job-Bot - Tägliche Prüfung`
3. Trigger hinzufügen:
   - Zeitpunkt: 08:00 (Morgens)
   - Zeitpunkt: 14:00 (Mittags)
   - Zeitpunkt: 20:00 (Abends)
4. Action: Service `shell_command.jobbot_run_scraper`
5. Speichern

- [ ] Automation erstellt
- [ ] Automation ist "On"

### Schritt 10: Benachrichtigungen testen

**Test 1: State Entity**
1. Developer Tools → Services
2. Service: `homeassistant.turn_on`
3. Entity: `input_boolean.jobbot_notifications_enabled`
4. Prüfe: Entity ist grün/On

- [ ] Entity funktioniert

**Test 2: Benachrichtigung senden**
1. Developer Tools → Services
2. Service: `notify.mobile_app_iphone`
3. Data:
```json
{
  "title": "🤖 Job-Bot Test",
  "message": "Wenn du das siehst, funktioniert alles!"
}
```
4. Klick "Call Service"
5. Prüfe iPhone für Benachrichtigung

- [ ] Benachrichtigung auf iPhone erhalten ✅

---

## Phase 6️⃣: Job-Scraper Integration

### Schritt 11: Scraper anpassen

**In `job_scraper.py`:**

Am Ende des Scripts hinzufügen:

```python
# Home Assistant Integration
if __name__ == '__main__':
    jobs = main()  # Deine Funktion
    
    # Verbinde mit Home Assistant
    from ha_integration import HomeAssistantIntegration
    import os
    
    ha = HomeAssistantIntegration(
        url=os.getenv('HA_URL', 'http://192.168.178.201:8123'),
        token=os.getenv('HA_TOKEN')
    )
    
    # Veröffentliche Jobs
    if ha.test_connection():
        ha.publish_jobs_to_ha(jobs)
        
        # Benachrichtige über neue Jobs
        new_jobs = [j for j in jobs if j.get('is_new')]
        if new_jobs:
            ha.notify_new_jobs(new_jobs)
```

- [ ] job_scraper.py aktualisiert

### Schritt 12: Umgebungsvariablen einrichten

**Lokal (.env Datei - nicht in Git!):**
```
HA_URL=http://192.168.178.201:8123
HA_TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
GMAIL_USER=deine-email@gmail.com
GMAIL_PASSWORD=xxxx xxxx xxxx xxxx
```

- [ ] .env Datei erstellt (und in .gitignore!)

**GitHub Actions (.github/workflows/):**
- Secrets sind bereits konfiguriert ✅

---

## Phase 7️⃣: Finalte Tests

### Schritt 13: Integration Script testen

```bash
# In Job-Bot Verzeichnis:
python3 ha_integration.py
```

Erwartete Ausgabe:
```
✅ Verbunden mit Home Assistant: Home
✅ Entity erstellt/updated: sensor.jobbot_active_jobs
✅ Event gesendet: jobbot_jobs_updated
```

- [ ] Script läuft fehlerfrei

### Schritt 14: Vollständiger Workflow testen

```bash
# Führe Scraper aus
python3 job_scraper.py

# Dashboard sollte jetzt aktualisiert sein
# und HA sollte Benachrichtigung gesendet haben
```

- [ ] Jobs werden gescraped ✅
- [ ] Home Assistant Dashboard aktualisiert ✅
- [ ] Benachrichtigung auf iPhone erhalten ✅

### Schritt 15: Automation testen

1. Home Assistant Automation öffnen
2. "🤖 Job-Bot - Tägliche Prüfung" anklicken
3. "Execute" / "Ausführen"
4. Logs prüfen

- [ ] Automation läuft ohne Fehler

---

## Phase 8️⃣: Monitoring & Optimierung

### Schritt 16: Logs überwachen

**Home Assistant Logs:**
```
Settings → System → Logs
(suche nach "jobbot")
```

- [ ] Logs erscheinen regelmäßig
- [ ] Keine Fehler sichtbar

**Job-Bot Logs:**
```bash
tail -f job_bot.log
```

- [ ] Log-Datei wird erstellt
- [ ] Logs sind aussagekräftig

### Schritt 17: Performance optimieren

- [ ] Scraper-Timeout angepasst (nicht zu kurz)
- [ ] Benachrichtigungen nicht zu häufig
- [ ] Cache aktiviert (schnellere Requests)

### Schritt 18: Weitere Features

- [ ] GitHub Pages für alte Jobs erstellen
- [ ] JSON-Archive für Historische Daten
- [ ] Email-Digest (täglich/wöchentlich)
- [ ] Zusätzliche Gemeinden hinzufügen

---

## ✨ Ergebnis nach allen Phasen

| Feature | Status | Beweis |
|---------|--------|--------|
| Home Assistant Dashboard | ✅ Fertig | Dashboard sichtbar |
| Job-Statistiken live | ✅ Fertig | Entity zeigt Zahlen |
| iPhone Benachrichtigungen | ✅ Fertig | Benachrichtigung erhalten |
| Tägliche Prüfung 3x | ✅ Fertig | Automation aktiv |
| Email-Versand | ✅ Vorbereitet | Benachrichtigung testen |
| Alte Jobs aufrufen | ⏳ Vorbereitet | GitHub Pages/JSON |

---

## 🐛 Wenn etwas nicht funktioniert

### "Home Assistant nicht erreichbar"
```bash
# Teste:
curl http://192.168.178.201:8123/api/config

# Prüfe:
- IP-Adresse korrekt?
- Port 8123 offen?
- Home Assistant läuft?
```

### "Token ungültig"
```bash
# Erneuer den Token:
1. Home Assistant → Profil
2. Long-Lived Access Tokens
3. Alten Token löschen
4. Neuen Token erstellen
5. GitHub Secrets aktualisieren
```

### "Benachrichtigungen nicht funktionieren"
```bash
1. HA App einmal öffnen (Initialisierung)
2. Benachrichtigungen in iOS erlauben
3. Test: Developer Tools → Services → notify.mobile_app_iphone
```

### "Automation läuft nicht"
```bash
1. Automation ist "On"?
2. Logs prüfen: Settings → System → Logs
3. Neustart: Settings → System → Restart Home Assistant
```

---

## 📞 Support & Hilfe

| Problem | Lösung |
|---------|--------|
| Home Assistant Setup | Siehe: `HA_INTEGRATION.md` |
| Schnellstart (5 Min) | Siehe: `HA_QUICKSTART.md` |
| Integration Script Test | `python3 test_ha_integration.py` |
| HA Community | https://community.home-assistant.io/ |
| GitHub Issues | Dein Repository |

---

## 🎓 Nächste Schritte nach Fertigstellung

1. **Erweiterte HA Features**
   - [ ] Gauge Cards für schönere Statistiken
   - [ ] Conditional Cards nur bei neuen Jobs
   - [ ] History Graphs über Zeit

2. **GitHub Pages Dashboard**
   - [ ] HTML-Seite für alte Jobs
   - [ ] Suchfunktion
   - [ ] Filter nach Gemeinde
   - [ ] Export zu CSV/JSON

3. **Weitere Gemeinden**
   - [ ] Schorndorf hinzufügen
   - [ ] Plüderhausen hinzufügen
   - [ ] Weitere auf Anfrage

4. **Mobile Features**
   - [ ] iOS Shortcuts
   - [ ] Apple Watch Benachrichtigungen
   - [ ] Siri Integration

---

## ✅ Abschließende Checkliste

- [ ] Phase 1 (Vorbereitung): ✅ Erledigt
- [ ] Phase 2 (HA Setup): ✅ Erledigt
- [ ] Phase 3 (Dateien): ✅ Erledigt
- [ ] Phase 4 (HA Konfiguration): ✅ Erledigt
- [ ] Phase 5 (Automationen): ✅ Erledigt
- [ ] Phase 6 (Scraper Integration): ✅ Erledigt
- [ ] Phase 7 (Tests): ✅ Erledigt
- [ ] Phase 8 (Monitoring): ✅ Erledigt

**Herzlichen Glückwunsch! 🎉 Job-Bot läuft jetzt vollständig!**

---

**Geschätzter Zeitaufwand:**
- Vorbereitung: 10 Min
- HA Setup: 15 Min
- Dateien & Konfiguration: 20 Min
- Tests & Debugging: 15 Min
- **Total: ca. 60 Minuten**

Du schaffst das! 🚀
