#!/usr/bin/env python3
"""
Home Assistant Integration für Job-Bot
Sendet Job-Updates als HA Events und erstellt automatische Benachrichtigungen
"""

import requests
import json
import os
from datetime import datetime

class HomeAssistantIntegration:
    def __init__(self, url: str, token: str):
        """Initialisiere Home Assistant Verbindung"""
        self.url = url.rstrip('/')
        self.token = token
        self.headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        self.api_url = f'{self.url}/api'

    def send_event(self, event_type: str, data: dict) -> bool:
        """Sende ein Event an Home Assistant"""
        try:
            url = f'{self.api_url}/events/{event_type}'
            response = requests.post(url, json=data, headers=self.headers, timeout=10)
            
            if response.status_code == 201:
                print(f'✅ Event gesendet: {event_type}')
                return True
            else:
                print(f'❌ Event-Fehler: {response.status_code} - {response.text}')
                return False
        except Exception as e:
            print(f'❌ Home Assistant Verbindungsfehler: {e}')
            return False

    def notify(self, title: str, message: str, data: dict = None) -> bool:
        """Sende eine Benachrichtigung an Home Assistant"""
        try:
            payload = {
                'type': 'call_service',
                'domain': 'notify',
                'service': 'notify',
                'service_data': {
                    'title': title,
                    'message': message,
                    'data': data or {}
                }
            }
            
            url = f'{self.api_url}/services/notify/notify'
            response = requests.post(url, json=payload, headers=self.headers, timeout=10)
            
            if response.status_code in [200, 201, 204]:
                print(f'✅ Benachrichtigung gesendet: {title}')
                return True
            else:
                print(f'⚠️ Benachrichtigungsfehler: {response.status_code}')
                return False
        except Exception as e:
            print(f'❌ Benachrichtigungsfehler: {e}')
            return False

    def create_state_entity(self, entity_id: str, state: str, attributes: dict = None) -> bool:
        """Erstelle oder update eine State-Entity in HA"""
        try:
            url = f'{self.api_url}/states/{entity_id}'
            payload = {
                'state': state,
                'attributes': attributes or {}
            }
            
            response = requests.post(url, json=payload, headers=self.headers, timeout=10)
            
            if response.status_code in [200, 201]:
                print(f'✅ Entity erstellt/updated: {entity_id}')
                return True
            else:
                print(f'⚠️ Entity-Fehler: {response.status_code}')
                return False
        except Exception as e:
            print(f'❌ Entity-Fehler: {e}')
            return False

    def publish_jobs_to_ha(self, jobs: list) -> bool:
        """Veröffentliche Jobs an Home Assistant"""
        try:
            if not jobs:
                self.create_state_entity(
                    'sensor.jobbot_active_jobs',
                    '0',
                    {
                        'friendly_name': 'Aktive Job-Angebote',
                        'icon': 'mdi:briefcase',
                        'unit_of_measurement': 'Jobs',
                        'last_update': datetime.now().isoformat()
                    }
                )
                return True

            # Gruppiere Jobs nach Gemeinde
            jobs_by_commune = {}
            for job in jobs:
                commune = job.get('commune', 'Unbekannt')
                if commune not in jobs_by_commune:
                    jobs_by_commune[commune] = []
                jobs_by_commune[commune].append(job)

            # Erstelle für jede Gemeinde eine Entity
            for commune, commune_jobs in jobs_by_commune.items():
                entity_id = f'sensor.jobbot_{commune.lower().replace(" ", "_")}'
                new_jobs_count = sum(1 for j in commune_jobs if j.get('is_new'))
                
                self.create_state_entity(
                    entity_id,
                    str(len(commune_jobs)),
                    {
                        'friendly_name': f'Jobs in {commune}',
                        'icon': 'mdi:briefcase',
                        'unit_of_measurement': 'Jobs',
                        'neue_jobs': new_jobs_count,
                        'jobs': json.dumps(commune_jobs[:5])  # Top 5 Jobs
                    }
                )

            # Erstelle Gesamt-Entity
            new_jobs_total = sum(1 for job in jobs if job.get('is_new'))
            self.create_state_entity(
                'sensor.jobbot_active_jobs',
                str(len(jobs)),
                {
                    'friendly_name': 'Aktive Job-Angebote',
                    'icon': 'mdi:briefcase',
                    'unit_of_measurement': 'Jobs',
                    'neue_jobs': new_jobs_total,
                    'gemeinden': len(jobs_by_commune),
                    'last_update': datetime.now().isoformat()
                }
            )

            # Sende Event
            self.send_event('jobbot_jobs_updated', {
                'total_jobs': len(jobs),
                'new_jobs': new_jobs_total,
                'communes': len(jobs_by_commune),
                'timestamp': datetime.now().isoformat()
            })

            return True

        except Exception as e:
            print(f'❌ Fehler beim Veröffentlichen von Jobs: {e}')
            return False

    def notify_new_jobs(self, new_jobs: list) -> bool:
        """Benachrichtige über neue Jobs"""
        if not new_jobs:
            return True

        try:
            total_new = len(new_jobs)
            
            # Gruppiere nach Gemeinde
            jobs_by_commune = {}
            for job in new_jobs:
                commune = job.get('commune', 'Unbekannt')
                if commune not in jobs_by_commune:
                    jobs_by_commune[commune] = 0
                jobs_by_commune[commune] += 1

            # Erstelle Benachrichtigungstext
            communes_text = '\n'.join([
                f"  • {commune}: {count} neue Job(s)"
                for commune, count in jobs_by_commune.items()
            ])

            message = f"""
🎉 {total_new} neue Stellenangebot(e) gefunden!

{communes_text}

Öffne das Job-Bot Dashboard um Details zu sehen!
"""

            # Sende Benachrichtigung
            self.notify(
                title='🤖 Job-Bot - Neue Jobs!',
                message=message.strip(),
                data={
                    'tag': 'jobbot_new_jobs',
                    'notification_id': f'jobbot_{datetime.now().timestamp()}'
                }
            )

            # Sende Event
            self.send_event('jobbot_new_jobs_found', {
                'count': total_new,
                'communes': list(jobs_by_commune.keys()),
                'timestamp': datetime.now().isoformat()
            })

            return True

        except Exception as e:
            print(f'❌ Fehler beim Senden von Benachrichtigungen: {e}')
            return False

    def test_connection(self) -> bool:
        """Teste die Home Assistant Verbindung"""
        try:
            url = f'{self.api_url}/config'
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                config = response.json()
                print(f'✅ Verbunden mit Home Assistant: {config.get("location_name", "Unknown")}')
                return True
            else:
                print(f'❌ Home Assistant Fehler: {response.status_code}')
                return False
        except Exception as e:
            print(f'❌ Verbindungsfehler: {e}')
            return False


def main():
    """Hauptfunktion für standalone Nutzung"""
    # Lade Konfiguration
    with open('config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)

    ha_url = os.getenv('HA_URL', config.get('homeassistant', {}).get('url'))
    ha_token = os.getenv('HA_TOKEN', config.get('homeassistant', {}).get('token'))

    if not ha_url or not ha_token:
        print('⚠️ Home Assistant Konfiguration nicht gefunden')
        return False

    # Initialisiere Integration
    ha = HomeAssistantIntegration(ha_url, ha_token)

    # Teste Verbindung
    if not ha.test_connection():
        return False

    # Lade Jobs
    try:
        with open('job_tracker.json', 'r', encoding='utf-8') as f:
            tracker = json.load(f)
            jobs = tracker.get('jobs', [])
    except FileNotFoundError:
        jobs = []

    # Veröffentliche Jobs
    ha.publish_jobs_to_ha(jobs)

    # Benachrichtige über neue Jobs
    new_jobs = [j for j in jobs if j.get('is_new')]
    if new_jobs:
        ha.notify_new_jobs(new_jobs)

    return True


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
