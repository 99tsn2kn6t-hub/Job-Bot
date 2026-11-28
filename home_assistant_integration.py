"""
Home Assistant Integration für Job-Bot
Webhook + Automation Template
"""

# YAML für Home Assistant configuration.yaml oder automations.yaml

HA_AUTOMATION_YAML = """
# Automatisch neue Jobs melden
automation:
  - id: 'job_bot_notification'
    alias: 'Job Bot - Neue Stellenangebote'
    trigger:
      - platform: webhook
        webhook_id: job_bot_notification
    action:
      - service: persistent_notification.create
        data:
          title: "{{ trigger.json.title }}"
          message: |
            {{ trigger.json.message }}
            
            {% for job in trigger.json.data.jobs %}
            - **{{ job.title }}** ({{ job.commune }})
              [Zur Ausschreibung]({{ job.url }})
            {% endfor %}
          notification_id: "job_bot_{{ now().timestamp() | int }}"

  # Optional: Mobile App Benachrichtigung
  - id: 'job_bot_mobile'
    alias: 'Job Bot - Mobile Notification'
    trigger:
      - platform: webhook
        webhook_id: job_bot_notification
    action:
      - service: notify.mobile_app_ERSETZE_MIT_DEVICE_NAME
        data:
          title: "{{ trigger.json.title }}"
          message: "{{ trigger.json.message }}"
          data:
            tag: "job_bot"
            group: "job_bot"
            color: "5667eea"
            ttl: 0

  # Optional: TTS Ansage (wenn gewünscht)
  - id: 'job_bot_tts'
    alias: 'Job Bot - Sprachausgabe'
    trigger:
      - platform: webhook
        webhook_id: job_bot_notification
    action:
      - service: tts.google_translate_say
        data:
          entity_id: media_player.wohnzimmer  # Ersetzen!
          message: "Neue Stellenangebote im Rems-Murr Kreis gefunden!"
"""

# Webhook URL für GitHub Actions:
# http://192.168.178.201:8123/api/webhook/job_bot_notification

# Script zum Webhook-ID generieren:
WEBHOOK_SETUP_SCRIPT = """
#!/bin/bash
# Home Assistant wird die webhook_id automatisch generieren
# wenn die erste Automation getriggert wird

# Oder manuell in Home Assistant UI:
# 1. Einstellungen → Automatisierungen & Szenen
# 2. Neue Automation → Webhook-Trigger
# 3. webhook_id wird automatisch generiert
"""

HA_CUSTOM_INTEGRATION_TEMPLATE = """
# Optional: Benutzerdefinierte Integration (erweitert)

# In /config/custom_components/job_bot/manifest.json:
{
  "domain": "job_bot",
  "name": "Job Bot",
  "codeowners": ["@username"],
  "config_flow": true,
  "documentation": "https://github.com/username/Job-Bot",
  "requirements": [],
  "version": "1.0.0"
}

# Notifications im Service:
service: job_bot.notify_new_jobs
data:
  title: "New Jobs Found"
  jobs:
    - title: "Sachbearbeiter"
      commune: "Waiblingen"
      url: "https://..."
"""

print(__doc__)
print(HA_AUTOMATION_YAML)
print(WEBHOOK_SETUP_SCRIPT)
print(HA_CUSTOM_INTEGRATION_TEMPLATE)
