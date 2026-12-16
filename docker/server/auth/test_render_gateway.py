import re
import unittest

from render_gateway import render


class GatewayRenderTest(unittest.TestCase):
    def test_muse_routes_are_exact_get_only_and_leave_sso_in_place(self):
        origin = 'https://portal.example.test'
        config = render(origin)
        servers = re.findall(r'^server \{\n(.*?)^}', config, re.M | re.S)
        routes = {}
        for server in servers:
            port = int(re.search(r'listen (\d+);', server)[1])
            for path, rules in re.findall(r'^    location ([^\n]+) \{\n(.*?)^    }', server, re.M | re.S):
                if any(part.startswith('/api/token') or part == '/api/' for part in path.split()):
                    routes[port, path] = rules
            if port in (8080, 8081):
                self.assertIn(f'error_page 401 =302 {origin}/auth/;', server)
                self.assertRegex(server, r'location / \{[^}]+auth_request /_aurora_verify;')

        expected = ['/api/token/me', '/api/token/data']
        self.assertEqual(set(routes), {(8081, '= ' + path) for path in expected})
        for path in expected:
            rules = routes[8081, '= ' + path]
            self.assertIn('if ($request_method != GET) { return 405; }', rules)
            self.assertIn(f'if ($request_uri != {path}) {{ return 404; }}', rules)
            self.assertIn('auth_request off;', rules)
            self.assertIn('proxy_intercept_errors off;', rules)
            self.assertIn('proxy_pass_request_headers off;', rules)
            self.assertIn('proxy_pass_request_body off;', rules)
            self.assertIn('proxy_set_header Authorization $http_authorization;', rules)
            self.assertIn('set $muse_opengym http://opengym-web:80;', rules)
            self.assertIn(f'proxy_pass $muse_opengym{path};', rules)
            self.assertIn('access_log off;', rules)


if __name__ == '__main__':
    unittest.main()
