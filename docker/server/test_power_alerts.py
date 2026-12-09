import tempfile
import unittest
from pathlib import Path

from alerts import AlertStore, NtfyDelivery


class PowerAlertsTest(unittest.TestCase):
    def test_reports_power_loss_low_battery_and_recovery(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            store = AlertStore(root / 'alerts.json')
            messages = []
            delivery = NtfyDelivery(root / 'ntfy.json', messages.append)

            def sample(now, battery):
                view = store.update({'battery': battery}, {}, now)
                delivery.update(view['active'], store.pending, now)

            discharged = {'present': True, 'ac_online': False, 'percent': 15}
            sample(100, discharged)
            self.assertEqual(messages, [])
            sample(131, discharged)
            self.assertIn('Aurora Server está funcionando na bateria.', messages)
            self.assertIn('Bateria do Aurora Server em 15%.', messages)
            sample(140, None)
            self.assertEqual(len(messages), 2)
            sample(160, {'present': True, 'ac_online': True, 'percent': 15})
            self.assertIn('Energia restabelecida no Aurora Server.', messages)
            sample(170, {'present': True, 'ac_online': True, 'percent': 16})
            self.assertEqual(len(messages), 4)
