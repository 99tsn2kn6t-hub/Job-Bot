# 🤖 Job Bot - Rems-Murr Kreis

Automatischer Bot, der täglich nach neuen Stellenangeboten in Städten und Kommunen des Rems-Murr Kreises sucht.

## 🎯 Features

- ✅ **Täglich automatisch** neue Jobs scrapen
- 📧 **Gmail-Benachrichtigungen** für neue Stellenangebote
- 🏠 **Home Assistant Integration** für Smart-Home Benachrichtigungen
- 📊 **HTML-Archiv** aller gefundenen Jobs (GitHub Pages)
- 💾 **Job-Tracking** - sieht automatisch, welche Jobs bereits bekannt sind
- 🔄 **Rückblick auf alte Jobs** möglich

## 🏘️ Überwachte Kommunen

1. Waiblingen
2. Korb
3. Fellbach
4. Remseck am Neckar
5. Weinstadt
6. Schorndorf
7. Welzheim
8. Winnenden
9. Backnang

## 📋 Setup

### Schritt 1: GitHub Repository erstellen

1. Erstelle ein neues privates Repository: `Job-Bot`
2. Klone es lokal oder lade die Files über GitHub Web-UI hoch

### Schritt 2: Gmail App-Passwort generieren

1. Google Account: https://myaccount.google.com/security
2. 2-Faktor-Authentifizierung aktivieren
3. App-Passwörter generieren → Google Mail
4. 16-stelliges Passwort kopieren (Leerzeichen entfernen)

### Schritt 3: Home Assistant Token

```bash
# In Home Assistant:
# Einstellungen → Developer Tools → Token erstellen
# Oder: Profil → Token generieren
```

### Schritt 4: GitHub Secrets eintragen

**Repository Settings → Secrets and variables → Actions → New repository secret**

Folgende Secrets anlegen:

| Secret | Wert | Beispiel |
|--------|------|---------|
| `GMAIL_USER` | Deine Gmail-Adresse | `dein-email@gmail.com` |
| `GMAIL_APP_PASSWORD` | App-Passwort (ohne Leerzeichen) | `xxxxxxxxxxxxxxxxx` |
| `GMAIL_RECIPIENT` | Empfänger-E-Mail | `meine@email.com` |
| `HA_URL` | Home Assistant URL | `http://192.168.178.201:8123` |
| `HA_TOKEN` | Home Assistant Token | `eyJhbGc...` |

### Schritt 5: config.json anpassen (Optional)

Die URLs in `config.json` sind Platzhalter. Du musst die realen URLs deiner Kommunen eintragen:

```json
{
  "communes": [
    {
      "name": "Waiblingen",
      "url": "https://www.waiblingen.de/RICHTIGE-URL-ZUR-STELLENANZEIGE",
      ...
    }
  ]
}
```

**Wie findest du die richtigen URLs?**
1. Öffne die Website der Gemeinde
2. Suche nach "Karriere", "Stellenangebote", "Jobs"
3. Kopiere die URL
4. Starte den Bot (Test) → schau die Fehlermeldungen an → passe die Selektoren an

### Schritt 6: Workflow testen

```bash
# Option 1: Im GitHub UI
# Actions → Daily Job Bot Check → Run workflow

# Option 2: Manuell lokal testen
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 job_scraper.py
```

## 🏠 Home Assistant Integration

Erstelle eine **Automation** in Home Assistant:

```yaml
automation:
  - alias: "Job Bot Benachrichtigung"
    trigger:
      webhook:
        platform: webhook
        webhook_id: job_bot_notification
    action:
      - service: notify.mobile_app_DEIN_DEVICE
        data:
          title: "{{ trigger.json.title }}"
          message: "{{ trigger.json.message }}"
          data:
            tag: "job_bot"
            group: "job_bot"
```

Oder einfacher - nutze die **Custom Integration**:
- [Home Assistant Webhook Documentation](https://www.home-assistant.io/docs/automation/trigger/#webhook-trigger)

## 📧 E-Mail Benachrichtigungen

Die E-Mails werden automatisch mit HTML-Formatierung versendet, inkl.:
- Job-Titel
- Kommune
- Link zur Ausschreibung
- Kurzbeschreibung

## 📊 Jobs archivieren & abrufen

### HTML-Übersicht (GitHub Pages)

Aktiviere GitHub Pages:
1. Repository Settings → Pages
2. Source: `main` Branch / `docs` Folder
3. Deine Seite ist dann unter `https://username.github.io/Job-Bot/` erreichbar

Die `generate_jobs_page.py` erstellt automatisch eine schöne HTML-Seite mit allen Jobs!

### JSON-Datei (job_tracker.json)

Alle Jobs werden in `job_tracker.json` gespeichert - versionskontrolliert im Git.

```json
{
  "jobs": [
    {
      "commune": "Waiblingen",
      "title": "Sachbearbeiter (m/w/d)",
      "url": "https://...",
      "description": "...",
      "hash": "abc123...",
      "discovered_at": "2024-01-15T09:30:00"
    }
  ],
  "last_checked": "2024-01-15T09:30:00"
}
```

## 🛠️ Troubleshooting

### "Jobs werden nicht gefunden"

1. **config.json URLs prüfen** - sind sie korrekt?
2. **CSS-Selektoren anpassen**
   - Öffne die Webseite im Browser
   - Rechtsklick → Inspect → HTML analysieren
   - `.job`, `.vacancy`, `.position` anpassen
3. **User-Agent checken** - manche Sites blocken Bot-User-Agents

### "E-Mails kommen nicht an"

1. App-Passwort korrekt eingegeben?
2. GMAIL_RECIPIENT gleich wie GMAIL_USER? → Mail an andere Adresse ändern
3. Gmail-Account hat 2FA?
4. App-Passwort hatte Leerzeichen?

### "Home Assistant reagiert nicht"

1. URL korrekt? (`http://` nicht `https://`)
2. Token gültig?
3. HA läuft und ist erreichbar?

## 🔧 Workflow testen

Workflow manuell starten:
1. GitHub Repository öffnen
2. Tab "Actions"
3. "Daily Job Bot Check" wählen
4. "Run workflow" klicken
5. Logs anschauen

## 📝 Logs anschauen

Die Logs findest du im GitHub Actions Tab:
- Repository → Actions → Daily Job Bot Check → Letzter Run
- Dort siehst du, welche Jobs gefunden wurden

## 🎓 Anpassungen & Erweiterungen

### Andere E-Mail-Provider

Statt Gmail kannst du auch andere nutzen:
```python
# Outlook
smtp.office365.com:587

# Eigener TrueNAS Mail-Server
your-truenas.local:587
```

### Filter nach Job-Typ

Modifiziere `job_scraper.py` um zu filtern:
```python
if 'IT' in job['title'] or 'Developer' in job['title']:
    # Nur IT-Jobs
```

### Webhook für andere Services

Statt Home Assistant auch Discord, Slack, etc.:
```python
def _send_to_discord(self, jobs):
    # Discord Webhook
    pass
```

## 📄 Lizenz

MIT - Frei verwendbar

## 🤝 Support

Hast du Probleme? 
1. Schau die Logs in GitHub Actions an
2. Prüfe config.json
3. Teste lokal mit `python3 job_scraper.py`

---

**🚀 Viel Erfolg beim Jobsuchen!**
