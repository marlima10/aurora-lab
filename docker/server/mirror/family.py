"""Family agenda projection, with opt-in sharing owned by individual accounts."""
import agenda


def preferences(data, owner, identity=None):
    with data.db() as db:
        flags = db.execute('SELECT planned, completed, training_identity FROM family_preferences WHERE owner=?', (owner,)).fetchone()
        events = db.execute('SELECT entry_id, mode FROM family_events WHERE owner=?', (owner,)).fetchall()
    planned, completed = flags[:2] if flags and identity and flags[2] == identity else (False, False)
    return {'planned': bool(planned), 'completed': bool(completed), 'events': dict(events)}


def save(data, owner, value, identity=None):
    with data.db() as db:
        if 'entry' in value:
            identifier = value['entry']
            mode = value.get('mode')
            if not isinstance(identifier, str) or mode not in ('private', 'busy', 'details', 'household'):
                raise ValueError('Compartilhamento inválido.')
            if not db.execute("SELECT 1 FROM entries WHERE id=? AND owner=? AND kind='event'", (identifier, owner)).fetchone():
                raise ValueError('Compromisso não encontrado.')
            if mode == 'private':
                db.execute('DELETE FROM family_events WHERE owner=? AND entry_id=?', (owner, identifier))
            else:
                db.execute('INSERT INTO family_events VALUES(?,?,?) ON CONFLICT(owner,entry_id) DO UPDATE SET mode=excluded.mode',
                           (owner, identifier, mode))
        else:
            flags = (value.get('planned'), value.get('completed'))
            if any(type(flag) is not bool for flag in flags) or (any(flags) and not identity):
                raise ValueError('Preferências inválidas.')
            db.execute('INSERT INTO family_preferences VALUES(?,?,?,?) ON CONFLICT(owner) DO UPDATE SET planned=excluded.planned,completed=excluded.completed,training_identity=excluded.training_identity',
                       (owner, *flags, identity))
    return preferences(data, owner, identity)


def collect(data, cfg, context, fetch):
    start, end = agenda.date_range(context)
    if (end - start).days > 6:
        raise ValueError('Escolha até sete dias.')
    first, last = start.isoformat(), end.isoformat()
    rows, people, unavailable = [], [], set()
    for index, member in enumerate(context['members']):
        owner, label = member['owner'], member['label']
        prefs = preferences(data, owner, member.get('identity'))
        people.append({'id': index, 'name': label})

        def append(row, person=index):
            rows.append({k: row[k] for k in ('day', 'time', 'title', 'status', 'source')}
                        | {'person': person})

        for entry in data.state(owner)['entries']:
            mode = prefs['events'].get(entry['id'])
            if entry['kind'] == 'event' and mode and first <= entry['day'] <= last:
                append(agenda.item('personal', '', entry['day'],
                                   entry['title'] if mode != 'busy' else 'Ocupado', time=entry['time']),
                       None if mode == 'household' else index)
        if member.get('identity') and (prefs['planned'] or prefs['completed']):
            result = agenda.collect(data, cfg, {'owner': owner, 'identity': member['identity'],
                                               'value': context}, fetch)
            if any(source['source'] == 'training' and source['status'] != 'ok' for source in result['sources']):
                unavailable.add('training')
            for row in result['items']:
                if row['source'] != 'training':
                    continue
                if row['status'] == 'Planejado' and prefs['planned']:
                    append(row)
                elif row['status'] == 'Realizado' and prefs['completed']:
                    append(row | {'title': 'Treino concluído', 'time': ''})
    identities = context.get('mealIdentities')
    if identities is None:
        identities = [context['mealIdentity']] if context.get('mealIdentity') else []
    seen_meals = set()
    for identity in dict.fromkeys(identities):
        try:
            meals = data.cached(('family-meals', identity, first, last), 60,
                                lambda: agenda.meals(fetch, cfg['mealieSecret'], identity, start, end))
            for row in meals:
                if row['id'] in seen_meals:
                    continue
                seen_meals.add(row['id'])
                rows.append({k: row[k] for k in ('day', 'time', 'title', 'status', 'source')}
                            | {'person': None})
        except (KeyError, OSError, ValueError):
            unavailable.add('meals')
    rows.sort(key=lambda row: (row['day'], row['time'], row['title']))
    return {'people': people, 'items': rows, 'unavailable': sorted(unavailable)}
