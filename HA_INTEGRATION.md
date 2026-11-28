# 🏠 Home Assistant Integration - Komplettes Setup

## 📋 Überblick

Das Job-Bot Dashboard in Home Assistant zeigt:
- ✅ Aktive Stellenangebote gesamt
- ✅ Neue Stellenangebote pro Tag
- ✅ Jobs pro Gemeinde (live Statistiken)
- ✅ Automatische Benachrichtigungen auf deinem iPhone
- ✅ Automatische tägliche Prüfung (3x täglich)
- ✅ Dashboard mit detaillierter Übersicht

---

## 🔧 Installation & Setup

### Schritt 1: Home Assistant bereitstellen

**Option A: Über Docker in TrueNAS Scale**

```bash
# In TrueNAS Scale:
# 1. Gehe zu "Apps" → "Available Apps"
# 2. Suche nach "Home Assistant" oder "Homeassistant"
# 3. Installiere die Official App
# 4. Konfiguriere:
#    - Network: Host Network (für mDNS)
#    - Storage: Ein Persistent Volume für /config
#    - Port: Standard 8123
```

**Option B: Manuell über Docker**

```bash
docker run -d \
  --name homeassistant \
  --restart unless-stopped \
  --privileged \
  -e TZ=Europe/Berlin \
  -v /mnt/pool/config:/config \
  -p 8123:8123 \
  ghcr.io/home-assistant/home-assistant:stable
```

### Schritt 2: Erstkonfiguration (5 Minuten)

1. Öffne `http://192.168.178.201:8123`
2. Folge dem Setup-Wizard
3. Erstelle ein Benutzer-Konto
4. Speichere das **Long-Lived Access Token**:
   - Einstellungen → Benutzer (oben rechts)
   - Scroll down → "Long-Lived Access Tokens"
   - "Create token" → Name: `Job-Bot`
   - **Token speichern!** (du siehst ihn nur einmal)

### Schritt 3: Integration konfigurieren

1. Einstellungen → Devices & Services → Integrations
2. Suche nach "Shell Command" oder "Generic"
3. Falls nicht vorhanden, installiere:
   - **HACS** (Home Assistant Community Store)
   - **Mushroom Cards** (für besseres Dashboard)
   - **Button Card** (für Steuerung)

```yaml
# In /config/configuration.yaml hinzufügen:

homeassistant:
  unit_system: metric
  time_zone: Europe/Berlin
  language: de

http:
  server_port: 8123

logger:
  default: warning
  logs:
    homeassistant.jobbot: debug

# Shell Commands für Job-Bot
shell_command:
  jobbot_run_scraper: >
    cd /mnt/pool/job-bot && 
    python3 job_scraper.py && 
    python3 ha_integration.py

# Input Booleans
input_boolean:
  jobbot_notifications_enabled:
    name: "Job-Bot Benachrichtigungen"
    icon: mdi:bell
    initial: true

# Template Sensoren
template:
  - sensor:
      - name: "Job-Bot Status"
        unique_id: jobbot_status
        state: >
          {% if states('sensor.jobbot_active_jobs') != 'unknown' %}
            {{ states('sensor.jobbot_active_jobs') }} Jobs
          {% else %}
            Nicht verfügbar
          {% endif %}
```

### Schritt 4: Dashboard einrichten

**Option A: Dashboard importieren (einfach)**

1. Gehe zu: **Dashboard**
2. Klick auf drei Punkte oben rechts
3. Wähle: "Importieren"
4. Kopiere den Inhalt aus `home_assistant_dashboard.yaml`
5. Klick "Import"

**Option B: Manuell erstellen (etwas mehr Arbeit)**

1. Dashboard → "Erstellen" → "Leeres Dashboard"
2. Title: `Job-Bot`
3. Füge Card hinzu:
   - **Title Card**: "🤖 Job-Bot Dashboard"
   - **Entity Card**: `sensor.jobbot_active_jobs`
   - **Entity Card**: `sensor.jobbot_backnang`
   - **Entity Card**: `sensor.jobbot_fellbach`
   - **Entity Card**: `sensor.jobbot_korb`
   - **Entity Card**: `sensor.jobbot_welzheim`
   - **Entity Card**: `sensor.jobbot_winnenden`

