# 🚀 Setup-Anleitung: Job-Bot in 10 Schritten

## Phase 1: GitHub Setup

### ✅ Schritt 1: Repository erstellen
- [ ] Gehe zu https://github.com/new
- [ ] Name: `Job-Bot`
- [ ] Private (empfohlen)
- [ ] Repository erstellen
- [ ] Repository URL kopieren (z.B. `https://github.com/USERNAME/Job-Bot`)

### ✅ Schritt 2: Files hochladen
Entweder:
- **Option A**: Git clone + Files hinzufügen + Push
  ```bash
  git clone https://github.com/USERNAME/Job-Bot.git
  cd Job-Bot
  # Alle Files einfügen (siehe Template)
  git add .
  git commit -m "Initial commit"
  git push
  ```
- **Option B**: Über GitHub Web-UI - jede Datei einzeln hochladen

### ✅ Schritt 3: GitHub Pages aktivieren
- [ ] Repository öffnen
- [ ] Settings → Pages
- [ ] Source: Main / `docs` Folder
- [ ] Speichern
- [ ] Nach ~1 Minute ist die Seite live unter: `https://USERNAME.github.io/Job-Bot/`

---

## Phase 2: Gmail Setup

### ✅ Schritt 4: Gmail App-Passwort generieren
- [ ] Google Account öffnen: https://myaccount.google.com
- [ ] Linke Seite: "Sicherheit"
- [ ] "2-Faktor-Authentifizierung" aktivieren (falls noch nicht geschehen)
  - SMS oder Authenticator-App wählen
  - Bestätigen
- [ ] Nach aktiviert: "App-Passwörter" (oben rechts)
- [ ] Wenn "App-Passwörter" nicht sichtbar:
  - Prüfe ob 2FA aktiv ist
  - Oder nutze "Weniger sichere Apps": https://myaccount.google.com/lesssecureapps
- [ ] "Google Mail" + "Windows Computer" (oder MacOS)
- [ ] "Passwort generieren" klicken
- [ ] 16-stelliges Passwort kopieren
- [ ] **Wichtig**: Leerzeichen entfernen!
  - Beispiel: `aaaa bbbb cccc dddd` → `aaaabbbbccccdddd`

---

## Phase 3: Home Assistant Setup

### ✅ Schritt 5: Home Assistant Token erstellen
- [ ] Home Assistant öffnen: http://192.168.178.201:8123
- [ ] Oben rechts: Profil-Icon
- [ ] "Create Token" klicken
- [ ] Name: "Job-Bot"
- [ ] Token kopieren (sieht aus wie: `eyJhbGciOiJIUzI1NiIsInR5...`)
- [ ] Token sicher speichern!

---

## Phase 4: GitHub Secrets

### ✅ Schritt 6: Secrets eintragen
- [ ] Repository öffnen
- [ ] Settings → Secrets and variables → Actions
- [ ] "New repository secret" klicken

**Folgende Secrets anlegen:**

1. **GMAIL_USER**
   - Name: `GMAIL_USER`
   - Value: `deine-email@gmail.com`
   - Add secret

2. **GMAIL_APP_PASSWORD**
   - Name: `GMAIL_APP_PASSWORD`
   - Value: `aaaabbbbccccdddd` (ohne Leerzeichen!)
   - Add secret

3. **GMAIL_RECIPIENT**
   - Name: `GMAIL_RECIPIENT`
   - Value: `email-empfaenger@example.com` (kann unterschiedlich sein)
   - Add secret

4. **HA_URL**
   - Name: `HA_URL`
   - Value: `http://192.168.178.201:8123`
   - Add secret

5. **HA_TOKEN**
   - Name: `HA_TOKEN`
   - Value: `eyJhbGciOiJIUzI1NiIsInR5...` (aus Schritt 5)
   - Add secret

---

## Phase 5: Kommunen-URLs anpassen

### ✅ Schritt 7: config.json bearbeiten

Die URLs in `config.json` sind Platzhalter. Du musst sie durch die realen URLs ersetzen.

**Wie findest du die richtigen URLs?**

1. Öffne Google: `Waiblingen Karriere` oder `Waiblingen Stellenangebote`
2. Gehe auf die Website
3. Suche nach "Karriere", "Jobs", "Stellenangebote"
4. Kopiere die URL

