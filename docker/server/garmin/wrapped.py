"""Read-only Wrapped calculations and aggregate-only per-profile cache."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import tempfile
import threading
import time

from personal_api import PersonalAPI, PersonalAPIError


SOURCE = 'Garmin · API pessoal'
TIMEZONE = dt.timezone(dt.timedelta(hours=-3))
SPORTS = {
    'corrida': {'running', 'trail_running', 'treadmill_running', 'virtual_run', 'track_running',
                'indoor_running', 'ultra_run', 'ultra_running'},
    'pedal': {'cycling', 'road_biking', 'mountain_biking', 'indoor_cycling', 'virtual_ride',
              'virtual_cycling', 'gravel_cycling', 'bmx', 'cyclocross', 'e_bike', 'e_mountain_biking',
              'gravel_biking', 'road_cycling', 'mountain_cycling', 'track_cycling'},
    'natação': {'swimming', 'lap_swimming', 'pool_swimming', 'open_water_swimming'},
}


def number(value, maximum):
    if type(value) in (int, float) and 0 <= value <= maximum:
        return value
    return None


def day_in(value, first, last):
    try:
        return date if first <= (date := dt.date.fromisoformat(value)) <= last else None
    except (TypeError, ValueError):
        return None


def sport_of(row):
    activity = row.get('activityType')
    code = activity.get('typeKey') if isinstance(activity, dict) else None
    if isinstance(code, str):
        for sport, codes in SPORTS.items():
            if code in codes:
                return sport
    return {'strength_training': 'musculação', 'indoor_cardio': 'cardio'}.get(
        code if isinstance(code, str) else None, 'outra modalidade')


def duration_label(seconds):
    hours, minutes = divmod(int(seconds // 60), 60)
    return f'{hours} h {minutes:02d} min'


def metric_error(error):
    if error.http_status in (401, 403):
        return 'credencial_recusada'
    return 'limite_da_api' if error.http_status == 429 else 'dados_indisponiveis'


def activities(client, first, last, year_start):
    result = {'count': 0, 'seconds': 0, 'missing_moving': 0, 'months': {},
              'meters': {}, 'days': [], 'longest': None, 'error': None}
    seen = set()
    days = set()
    months = Counter()
    meters = Counter()
    try:
        for offset in range(0, 1000, 25):
            page = client.activities(offset, 25, year_start.isoformat(), last.isoformat())
            for row in page:
                raw_day = row.get('startTimeLocal')
                day = day_in(raw_day[:10] if isinstance(raw_day, str) else None, year_start, last)
                identifier = row.get('activityId')
                if day is None or not str(identifier).isdigit() or str(identifier) in seen:
                    continue
                seen.add(str(identifier))
                days.add(day.isoformat())
                if day < first:
                    continue
                result['count'] += 1
                sport = sport_of(row)
                distance = number(row.get('distance'), 2_000_000)
                if sport in SPORTS and distance:
                    meters[sport] += distance
                moving = number(row.get('movingDuration'), 604_800)
                if moving is None:
                    result['missing_moving'] += 1
                    continue
                result['seconds'] += moving
                months[day.isoformat()[:7]] += moving
                longest = result['longest']
                if moving > 0 and (longest is None or (-moving, day.isoformat(), sport) <
                                   (-longest['seconds'], longest['date'], longest['sport'])):
                    result['longest'] = {'seconds': moving, 'date': day.isoformat(), 'sport': sport}
            if len(page) < 25:
                break
        else:
            result['error'] = 'periodo_incompleto'
    except PersonalAPIError as error:
        result['error'] = metric_error(error)
    result.update(months=dict(months), meters=dict(meters), days=sorted(days))
    return result


def battery_level(row):
    descriptors = row.get('bodyBatteryValueDescriptorDTOList')
    readings = row.get('bodyBatteryValuesArray')
    if not isinstance(descriptors, list) or not isinstance(readings, list):
        return None
    columns = {item.get('bodyBatteryValueDescriptorIndex') for item in descriptors
               if isinstance(item, dict) and item.get('bodyBatteryValueDescriptorKey') == 'bodyBatteryLevel'
               and type(item.get('bodyBatteryValueDescriptorIndex')) is int}
    if len(columns) != 1:
        return None
    index = columns.pop()
    levels = (number(entry[index], 100) for entry in readings
              if isinstance(entry, list) and 0 <= index < len(entry))
    return max((level for level in levels if level is not None), default=None)


def daily(query, first, last, date_field, read):
    samples = {}
    start = first
    try:
        while start <= last:
            end = min(last, start + dt.timedelta(days=30))
            for row in query(start.isoformat(), end.isoformat()):
                date = day_in(row.get(date_field), start, end)
                value = read(row)
                if date is not None and value is not None:
                    samples[date] = max(samples.get(date, value), value)
            start = end + dt.timedelta(days=1)
    except PersonalAPIError as error:
        return {'count': 0, 'sum': 0, 'error': metric_error(error)}
    return {'count': len(samples), 'sum': sum(samples.values()), 'error': None}


def collect(client, first, last):
    result = activities(client, first, last, first)
    if not result['error'] and first.isoformat() in result['days'] and first.year > 1900:
        previous = activities(client, dt.date(first.year - 1, 1, 1), first - dt.timedelta(days=1),
                              dt.date(first.year - 1, 1, 1))
        if previous['error']:
            result['streak_error'] = previous['error']
        else:
            result['days'] = previous['days'] + result['days']
    if result['error'] in ('credencial_recusada', 'limite_da_api'):
        missing = {'count': 0, 'sum': 0, 'error': result['error']}
        return {'activities': result, 'sleep': missing, 'body_battery': missing}
    return {
        'activities': result,
        'sleep': daily(client.sleep_summaries, first, last, 'calendarDate',
                       lambda row: number(row.get('sleepTimeSeconds'), 86_400) or None),
        'body_battery': daily(client.body_battery_reports, first, last, 'date', battery_level),
    }


def render(reports, first, last, family=False):
    result = {'source': SOURCE, 'period': {'start': first.isoformat(), 'end': last.isoformat()},
              'scope': 'family' if family else 'individual', 'contributors': len(reports),
              'unavailable': {}, 'check_in_garmin': []}
    rows = [report['activities'] for report in reports]
    errors = [row['error'] for row in rows if row['error']]
    if errors:
        result['unavailable']['activities'] = errors[0]
    else:
        months, meters = Counter(), Counter()
        dates = sorted({dt.date.fromisoformat(value) for row in rows for value in row['days']})
        for row in rows:
            months.update(row['months'])
            meters.update(row['meters'])
        streak = best = 0
        previous = None
        for day in dates:
            streak = streak + 1 if previous and (day - previous).days == 1 else 1
            if day >= first:
                best = max(best, streak)
            previous = day
        longest = min((row['longest'] for row in rows if row['longest']),
                      key=lambda row: (-row['seconds'], row['date'], row['sport']), default=None)
        count = sum(row['count'] for row in rows)
        missing = sum(row['missing_moving'] for row in rows)
        seconds = sum(row['seconds'] for row in rows)
        result.update(activity_count=count, missing_moving_count=missing, longest_streak_days=best,
                      first_activity_date=next((day.isoformat() for day in dates if day >= first), None),
                      moving_seconds=seconds if count > missing else None,
                      moving_label=duration_label(seconds) if count > missing else None,
                      months=[{'month': key, 'seconds': months[key]} for key in sorted(months)],
                      strongest_month=min((key for key in months if months[key] > 0),
                                          key=lambda key: (-months[key], key), default=None),
                      sports=[{'sport': key, 'kilometers': round(value / 1000, 2)}
                              for key, value in sorted(meters.items(), key=lambda item: (-item[1], item[0]))],
                      longest=longest | {'duration_label': duration_label(longest['seconds'])} if longest else None)
        if any(row.get('streak_error') for row in rows):
            result['longest_streak_days'] = None
            result['unavailable']['streak'] = 'periodo_incompleto'
        if missing:
            result['check_in_garmin'].append('tempo_em_movimento')
    for key in ('sleep', 'body_battery'):
        samples = [report[key] for report in reports if report[key]['count']]
        if len(samples) >= (2 if family else 1):
            count = sum(item['count'] for item in samples)
            value = sum(item['sum'] for item in samples) / count
            result[key] = {'status': 'available', 'samples': count, 'average': round(value, 1)}
            if key == 'sleep':
                result[key]['duration_label'] = duration_label(value)
        else:
            reason = next((report[key]['error'] for report in reports if report[key]['error']),
                          'dados_indisponiveis')
            result[key] = {'status': 'unavailable', 'message': 'Dados indisponíveis'}
            result['unavailable'][key] = reason
            result['check_in_garmin'].append(key)
    return result


class Wrapped:
    def __init__(self):
        self.worker = ThreadPoolExecutor(max_workers=2)
        self.lock = threading.Lock()
        self.pending = set()

    def cached(self, directory, first, last):
        credential = directory / 'personal-api.json'
        stamp = credential.stat().st_mtime_ns
        cache = directory / 'insights' / f'{first.year}.json'
        marker = [stamp, last.isoformat()]
        with self.lock:
            try:
                data = json.loads(cache.read_text())
                if data['marker'] == marker and 0 <= time.time() - data['saved'] < 3600:
                    return data['report']
            except (OSError, ValueError, KeyError, TypeError):
                pass
            if cache not in self.pending and len(self.pending) < 8:
                self.pending.add(cache)
                self.worker.submit(self.refresh, credential, marker, cache, first, last)
        return None

    def refresh(self, credential, marker, cache, first, last):
        try:
            try:
                client = PersonalAPI(json.loads(credential.read_text())['api_key'])
                report = collect(client, first, last)
            except (OSError, ValueError, KeyError, TypeError, PersonalAPIError):
                missing = {'count': 0, 'sum': 0, 'error': 'dados_indisponiveis'}
                report = {'activities': {'error': 'dados_indisponiveis'}, 'sleep': missing,
                          'body_battery': missing}
            if credential.stat().st_mtime_ns == marker[0]:
                cache.parent.mkdir(mode=0o700, exist_ok=True)
                fd, temporary = tempfile.mkstemp(dir=cache.parent, prefix='.wrapped-')
                try:
                    with os.fdopen(fd, 'w') as output:
                        json.dump({'marker': marker, 'saved': time.time(), 'report': report}, output)
                    os.replace(temporary, cache)
                finally:
                    Path(temporary).unlink(missing_ok=True)
        finally:
            with self.lock:
                self.pending.discard(cache)

    def report(self, root, identity, family_identities, year):
        today = dt.datetime.now(TIMEZONE).date()
        if type(year) is not int or not 1900 <= year <= today.year:
            return 400, {'error': 'Ano inválido.'}
        first, last = dt.date(year, 1, 1), min(today, dt.date(year, 12, 31))

        def directory(value):
            return root / hashlib.sha256(value.encode()).hexdigest()

        own = directory(identity) if identity else None
        family = own is None or not (own / 'personal-api.json').is_file()
        if family:
            profiles = [profile for profile in {directory(value) for value in family_identities}
                        if (profile / 'personal-api.json').is_file()
                        and not (profile / 'insights-family-opt-out').exists()]
            if len(profiles) < 2:
                message = 'Ainda não há dados suficientes para o total da família.' if profiles else 'Conecte seu Garmin.'
                return 200, {'scope': 'family', 'status': 'unavailable', 'message': message}
        else:
            profiles = [own]
        try:
            reports = [self.cached(profile, first, last) for profile in profiles]
        except OSError:
            return 503, {'error': 'Insights indisponível no momento.'}
        if any(report is None for report in reports):
            return 202, {'status': 'pending', 'scope': 'family' if family else 'individual'}
        if family and any((profile / 'insights-family-opt-out').exists()
                          or not (profile / 'personal-api.json').is_file() for profile in profiles):
            return 202, {'status': 'pending', 'scope': 'family'}
        return 200, render(reports, first, last, family)
