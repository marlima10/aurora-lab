import datetime as dt
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import wrapped
from personal_api import PersonalAPIError


def activity(day, identity, sport='running', **fields):
    return {'startTimeLocal': day + 'T23:00:00', 'activityId': identity,
            'activityName': 'PRIVATE', 'description': 'PRIVATE', 'startLatitude': 42,
            'activityType': {'typeKey': sport}, **fields}


class WrappedTests(unittest.TestCase):
    def test_aggregates_motion_local_dates_and_excludes_raw_data(self):
        first, last = dt.date(2026, 1, 1), dt.date(2026, 2, 1)
        battery = {'date': '2026-01-02', 'bodyBatteryValuesArray': [[18, 56], [30, 80]],
                   'bodyBatteryValueDescriptorDTOList': [
                       {'bodyBatteryValueDescriptorKey': 'bodyBatteryLevel', 'bodyBatteryValueDescriptorIndex': 1}]}

        class Client:
            def activities(self, offset, size, start, end):
                if start == '2025-01-01':
                    return [activity('2025-12-31', 4)]
                return [activity('2026-01-01', 1, movingDuration=3660, duration=9999),
                        activity('2026-01-02', 2, 'virtual_ride', distance=12000),
                        activity('2026-02-01', 3, 'cycling', movingDuration=3660)]

            def sleep_summaries(self, start, end):
                return [{'calendarDate': '2026-01-01', 'sleepTimeSeconds': None}]

            def body_battery_reports(self, start, end):
                return [battery]

        result = wrapped.render([wrapped.collect(Client(), first, last)], first, last)
        self.assertEqual(result['activity_count'], 3)
        self.assertEqual(result['missing_moving_count'], 1)
        self.assertEqual(result['moving_seconds'], 7320)
        self.assertEqual(result['moving_label'], '2 h 02 min')
        self.assertEqual(result['strongest_month'], '2026-01')
        self.assertEqual(result['longest_streak_days'], 3)
        self.assertEqual(result['longest']['date'], '2026-01-01')
        self.assertEqual(result['sports'], [{'sport': 'pedal', 'kilometers': 12.0}])
        self.assertEqual(result['sleep'], {'status': 'unavailable', 'message': 'Dados indisponíveis'})
        self.assertEqual(result['body_battery']['average'], 80)
        self.assertNotIn('PRIVATE', json.dumps(result))
        self.assertNotIn('23:00', json.dumps(result))

    def test_health_windows_are_bounded_and_missing_is_not_zero(self):
        windows = []

        def query(start, end):
            windows.append((start, end))
            return []

        outcome = wrapped.daily(query, dt.date(2026, 1, 1), dt.date(2026, 3, 2), 'calendarDate',
                                lambda row: row['sleepTimeSeconds'])
        self.assertEqual(windows, [('2026-01-01', '2026-01-31'), ('2026-02-01', '2026-03-02')])
        self.assertEqual(outcome['count'], 0)

    def test_incomplete_activity_data_is_not_reported_as_complete(self):
        class Limited:
            def activities(self, offset, size, start, end):
                if offset:
                    raise PersonalAPIError('synthetic-secret', http_status=429)
                return [activity('2026-01-03', item, movingDuration=600) for item in range(25)]

        first, last = dt.date(2026, 1, 1), dt.date(2026, 1, 31)
        result = wrapped.render([wrapped.collect(Limited(), first, last)], first, last)
        self.assertNotIn('activity_count', result)
        self.assertEqual(result['unavailable']['activities'], 'limite_da_api')
        self.assertNotIn('synthetic-secret', json.dumps(result))

    def test_cache_writes_aggregates_without_activities_or_health_samples(self):
        service = wrapped.Wrapped()
        self.addCleanup(service.worker.shutdown)
        class Client:
            def activities(self, offset, size, start, last):
                return [activity('2026-01-02', 123456, movingDuration=600)]

            def sleep_summaries(self, start, end):
                return [{'calendarDate': '2026-01-02', 'sleepTimeSeconds': None,
                         'sleepStartTimestampLocal': 'PRIVATE'}]

            def body_battery_reports(self, start, end):
                return []

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            key = root / 'personal-api.json'
            key.write_text('{"api_key":"KEY-PRIVATE"}')
            target = root / 'insights/2026.json'
            first, last = dt.date(2026, 1, 1), dt.date(2026, 1, 31)
            marker = [key.stat().st_mtime_ns, last.isoformat()]
            with patch.object(wrapped, 'PersonalAPI', return_value=Client()):
                service.refresh(key, marker, target, first, last)
                result = service.cached(root, first, last)
            text = target.read_text()
            self.assertNotIn('PRIVATE', text)
            self.assertNotIn('123456', text)
            self.assertNotIn('sleepTimeSeconds', text)
            self.assertEqual(result['activities']['count'], 1)
            self.assertEqual(result['sleep']['count'], 0)

    def test_cache_is_profile_scoped_and_family_opt_out_is_live(self):
        service = wrapped.Wrapped()
        self.addCleanup(service.worker.shutdown)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            identities = ('person-a', 'person-b')
            profiles = []
            for uid in identities:
                profile = root / hashlib.sha256(uid.encode()).hexdigest()
                profile.mkdir()
                (profile / 'personal-api.json').write_text('fixture')
                profiles.append(profile)
            today = dt.datetime.now(wrapped.TIMEZONE).date()
            year = today.year
            first = dt.date(year, 1, 1)

            def profile_report(profile, start, end):
                self.assertEqual((start, end), (first, today))
                count = 1 if profile == profiles[0] else 2
                missing = {'count': 0, 'sum': 0, 'error': None}
                return {'activities': {'error': None, 'count': count, 'seconds': 0, 'missing_moving': count,
                        'days': [first.isoformat()], 'months': {}, 'meters': {}, 'longest': None},
                        'sleep': missing, 'body_battery': missing}

            with patch.object(service, 'cached', side_effect=profile_report):
                self.assertEqual(service.report(root, identities[0], identities, year)[1]['activity_count'], 1)
                self.assertEqual(service.report(root, identities[1], identities, year)[1]['activity_count'], 2)
                result = service.report(root, None, identities, year)[1]
                self.assertEqual(result['activity_count'], 3)
                self.assertEqual(result['contributors'], 2)
                self.assertNotIn('person-', json.dumps(result))
                self.assertNotIn('weight', result)
                (profiles[0] / 'insights-family-opt-out').touch()
                self.assertEqual(service.report(root, None, identities, year)[1]['status'], 'unavailable')
                self.assertEqual(service.report(root, identities[0], identities, year)[1]['activity_count'], 1)
