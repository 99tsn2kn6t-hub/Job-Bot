# 🚀 Home Assistant Integration - Schnellstart (5 Minuten)

## ✅ Was du vorher gemacht hast:

- [x] Job-Bot Repository erstellt
- [x] GitHub Secrets konfiguriert
- [x] Gmail Passwort generiert
- [x] Home Assistant läuft auf 192.168.178.201:8123
- [x] iPhone App installiert

---

## 🎯 Jetzt: Home Assistant Token erstellen

### Schritt 1️⃣: Home Assistant öffnen

1. Browser: `http://192.168.178.201:8123`
2. Mit deinem Benutzer anmelden

### Schritt 2️⃣: Long-Lived Access Token erstellen

```
Oben rechts → Dein Profil Symbol → Einstellungen
                ↓
Scroll down → "Long-Lived Access Tokens"
                ↓
Klick "Create token"
                ↓
Name: "Job-Bot"
                ↓
"Create"
                ↓
⚠️ TOKEN KOPIEREN (siehst du nur einmal!)
```

**Dein Token sieht so aus:**
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiI3NmVkMjk1YTRhNDI0MGU2YTM0MDVlN2Y5NGQ1MGJmNSIsImlhdCI6MTc5NTkwNTI4NiwiZXhwIjoyMTExMjY1Mjg2fQ.aBesVyvx7GbRtKJ5wmIBmrLw7yPLUX3bdg9UUSqzLp0
```

---

## 🔧 Schritt 3️⃣: Job-Bot Repository aktualisieren

### In GitHub:

1. **Job-Bot Repository öffnen**
2. **Settings → Secrets and variables → Actions**
3. **Neue Secrets hinzufügen:**

| Secret Name | Wert |
|---|---|
| `HA_URL` | `http://192.168.178.201:8123` |
| `HA_TOKEN` | *Dein Token von oben* |

---

## 📋 Schritt 4️⃣: Dateien zu Job-Bot hinzufügen

Kopiere diese Dateien in dein Repository:

```
Job-Bot/
├── ha_integration.py          ← Neue Datei
├── job_bot_master.py          ← Neue Datei
├── config.json                ← Aktualisiert
├── job_scraper.py             ← Existierend (anpassen)
├── docs/
│   ├── HA_INTEGRATION.md      ← Vollständiges Setup
│   └── home_assistant_dashboard.yaml
└── README.md
```

---

## ⚙️ Schritt 5️⃣: config.json aktualisieren

Öffne `config.json` und passe an:

```json
{
  "homeassistant": {
    "enabled": true,
    "url": "http://192.168.178.201:8123",
    "token": "{{ HA_TOKEN }}",  // Oder direkt dein Token
    "notify_service": "notify.mobile_app_iphone"
  },
  "email": {
    "enabled": true,
    "provider": "gmail",
    "sender_email": "deine-email@gmail.com",
    "app_password": "xxxx xxxx xxxx xxxx",
    "recipients": ["deine-email@example.com"]
  }
}
```

---

## 🤖 Schritt 6️⃣: Teste die Verbindung

```bash
# In GitHub Actions oder lokal:
python3 ha_integration.py
```

**Erfolg sieht so aus:**
```
✅ Verbunden mit Home Assistant: Home
✅ Entity erstellt/updated: sensor.jobbot_active_jobs
✅ Event gesendet: jobbot_jobs_updated
```

---

## 📱 Schritt 7️⃣: Home Assistant App auf iPhone

1. **App öffnen**
2. **+ Symbol** (oben rechts)
3. **URL eingeben:** `http://192.168.178.201:8123`
4. **Benutzer & Passwort**
5. **Erlaube Benachrichtigungen** ✅

---

## 🎨 Schritt 8️⃣: Dashboard einrichten

**Option A: Automatisch (einfach)**
- Datei: `home_assistant_dashboard.yaml`
- In HA: Dashboard → Optionen → Importieren
- Fertig! ✅

**Option B: Manuell (5 Min)**
- Dashboard → Erstellen
- Cards hinzufügen (siehe `HA_INTEGRATION.md`)

---

## 🔔 Schritt 9️⃣: Benachrichtigungen testen

**In Home Assistant:**

```
Settings → Developer Tools → Services

Service: notify.mobile_app_iphone
Data:
{
  "title": "🤖 Job-Bot Test",
  "message": "Wenn du das siehst, funktioniert alles!"
}
```

**Resultat:** Benachrichtigung auf deinem iPhone! 📲

---

## 🔄 Schritt 🔟: Automation einrichten

**In Home Assistant:**

1. **Automations → Erstellen**
2. **Name:** `🤖 Job-Bot - Tägliche Prüfung`
3. **Trigger:**
   - Zeit: `08:00` (Morgens)
   - Zeit: `14:00` (Mittags)
   - Zeit: `20:00` (Abends)
4. **Action:**
   - Service: `shell_command.jobbot_run_scraper`

**Oder direkt YAML kopieren** (siehe `HA_INTEGRATION.md`)

---

## ✨ Ergebnis nach 10 Schritten:

| Feature | Status |
|---------|--------|
| Home Assistant Dashboard | ✅ Fertig |
| Job-Statistiken live | ✅ Fertig |
| iPhone Benachrichtigungen | ✅ Fertig |
| Tägliche Prüfung 3x | ✅ Fertig |
| Email-Versand | ✅ Fertig |
| Alte Jobs aufrufen | ✅ Via GitHub Pages/JSON |

---

## 🐛 Probleme?

### "Verbindung zu HA fehlgeschlagen"

```bash
# Teste URL:
curl http://192.168.178.201:8123/api/config

# Prüfe Token:
# - Zu kurz? Neu erstellen!
# - IP korrekt? Ping testen!
# - Firewall? Port 8123 offen?
```

### "iPhone Benachrichtigungen funktionieren nicht"

1. HA App ist offen gewesen? (einmal)
2. Benachrichtigungen in iOS erlaubt?
3. App im Vordergrund oder Hintergrund?

---

## 🎓 Nächste Schritte

1. **Job-Scraper integrieren**
   - In `job_scraper.py` hinzufügen:
   ```python
   from ha_integration import HomeAssistantIntegration
   ha = HomeAssistantIntegration(url, token)
   ha.publish_jobs_to_ha(jobs)
   ```

2. **GitHub Pages Dashboard**
   - Zeige alle archivischen Jobs
   - Suchfunktion hinzufügen
   - Filter nach Gemeinde

3. **Erweiterte HA Features**
   - Gauge Cards für Statistiken
   - Conditional Cards für Benachrichtigungen
   - History Charts über Zeit

---

## 📞 Hilfe & Support

- **Vollständiges Setup:** `docs/HA_INTEGRATION.md`
- **Troubleshooting:** `docs/HA_INTEGRATION.md` → Troubleshooting
- **HA Community:** https://community.home-assistant.io/
- **Dein GitHub:** Erstelle ein Issue

---

**Du schaffst das! 🚀**

Bei Fragen: GitHub Issue erstellen oder HA Forum!