### Schritt 5: Automationen einrichten

1. Automatisierung → "Erstellen"
2. Name: `🤖 Job-Bot - Tägliche Prüfung`
3. Trigger:
   - Zeitpunkt: `08:00`
   - Zeitpunkt: `14:00`
   - Zeitpunkt: `20:00`
4. Action:
   - Service: `shell_command.jobbot_run_scraper`

**Wiederhole für weitere Automatisierungen:**

```yaml
# In /config/automations.yaml
- id: jobbot_daily_check
  alias: "🤖 Job-Bot - Tägliche Prüfung"
  trigger:
    - platform: time
      at: "08:00:00"
    - platform: time
      at: "14:00:00"
    - platform: time
      at: "20:00:00"
  action:
    - service: shell_command.jobbot_run_scraper
  mode: single

- id: jobbot_notifications
  alias: "🤖 Job-Bot - iPhone Benachrichtigungen"
  trigger:
    - platform: event
      event_type: jobbot_new_jobs_found
  condition:
    - condition: state
      entity_id: input_boolean.jobbot_notifications_enabled
      state: "on"
  action:
    - service: notify.mobile_app_iphone
      data:
        title: "🎉 Neue Jobs gefunden!"
        message: "{{ trigger.event.data.count }} neue Stellenangebote"
```

---

## 📱 iPhone-Integration

### Schritt 1: Home Assistant App installieren

1. App Store → "Home Assistant"
2. Installieren
3. URL: `http://192.168.178.201:8123` (oder externe URL)
4. Benutzer & Token eingeben

### Schritt 2: Benachrichtigungen einrichten

**HA App → Einstellungen → Benachrichtigungen:**

1. Erlaube Benachrichtigungen
2. Wähle: "Job-Bot Benachrichtigungen" = enabled
3. Stelle sicher: "Mobile App Sensor" ist erkannt

### Schritt 3: Benachrichtigungen testen

```bash
# In der HA Developer Tools → Services
Service: notify.mobile_app_iphone
Data:
{
  "title": "Test",
  "message": "Wenn du das siehst, funktioniert es!"
}
```

---

## 🔐 Sicherheit

### WICHTIG: Token-Schutz

```yaml
# NIEMALS in GitHub pushen!
# Der Token ist wie ein Passwort!

# Nutze stattdessen Umgebungsvariablen:
# .env (nicht in git!)
HA_URL=http://192.168.178.201:8123
HA_TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Dann in ha_integration.py:
import os
from dotenv import load_dotenv

load_dotenv()
ha_url = os.getenv('HA_URL')
ha_token = os.getenv('HA_TOKEN')
```

### Firewall-Regeln

```bash
# Wenn du von außerhalb zugreifen willst:
# - Nutze Reverse Proxy (z.B. nginx/Traefik)
# - SSL/TLS aktivieren
# - IP-Whitelist
# - Fail2Ban für Login-Schutz
```

---

## 🚀 Integration mit Job-Bot Scraper

### Schritt 1: ha_integration.py integrieren

```python
# In job_scraper.py am Ende hinzufügen:

from ha_integration import HomeAssistantIntegration
import os
import json

# Nach dem Scraping:
jobs = get_all_jobs()  # Deine Funktion

# Verbinde mit HA
ha = HomeAssistantIntegration(
    url=os.getenv('HA_URL', 'http://192.168.178.201:8123'),
    token=os.getenv('HA_TOKEN')
)

# Veröffentliche Jobs
ha.publish_jobs_to_ha(jobs)

# Benachrichtige über neue Jobs
new_jobs = [j for j in jobs if j.get('is_new')]
if new_jobs:
    ha.notify_new_jobs(new_jobs)
```

### Schritt 2: Automation mit Cron

