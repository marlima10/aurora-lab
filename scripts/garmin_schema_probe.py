"""Inspect the Garmin response schema inside the existing connector."""
import argparse
from collections import Counter
import datetime as dt
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlencode


ACTIVITY_FIELDS = ('movingDuration', 'duration', 'distance', 'startTimeLocal', 'activityId')
SLEEP_FIELDS = ('calendarDate', 'sleepTimeSeconds')
BATTERY_FIELDS = ('date', 'bodyBatteryValuesArray', 'bodyBatteryValueDescriptorDTOList')
SLEEP = '/sleep-service/sleep/dailySleepSummariesByDate'
BATTERY = '/wellness-service/wellness/bodyBattery/reports/daily'


def probe(client, api_error, today):
    fields = Counter()
    sports = Counter()
    result = {'activities': {'pages': 0, 'records': 0, 'field_counts': fields, 'type_codes': sports}}
    status = result['activities']
    try:
        for offset in range(0, 1000, 25):
            page = client.activities(offset, 25, f'{today.year}-01-01', today.isoformat())
            status['pages'] += 1
            status['records'] += len(page)
            for row in page:
                fields.update(key for key in ACTIVITY_FIELDS if row.get(key) is not None)
                activity_type = row.get('activityType')
                code = activity_type.get('typeKey') if isinstance(activity_type, dict) else None
                if isinstance(code, str) and re.fullmatch(r'[a-zA-Z0-9_]{1,80}', code):
                    fields['activityType.typeKey'] += 1
                    sports[code] += 1
            if len(page) < 25:
                status['complete'] = True
                break
        else:
            status['complete'] = False
            status['limit_reached'] = True
    except api_error as error:
        status.update(complete=False, http_status=error.http_status)

    query = urlencode({'startDate': today - dt.timedelta(days=30), 'endDate': today})
    for name, path, expected in (('sleep', SLEEP, SLEEP_FIELDS), ('body_battery', BATTERY, BATTERY_FIELDS)):
        try:
            if client.access_token is None:
                # A failure exchanging the key should not be retried by later metrics.
                result[name] = {'not_tested': True}
                continue
            rows = client.request(path + '?' + query, 'Bearer ' + client.access_token)
            if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
                result[name] = {'unexpected_response_shape': True}
                continue
            result[name] = {
                'records': len(rows),
                'field_counts': {key: sum(row.get(key) is not None for row in rows) for key in expected},
            }
            if name == 'body_battery':
                descriptors = Counter()
                for row in rows:
                    columns = row.get('bodyBatteryValueDescriptorDTOList')
                    if isinstance(columns, list):
                        for item in columns:
                            if isinstance(item, dict):
                                key = item.get('bodyBatteryValueDescriptorKey')
                                if key in ('timestamp', 'bodyBatteryLevel', 'bodyBatteryStatus', 'bodyBatteryVersion'):
                                    descriptors[key] += 1
                result[name]['descriptor_counts'] = descriptors
        except api_error as error:
            result[name] = {'http_status': error.http_status}
    return result


def sleep_field_counts(client, api_error, today):
    first = today - dt.timedelta(days=30)
    query = urlencode({'startDate': first, 'endDate': today})
    try:
        client.authenticate()
        rows = client.request(SLEEP + '?' + query, 'Bearer ' + client.access_token)
    except api_error as error:
        return {'http_status': error.http_status}
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        return {'unexpected_response_shape': True}

    def paths(value, prefix, depth):
        if depth <= 0:
            return
        if isinstance(value, dict):
            for name, nested in value.items():
                if re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,79}', name):
                    child = f'{prefix}.{name}' if prefix else name
                    yield child
                    yield from paths(nested, child, depth - 1)
        elif isinstance(value, list):
            for item in value[:25]:
                yield from paths(item, prefix + '[]', depth - 1)

    counts = Counter()
    for row in rows:
        counts.update(set(paths(row, '', 4)))
    return {'records': len(rows), 'field_counts': dict(sorted(counts.items()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sleep-schema-only', action='store_true')
    profile = parser.add_mutually_exclusive_group(required=True)
    profile.add_argument('--confirmed-single-profile', action='store_true')
    profile.add_argument('--profile-hash')
    args = parser.parse_args()
    # Docker runs this with the connector's normal user and its existing client.
    sys.path.insert(0, '/app')
    from personal_api import PersonalAPI, PersonalAPIError

    root = Path('/data')
    if args.profile_hash:
        if not re.fullmatch(r'[0-9a-f]{64}', args.profile_hash):
            parser.error('Identificador do perfil inválido.')
        configurations = [root / args.profile_hash / 'personal-api.json']
    else:
        configurations = list(root.glob('*/personal-api.json'))
        if len(configurations) != 1:
            raise SystemExit('É necessário selecionar o perfil do titular. Nenhuma consulta foi feita.')
    path = configurations[0]
    if not path.is_file() or path.resolve() != path:
        raise SystemExit('Perfil sem chave local elegível. Nenhuma consulta foi feita.')
    try:
        client = PersonalAPI(json.loads(path.read_text())['api_key'])
    except (OSError, ValueError, KeyError, PersonalAPIError):
        raise SystemExit('Não foi possível inicializar o perfil Garmin.') from None
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).date()
    collect = sleep_field_counts if args.sleep_schema_only else probe
    print(json.dumps(collect(client, PersonalAPIError, today), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
