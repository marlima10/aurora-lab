import copy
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

            def profile_report(profile, start, end, period):
                self.assertEqual(period, 'ano')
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


    def test_current_period_boundaries(self):
        sunday = dt.date(2027, 1, 3)
        monday = dt.date(2027, 1, 4)
        self.assertEqual(wrapped.period_dates('semana', 2026, sunday), (dt.date(2026, 12, 28), sunday))
        self.assertEqual(wrapped.period_dates('semana', 2026, monday), (monday, monday))
        self.assertEqual(wrapped.period_dates('mes', 2026, sunday), (dt.date(2027, 1, 1), sunday))

    def test_short_periods_group_only_in_range_and_skip_single_day_peak(self):
        class Client:
            rows = [activity('2026-11-30', 1, movingDuration=18000),
                    activity('2026-12-01', 2, movingDuration=3600),
                    activity('2026-12-03', 3, movingDuration=1800),
                    activity('2026-12-08', 4, movingDuration=7200)]
            windows = []

            def activities(self, offset, size, start, end):
                return self.rows

            def sleep_summaries(self, start, end):
                self.windows.append((start,end))
                return []

            def body_battery_reports(self, start, end):
                return []

        def report(first, last, period):
            return wrapped.render([wrapped.collect(Client(), first, last, period)],
                                  first, last, period=period)

        first, last = dt.date(2026, 12, 1), dt.date(2026, 12, 10)
        full = report(first, last, 'mes')
        self.assertEqual(full['activity_count'], 3)
        self.assertEqual(full['strongest_period'],
                         {'start':'2026-12-07','end':'2026-12-10','moving_label':'2 h 00 min'})
        short = report(first, dt.date(2026, 12, 2), 'mes')
        self.assertEqual(short['strongest_period']['start'], '2026-12-01')
        self.assertEqual(short['strongest_period']['end'], '2026-12-02')
        self.assertNotIn('strongest_period', report(first, first, 'semana'))
        week = report(dt.date(2026, 11, 30), dt.date(2026, 12, 6), 'semana')
        self.assertEqual(week['strongest_period']['start'], '2026-11-30')
        self.assertEqual(report(last, last, 'semana')['activity_count'], 0)
        self.assertIn(('2026-12-01','2026-12-10'), Client.windows)

    def test_body_weight_validates_rows_and_picks_last_record_per_day_and_month(self):
        first, last = dt.date(2026, 1, 1), dt.date(2026, 3, 5)
        state = {'unit': 'kg', 'bodyweight': [
            {'d': '2026-03-02', 'w': 98.3, 't': 90},
            {'d': '2026-01-05', 'w': 101.4},
            {'d': '2026-01-10', 'w': 100.9},
            {'d': '2026-03-02', 'w': 99, 't': 89},
            {'d': '2026-01-06', 'w': 0}, {'d': '2026-03-01', 'w': -2},
            {'d': '2026-03-03', 'w': '98'}, {'d': '2026-02-30', 'w': 98},
            {'d': '2025-12-31', 'w': 110}, {'d': '2026-03-06', 'w': 99},
        ]}
        before = copy.deepcopy(state)
        self.assertEqual(wrapped.body_weight(state, first, last, True), {
            'status': 'available', 'unit': 'kg', 'count': 3, 'invalid_count': 4,
            'latest': 98.3, 'change': -3.1, 'first_date': '2026-01-05',
            'months': [{'month': '2026-01', 'weight': 100.9}, {'month': '2026-03', 'weight': 98.3}],
        })
        self.assertEqual(state, before)

    def test_body_weight_single_record_is_in_source_unit_without_change(self):
        day = dt.date(2026, 3, 5)
        state = {'unit': 'lb', 'bodyweight': [{'d': day.isoformat(), 'w': 190},
                                             {'d': day.isoformat(), 'w': 191.3}]}
        self.assertEqual(wrapped.body_weight(state, day, day), {
            'status': 'available', 'unit': 'lb', 'count': 1, 'invalid_count': 0, 'latest': 191.3,
        })
        self.assertEqual(wrapped.body_weight(state, day + dt.timedelta(days=1), dt.date.max),
                         {'status': 'empty', 'invalid_count': 0})

    def test_opengym_report_uses_recorded_duration_and_only_populated_metrics(self):
        first,last = dt.date(2026,12,1),dt.date(2026,12,15)
        state = {'unit':'kg', 'routines':[{}], 'bodyweight':[{'d':'2026-12-02','w':77}],
                 'workouts':[
                     {'d':'2026-12-01','start':1,'end':3_600_001,'name':'Private workout',
                      'garminActivity':{'id':'PRIVATE','sport':'indoor_cycling','calories':220},
                      'entries':[{'mode':'cardio','sets':[{'min':35,'speed':9}]}]},
                     {'d':'2026-12-02','start':0,'end':1_800_000,
                      'entries':[{'sets':[{'r':10,'w':30},{'r':5,'done':False},{'r':8}]}]},
                     {'d':'2025-01-12','start':10,'end':1000},
                 ]}
        before=copy.deepcopy(state)
        result=wrapped.opengym_report([state],first,last,'mes')
        self.assertEqual(result['years'],[2026,2025])
        self.assertEqual(result['activity_count'],2)
        self.assertEqual(result['duration_label'],'1 h 30 min')
        self.assertEqual(result['longest_streak_days'],2)
        self.assertEqual(result['calories'],{'total':220,'count':1})
        self.assertEqual(result['strength'],{'sets':2,'reps':2,'load':1})
        self.assertEqual(result['weight']['latest'],77)
        for key in ('sleep','body_battery','distance','moving_label'):
            self.assertNotIn(key,result)
        self.assertNotIn('Private',json.dumps(result))
        self.assertEqual(state,before)

    def test_opengym_family_requires_two_active_profiles_and_omits_weight(self):
        day=dt.date(2026,12,15)
        data={'unit':'kg','bodyweight':[{'d':'2026-12-15','w':80}],
              'workouts':[{'d':'2026-12-15','start':0,'end':900000}]}
        self.assertEqual(wrapped.opengym_report([data,{}],day,day,'semana',True)['status'],'unavailable')
        result=wrapped.opengym_report([data,data],day,day,'semana',True)
        self.assertEqual(result['activity_count'],2)
        self.assertEqual(result['years'],[2026])
        self.assertNotIn('weight',result)
        self.assertNotIn('routines',result)

    def test_opengym_distance_groups_cardio_and_deduplicates_imports(self):
        day = dt.date(2026, 12, 15)
        run = {'d':day.isoformat(), 'id':'one', 'garminActivity':{'id':'42','sport':'running'},
               'entries':[{'mode':'cardio','sets':[{'min':30,'speed':10,'done':True},
                                                   {'min':30,'speed':10,'done':False}]}]}
        native = {'d':day.isoformat(), 'id':'native', 'entries':[
            {'mode':'cardio','sets':[{'min':10,'speed':6,'done':True},
                                     {'min':10,'speed':0,'done':True},
                                     {'min':10,'speed':'6','done':True},
                                     {'min':10,'speed':6,'done':False}]},
            {'mode':'reps','sets':[{'min':10,'speed':60,'done':True}]}]}
        missing = {'d':day.isoformat(), 'id':'empty'}
        state = {'unit':'lb','speedUnit':'mph','bodyweight':[],
                 'workouts':[run,run | {'id':'duplicate'},native,missing]}
        for period in ('semana','mes','ano'):
            with self.subTest(period=period):
                first,last = wrapped.period_dates(period, day.year, day)
                result=wrapped.opengym_report([state],first,last,period)
                self.assertEqual(result['distance'],{
                    'kilometers':6,'workouts':2,
                    'sports':[{'sport':'corrida','kilometers':5},{'sport':'cardio','kilometers':1}],
                })
        state['workouts']=[missing]
        self.assertNotIn('distance',wrapped.opengym_report([state],day,day,'semana'))
