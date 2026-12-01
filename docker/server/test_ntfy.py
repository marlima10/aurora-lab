import datetime as dt
from pathlib import Path
import tempfile
import unittest

from alerts import AlertStore, NtfyDelivery


class NtfyTests(unittest.TestCase):
    def setUp(self):
        work = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(work)
        self.portal = AlertStore(self.root / 'portal.json')
        self.messages = []
        self.delivery = NtfyDelivery(self.root / 'delivery.json', self.messages.append)

    def sample(self, now, status, backup=None):
        if backup is None:
            backup = {'status': 'ok', 'time': dt.datetime.fromtimestamp(now, dt.timezone.utc).isoformat()}
        view = self.portal.update(status, backup, now)
        self.delivery.update(view['active'], self.portal.pending, now)

    def test_offline_above_two_minutes_recovery_and_persistent_cooldown(self):
        for now in (0, 30, 119):
            self.sample(now, {'opengym': 'offline'})
        self.assertEqual(self.messages, [])
        self.sample(120, {'opengym': 'offline'})
        self.sample(121, {'opengym': 'online'})
        self.assertEqual(len(self.messages), 2)
        self.assertTrue(self.messages[-1].startswith('Resolvido:'))
        self.delivery = NtfyDelivery(self.root / 'delivery.json', self.messages.append)
        self.sample(122, {'opengym': 'offline'})
        self.sample(242, {'opengym': 'offline'})
        self.assertEqual(len(self.messages), 2)
        self.sample(3720, {'opengym': 'offline'})
        self.assertEqual(len(self.messages), 3)

    def test_disk_warning_is_portal_only_and_critical_disk_notifies_once(self):
        self.sample(0, {'disk': 85})
        self.sample(30, {'disk': 85})
        self.assertEqual(self.messages, [])
        self.sample(35, {'disk': 95})
        self.sample(70, {'disk': 97})
        self.assertEqual(len(self.messages), 1)
        self.assertIn('Disco', self.messages[0])

    def test_failed_and_overdue_backup_each_notify_after_confirmation(self):
        self.sample(0, {}, {'status': 'error'})
        self.sample(30, {}, {'status': 'error'})
        self.sample(60, {})
        self.assertEqual(len(self.messages), 1)
        self.assertIn('falhou', self.messages[0])
        backup = {'status': 'ok', 'time': '1970-01-01T00:00:00+00:00'}
        self.sample(129601, {}, backup)
        self.sample(129631, {}, backup)
        self.assertEqual(len(self.messages), 2)
        self.assertIn('36 horas', self.messages[-1])

    def test_network_failure_retries_without_marking_delivery(self):
        def unavailable(_message):
            raise OSError('synthetic failure')

        self.delivery.sender = unavailable
        self.sample(0, {'disk': 95})
        self.sample(30, {'disk': 95})
        self.delivery.sender = self.messages.append
        self.sample(89, {'disk': 95})
        self.assertEqual(self.messages, [])
        self.sample(90, {'disk': 95})
        self.assertEqual(len(self.messages), 1)