**Beispiele (Platzhalter - anpassen!):**
```json
{
  "communes": [
    {
      "name": "Waiblingen",
      "url": "https://www.waiblingen.de/karriere",
      ...
    }
  ]
}
```

**Falls selektoren nicht passen:**
1. Website öffnen
2. Rechtsklick → Inspect
3. HTML analysieren
4. `.job-item` → `.job` oder `.vacancy` anpassen
5. Speichern

---

## Phase 6: Erstes Test-Run

### ✅ Schritt 8: Workflow manuell starten
- [ ] Repository öffnen
- [ ] Tab "Actions"
- [ ] "Daily Job Bot Check" links wählen
- [ ] "Run workflow" Button klicken
- [ ] "Run workflow" bestätigen
- [ ] Job sollte sofort starten

**Was dann passiert:**
- Workflow lädt Dependencies
- Scrapeut alle konfigurierten Websites
- Versendet E-Mails (falls neue Jobs)
- Generiert HTML-Archiv
- Committed Änderungen

**Logs anschauen:**
- Im Workflow-Run auf "check-jobs" klicken
- Alle Steps sehen
- Fehler debuggen

---

## Phase 7: Home Assistant Automation

### ✅ Schritt 9: Automation erstellen
- [ ] Home Assistant öffnen: http://192.168.178.201:8123
- [ ] "Einstellungen" → "Automatisierungen & Szenen"
- [ ] "Neue Automatisierung erstellen"
- [ ] "Mit leerer Automatisierung beginnen"
- [ ] Name: `Job Bot Benachrichtigung`

**Trigger:**
- Trigger-Typ: "Webhook"
- Webhook-ID: `job_bot_notification`

**Action:**
- Service: `persistent_notification.create`
- Title: `{{ trigger.json.title }}`
- Message: `{{ trigger.json.message }}`

- [ ] Speichern

---

## Phase 8: Automated Schedule

### ✅ Schritt 10: Automatische tägliche Ausführung
Der Workflow läuft bereits automatisch täglich um **09:00 Uhr** (UTC).

Wenn du die Zeit ändern möchtest:
- [ ] `.github/workflows/daily-job-check.yml` öffnen
- [ ] Zeile ca. 10: `cron: '0 9 * * *'` anpassen
  - Format: `'MM HH * * *'`
  - Beispiele:
    - `'0 8 * * *'` = 08:00 Uhr
    - `'0 10 * * *'` = 10:00 Uhr
    - `'0 9 * * 1-5'` = Werktags 09:00 Uhr
- [ ] Speichern & commit

---

## 🎉 Fertig!

Jetzt sollte der Bot:
- ✅ Täglich automatisch scrapen
- ✅ E-Mails versenden
- ✅ Home Assistant benachrichtigen
- ✅ HTML-Archiv auf GitHub Pages aktualisieren
- ✅ job_tracker.json updaten

---

## 🧪 Troubleshooting

### "Workflow schlägt fehl"
1. GitHub Actions Log anschauen
2. Fehler lesen
3. Häufige Fehler:
   - `SSH key not found` → Token falsch
   - `Connection refused` → HA nicht erreichbar oder URL falsch
   - `Authentication failed` → Gmail-Passwort falsch

### "E-Mails kommen nicht an"
1. Gmail-Passwort nochmal ohne Leerzeichen kopieren
2. GMAIL_RECIPIENT korrekt?
3. GMAIL_USER ist der Absender, GMAIL_RECIPIENT der Empfänger
4. Spam-Ordner prüfen

### "Home Assistant reagiert nicht"
1. Home Assistant läuft?
2. URL erreichbar? (`http://192.168.178.201:8123` im Browser öffnen)
3. Token gültig? (nicht abgelaufen, nicht gelöscht)
4. Firewall Block?

### "Keine Jobs gefunden"
1. Logs lesen - welche Fehler?
2. Website-URLs in config.json korrekt?
3. CSS-Selektoren passen nicht → Website inspizieren
4. Website hat sich geändert → Selektoren updaten

---

## 📚 Weitere Ressourcen

- [GitHub Actions Doku](https://docs.github.com/en/actions)
- [Home Assistant Webhook](https://www.home-assistant.io/docs/automation/trigger/#webhook-trigger)
- [Gmail App-Passwörter](https://support.google.com/accounts/answer/185833)
- [Beautiful Soup Doku](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)

---

**Du brauchst Hilfe? Schau die GitHub Actions Logs an! 🚀**
