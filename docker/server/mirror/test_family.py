import http.client
import json
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import agenda
import api
import family


class FamilyTests(unittest.TestCase):
    def setUp(self):
        temporary = self.enterContext(tempfile.TemporaryDirectory())
        self.data = api.Data(str(Path(temporary) / 'mirror.db'))
        self.day = '2026-12-04'
        self.context = {'start': self.day, 'end': self.day, 'members': [
            {'owner': 'a', 'label': 'Ana', 'identity': 'gym-a'},
            {'owner': 'b', 'label': 'Bruno', 'identity': 'gym-b'},
        ], 'mealIdentity': 'house'}

    def add(self, owner, title):
        return self.data.save(owner, {'action': 'add', 'kind': 'event', 'title': title,
                                      'day': self.day, 'time': '10:00'})['entries'][0]['id']

    def test_tablet_only_receives_shared_projection(self):
        hidden = self.add('a', 'Consulta privada')
        shared = self.add('b', 'Título confidencial')
        with self.assertRaises(ValueError):
            family.save(self.data, 'b', {'entry': hidden, 'mode': 'details'})
        family.save(self.data, 'b', {'entry': shared, 'mode': 'busy'})
        family.save(self.data, 'a', {'planned': False, 'completed': True}, 'gym-a')
        plan = agenda.item('training', 'one', self.day, 'Plano pessoal', status='Planejado')
        completed = agenda.item('training', 'two', self.day, 'Nome particular', status='Realizado')
        meal = agenda.item('meals', 'three', self.day, 'Sopa')
        with (patch('agenda.collect', return_value={'sources': [], 'items': [plan, completed]}) as gym,
              patch('agenda.meals', return_value=[meal])):
            result = family.collect(self.data, {'mealieSecret': 'fixture'}, self.context, None)
            self.assertEqual({row['title'] for row in result['items']}, {'Ocupado', 'Treino concluído', 'Sopa'})
            self.assertEqual(gym.call_count, 1)
            self.assertEqual(gym.call_args.args[2]['identity'], 'gym-a')
            self.assertNotIn('gym-a', str(result))
            self.assertFalse(family.preferences(self.data, 'a', 'new-gym')['completed'])
            family.save(self.data, 'b', {'entry': shared, 'mode': 'private'})
            self.assertNotIn('Ocupado', str(family.collect(self.data, {'mealieSecret': 'fixture'}, self.context, None)))

    def test_household_events_are_unattributed_and_disappear_after_deletion(self):
        event = self.add('a', 'Jantar da casa')
        family.save(self.data, 'a', {'entry': event, 'mode': 'household'})
        self.context['mealIdentity'] = None
        result = family.collect(self.data, {}, self.context, None)
        self.assertIsNone(result['items'][0]['person'])
        self.data.save('a', {'action': 'delete', 'id': event})
        self.assertEqual(family.preferences(self.data, 'a')['events'], {})
        self.assertEqual(family.collect(self.data, {}, self.context, None)['items'], [])

    def test_meal_plans_merge_without_duplicating_the_same_household_entry(self):
        self.context['mealIdentities'] = ['house-a', 'house-b']
        soup = agenda.item('meals', 'one', self.day, 'Sopa')
        salad = agenda.item('meals', 'two', self.day, 'Salada')
        with patch('agenda.meals', side_effect=[[soup], [soup, salad]]) as meals:
            result = family.collect(self.data, {'mealieSecret': 'fixture'}, self.context, None)
        self.assertEqual([row['title'] for row in result['items']], ['Salada', 'Sopa'])
        self.assertEqual([call.args[2] for call in meals.call_args_list], ['house-a', 'house-b'])
        self.assertTrue(all(row['person'] is None for row in result['items']))

    def test_authenticated_tablet_reads_the_actual_mirror_endpoint(self):
        auth_path = str(Path(__file__).resolve().parents[1] / 'auth')
        with patch.object(sys, 'path', [auth_path, *sys.path]):
            from server import COOKIE, handler as auth_handler
            from store import ADMIN_EMAIL, Store

        def serve(handler):
            server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            self.addCleanup(server.server_close)
            self.addCleanup(thread.join)
            self.addCleanup(server.shutdown)
            return server

        key = 'fixture-family-mirror-secret-with-enough-length'
        mirror_service = serve(api.handler(self.data, {'token': key}))
        store = Store(Path(self.data.path).with_name('auth.db'))
        password = 'synthetic-family-password'
        store.initialize(password)
        ana, bruno, tablet = ('ana', 'bruno', 'tablet')
        accounts = (ana, bruno, tablet)
        for account in accounts:
            store.issue(ADMIN_EMAIL, account, password)
        users = [store.authenticate(account, password, 'fixture') for account in accounts]
        owner, other, display = users
        origin = 'https://aurora.example.test'
        auth_service = serve(auth_handler(store, origin, apps_config={
            '_mirror_secret': key, '_family': {'tablet': tablet, 'members': {ana: 'Ana', bruno: 'Bruno'}},
        }))

        def post(path, session, body):
            connection = http.client.HTTPConnection(*auth_service.server_address, timeout=5)
            try:
                token, csrf = session
                connection.request('POST', '/auth/' + path, json.dumps(body), {
                    'Cookie': f'{COOKIE}={token}', 'X-Aurora-CSRF': csrf, 'Origin': origin,
                    'Content-Type': 'application/json',
                })
                response = connection.getresponse()
                return response.status, json.loads(response.read())
            finally:
                connection.close()

        period = {'start': self.day, 'end': self.day}
        url = f'http://127.0.0.1:{mirror_service.server_port}/query'
        with patch('mirror.QUERY_URL', url):
            status, saved = post('mirror/save', owner, {'action': 'add', 'kind': 'event',
                                                        'day': self.day, 'title': 'Compromisso pessoal'})
            self.assertEqual(status, 200)
            identifier = saved['entries'][0]['id']
            share = {'entry': identifier, 'mode': 'busy'}
            self.assertEqual(post('family/agenda', display, period)[1]['items'], [])
            self.assertEqual(post('family/preferences', other, share)[0], 400)
            self.assertEqual(post('family/preferences', display, share)[0], 403)
            self.assertEqual(post('family/preferences', owner, share)[0], 200)
            status, panel = post('family/agenda', display, period)
            self.assertEqual(status, 200)
            self.assertEqual([item['title'] for item in panel['items']], ['Ocupado'])
            self.assertEqual(post('family/preferences', owner, share | {'mode': 'private'})[0], 200)
            self.assertEqual(post('family/agenda', display, period)[1]['items'], [])
