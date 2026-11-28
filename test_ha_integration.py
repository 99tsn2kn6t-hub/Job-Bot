#!/usr/bin/env python3
"""
Job-Bot Home Assistant Integration - Test Script
Validiert dass alles richtig konfiguriert ist
"""

import os
import sys
import json
import requests
from pathlib import Path
from datetime import datetime


class HAIntegrationTester:
    """Teste Home Assistant Integration"""
    
    def __init__(self):
        self.results = []
        self.config = self._load_config()
        self.ha_url = os.getenv('HA_URL', self.config.get('homeassistant', {}).get('url'))
        self.ha_token = os.getenv('HA_TOKEN', self.config.get('homeassistant', {}).get('token'))
        
    def _load_config(self) -> dict:
        """Lade config.json"""
        try:
            with open('config.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self._log_error(f'Config nicht gefunden: {e}')
            return {}
    
    def _log_success(self, msg: str):
        """Log Erfolg"""
        self.results.append(('✅', msg))
        print(f'✅ {msg}')
    
    def _log_warning(self, msg: str):
        """Log Warnung"""
        self.results.append(('⚠️', msg))
        print(f'⚠️ {msg}')
    
    def _log_error(self, msg: str):
        """Log Fehler"""
        self.results.append(('❌', msg))
        print(f'❌ {msg}')
    
    def _log_info(self, msg: str):
        """Log Info"""
        self.results.append(('ℹ️', msg))
        print(f'ℹ️ {msg}')
    
    def test_config_file(self) -> bool:
        """Teste config.json"""
        print('\n' + '='*60)
        print('1️⃣  Teste Konfigurationsdatei')
        print('='*60)
        
        config_exists = Path('config.json').exists()
        if config_exists:
            self._log_success('config.json existiert')
        else:
            self._log_error('config.json nicht gefunden')
            return False
        
        # Prüfe benötigte Felder
        required_fields = ['homeassistant', 'email', 'communes']
        for field in required_fields:
            if field in self.config:
                self._log_success(f'config.json hat "{field}"')
            else:
                self._log_warning(f'config.json vermisst "{field}"')
        
        return True
    
    def test_ha_config(self) -> bool:
        """Teste Home Assistant Konfiguration"""
        print('\n' + '='*60)
        print('2️⃣  Teste Home Assistant Konfiguration')
        print('='*60)
        
        ha_config = self.config.get('homeassistant', {})
        
        if not ha_config.get('enabled'):
            self._log_warning('Home Assistant ist deaktiviert')
            return False
        
        self._log_success('Home Assistant ist aktiviert')
        
        # Prüfe URL
        if self.ha_url:
            self._log_success(f'HA_URL: {self.ha_url}')
        else:
            self._log_error('HA_URL nicht konfiguriert')
            return False
        
        # Prüfe Token
        if self.ha_token:
            token_preview = self.ha_token[:20] + '...' + self.ha_token[-20:]
            self._log_success(f'HA_TOKEN vorhanden: {token_preview}')
        else:
            self._log_error('HA_TOKEN nicht konfiguriert')
            return False
        
        return True
    
    def test_ha_connection(self) -> bool:
        """Teste Verbindung zu Home Assistant"""
        print('\n' + '='*60)
        print('3️⃣  Teste Verbindung zu Home Assistant')
        print('='*60)
        
        try:
            headers = {
                'Authorization': f'Bearer {self.ha_token}',
                'Content-Type': 'application/json'
            }
            
            # Test 1: Config API
            response = requests.get(
                f'{self.ha_url}/api/config',
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                config = response.json()
                location = config.get('location_name', 'Unknown')
                self._log_success(f'✅ Verbunden mit Home Assistant: {location}')
                return True
            else:
                self._log_error(f'HA antwortet mit {response.status_code}')
                if response.status_code == 401:
                    self._log_error('Token ist ungültig oder abgelaufen!')
                return False
                
        except requests.exceptions.ConnectionError:
            self._log_error(f'Kann nicht zu {self.ha_url} verbinden')
            self._log_info('Prüfe: Ist Home Assistant erreichbar? Firewall?')
            return False
        except Exception as e:
            self._log_error(f'Verbindungsfehler: {e}')
            return False
    
    def test_ha_services(self) -> bool:
        """Teste Home Assistant Services"""
        print('\n' + '='*60)
        print('4️⃣  Teste Home Assistant Services')
        print('='*60)
        
        try:
            headers = {
                'Authorization': f'Bearer {self.ha_token}',
                'Content-Type': 'application/json'
            }
            
            # Prüfe notify service
            response = requests.get(
                f'{self.ha_url}/api/services',
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                services = response.json()
                
                # Suche notify service
                notify_available = any(
                    s.get('domain') == 'notify' for s in services
                )
                
                if notify_available:
                    self._log_success('notify Service verfügbar')
                else:
                    self._log_warning('notify Service nicht gefunden')
                
                self._log_success(f'✅ Insgesamt {len(services)} Services verfügbar')
                return True
            else:
                self._log_error(f'Services API antwortet mit {response.status_code}')
                return False
                
        except Exception as e:
            self._log_error(f'Fehler beim Prüfen von Services: {e}')
            return False
    
    def test_state_entity(self) -> bool:
        """Teste State Entity Erstellung"""
        print('\n' + '='*60)
        print('5️⃣  Teste State Entity Erstellung')
        print('='*60)
        
        try:
            headers = {
                'Authorization': f'Bearer {self.ha_token}',
                'Content-Type': 'application/json'
            }
            
            # Erstelle Test Entity
            test_entity_id = 'sensor.jobbot_test'
            test_payload = {
                'state': '5',
                'attributes': {
                    'friendly_name': 'Job-Bot Test',
                    'unit_of_measurement': 'Jobs',
                    'icon': 'mdi:briefcase'
                }
            }
            
            response = requests.post(
                f'{self.ha_url}/api/states/{test_entity_id}',
                json=test_payload,
                headers=headers,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                self._log_success(f'✅ Test Entity erstellt: {test_entity_id}')
                return True
            else:
                self._log_error(f'Entity-Erstellung fehlgeschlagen: {response.status_code}')
                return False
                
        except Exception as e:
            self._log_error(f'Fehler beim Entity-Test: {e}')
            return False
    
    def test_event(self) -> bool:
        """Teste Event Funktion"""
        print('\n' + '='*60)
        print('6️⃣  Teste Event Funktion')
        print('='*60)
        
        try:
            headers = {
                'Authorization': f'Bearer {self.ha_token}',
                'Content-Type': 'application/json'
            }
            
            # Sende Test Event
            test_event = {
                'test': True,
                'timestamp': datetime.now().isoformat()
            }
            
            response = requests.post(
                f'{self.ha_url}/api/events/jobbot_test',
                json=test_event,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 201:
                self._log_success('✅ Test Event gesendet: jobbot_test')
                return True
            else:
                self._log_error(f'Event-Versand fehlgeschlagen: {response.status_code}')
                return False
                
        except Exception as e:
            self._log_error(f'Fehler beim Event-Test: {e}')
            return False
    
    def test_email_config(self) -> bool:
        """Teste Email Konfiguration"""
        print('\n' + '='*60)
        print('7️⃣  Teste Email Konfiguration')
        print('='*60)
        
        email_config = self.config.get('email', {})
        
        if not email_config.get('enabled'):
            self._log_warning('Email ist deaktiviert')
            return True
        
        # Prüfe Provider
        provider = email_config.get('provider')
        if provider:
            self._log_success(f'Email Provider: {provider}')
        else:
            self._log_error('Email Provider nicht konfiguriert')
            return False
        
        # Prüfe Sender
        sender = email_config.get('sender_email')
        if sender:
            self._log_success(f'Sender E-Mail: {sender}')
        else:
            self._log_error('Sender E-Mail nicht konfiguriert')
            return False
        
        # Prüfe App Password
        app_password = email_config.get('app_password')
        if app_password:
            pwd_preview = app_password[:4] + '*' * (len(app_password) - 8) + app_password[-4:]
            self._log_success(f'App Password vorhanden: {pwd_preview}')
        else:
            self._log_error('Gmail App Password nicht konfiguriert')
            return False
        
        return True
    
    def test_communes_config(self) -> bool:
        """Teste Gemeinden Konfiguration"""
        print('\n' + '='*60)
        print('8️⃣  Teste Gemeinden Konfiguration')
        print('='*60)
        
        communes = self.config.get('communes', {})
        
        if not communes:
            self._log_error('Keine Gemeinden konfiguriert')
            return False
        
        self._log_success(f'{len(communes)} Gemeinden konfiguriert')
        
        required_fields = ['name', 'url', 'selectors']
        for commune_id, commune_config in communes.items():
            if commune_config.get('enabled'):
                for field in required_fields:
                    if field in commune_config:
                        self._log_success(f'  {commune_config["name"]}: {field} ✓')
                    else:
                        self._log_warning(f'  {commune_config["name"]}: {field} fehlt')
        
        return True
    
    def test_integration_script(self) -> bool:
        """Teste Integration Script"""
        print('\n' + '='*60)
        print('9️⃣  Teste Integration Script')
        print('='*60)
        
        required_files = [
            'ha_integration.py',
            'job_bot_master.py'
        ]
        
        for filename in required_files:
            if Path(filename).exists():
                self._log_success(f'{filename} existiert')
            else:
                self._log_error(f'{filename} nicht gefunden')
                return False
        
        return True
    
    def print_summary(self):
        """Drucke Zusammenfassung"""
        print('\n' + '='*60)
        print('📊 Test Zusammenfassung')
        print('='*60)
        
        passed = sum(1 for status, _ in self.results if status == '✅')
        failed = sum(1 for status, _ in self.results if status == '❌')
        warnings = sum(1 for status, _ in self.results if status == '⚠️')
        
        print(f'\n✅ Bestanden: {passed}')
        print(f'⚠️  Warnungen: {warnings}')
        print(f'❌ Fehler: {failed}')
        
        if failed == 0 and warnings <= 1:
            print('\n🎉 Alles sieht gut aus!')
            print('Du kannst Job-Bot jetzt mit Home Assistant nutzen!')
        else:
            print('\n⚠️  Bitte überprüfe die Fehler oben!')
        
        print('='*60 + '\n')
    
    def run_all_tests(self) -> bool:
        """Führe alle Tests durch"""
        print('\n' + '█'*60)
        print('🤖 Job-Bot Home Assistant Integration Tester')
        print('█'*60)
        
        tests = [
            self.test_config_file,
            self.test_ha_config,
            self.test_ha_connection,
            self.test_ha_services,
            self.test_state_entity,
            self.test_event,
            self.test_email_config,
            self.test_communes_config,
            self.test_integration_script
        ]
        
        for test in tests:
            try:
                test()
            except Exception as e:
                self._log_error(f'Test fehlgeschlagen: {e}')
        
        self.print_summary()
        
        # Rückgabewert
        failed = sum(1 for status, _ in self.results if status == '❌')
        return failed == 0


def main():
    """Hauptfunktion"""
    tester = HAIntegrationTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