```bash
# In crontab (auf TrueNAS):
0 8,14,20 * * * cd /mnt/pool/job-bot && python3 job_scraper.py

# Oder noch besser - über HA Automation (siehe oben)
```

---

## 🎨 Dashboard-Customization

### Weitere Card-Optionen:

```yaml
# Gauge Card (Prozentual)
- type: gauge
  entity: sensor.jobbot_active_jobs
  min: 0
  max: 100
  needle: true

# History Stats (Statistiken über Zeit)
- type: history-stats
  entity: input_boolean.jobbot_notifications_enabled
  name: "Benachrichtigungen aktiv"
  period: week

# Conditional Card (Nur bei neuen Jobs zeigen)
- type: conditional
  conditions:
    - entity: sensor.jobbot_active_jobs
      state_not: "0"
  card:
    type: custom:button-card
    entity: sensor.jobbot_active_jobs
    name: "🔴 {{ state_attr('sensor.jobbot_active_jobs', 'neue_jobs') }} Neue Jobs!"
    color: red
```

---

## 🐛 Troubleshooting

### "Verbindung zu HA fehlgeschlagen"

```bash
# 1. Teste Verbindung:
curl -X GET \
  -H "Authorization: Bearer YOUR_TOKEN" \
  http://192.168.178.201:8123/api/config

# 2. Logs in HA anschauen:
# Settings → Logs → (suche nach jobbot oder Fehlern)

# 3. Token überprüfen:
# - Token zu kurz? → Neu generieren
# - IP korrekt? → 192.168.178.201:8123
```

### "Events werden nicht empfangen"

```yaml
# In configuration.yaml auf 'debug' setzen:
logger:
  logs:
    homeassistant.jobbot: debug
    homeassistant.automation: debug
```

### "iPhone erhält keine Benachrichtigungen"

1. Stelle sicher: HA App ist installiert
2. Benachrichtigungen sind erlaubt
3. `notify.mobile_app_iphone` existiert
4. Test: `Developer Tools → Services → notify.mobile_app_iphone`

---

## 📊 Monitoring & Logs

### Logs auf TrueNAS anschauen

```bash
# Docker Container Logs
docker logs -f homeassistant

# HA Logs direkt
tail -f /mnt/pool/config/home-assistant.log

# Job-Bot Logs
tail -f /mnt/pool/job-bot/job_bot.log
```

### HA Events debuggen

```python
# Developer Tools in HA öffnen:
# Settings → Developer Tools → Events

# Job-Bot Events filtern:
# Event type: jobbot_new_jobs_found
# oder: jobbot_jobs_updated
```

---

## ✅ Checkliste für vollständige Integration

- [ ] Home Assistant läuft auf TrueNAS (192.168.178.201:8123)
- [ ] Long-Lived Access Token wurde erstellt und gespeichert
- [ ] `ha_integration.py` in Job-Bot Verzeichnis
- [ ] `configuration.yaml` wurde aktualisiert (shell_command, input_boolean)
- [ ] Dashboard wurde importiert oder manuell erstellt
- [ ] Automationen sind eingerichtet (3x täglich)
- [ ] Home Assistant App auf iPhone installiert
- [ ] Benachrichtigungen sind aktiviert
- [ ] Test: Scraper manuell ausführen und Benachrichtigung testen
- [ ] HA Token in `.env` speichern (nicht in git!)

---

## 🎓 Nächste Schritte

1. **Feintuning Dashboard**: Weitere Cards und Statistiken hinzufügen
2. **Alert System**: Benachrichtigungen für bestimmte Gemeinden
3. **Historische Daten**: Grafiken über Zeit
4. **Mobile App**: iOS Shortcuts für schnellere Interaktion
5. **Externe URL**: Remote Access mit Nabucco/Reverse Proxy

---

## 📞 Support & Hilfe

- **HA Community**: https://community.home-assistant.io/
- **HA Docs**: https://www.home-assistant.io/docs/
- **Mein GitHub**: Job-Bot Repository Issues
- **Forum**: reddit.com/r/homeassistant

Viel Erfolg! 🚀
