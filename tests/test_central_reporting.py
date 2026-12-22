import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ.setdefault('SC4_OFFLINE_TEST', '1')
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from sc4studio.reporting_client import (ReportingClient, ReportingDisabled,
                                        ReportingError, PROTOCOL)
from sc4studio.reporting import desktop_client, desktop_report, diagnostics


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body, headers=None):
        raw = json.dumps(body).encode()
        self.send_response(status)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        self.server.calls.append(('GET', self.path, self.headers.get('Authorization'), None))
        if self.path.startswith('/api/v1/config/'):
            self.reply(200, {'desktop_reporting': {'enabled': self.server.enabled, 'protocol': PROTOCOL}})
        else:
            self.reply(200, {'verified': self.server.verified})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.calls.append(('POST', self.path, self.headers.get('Authorization'), body))
        if self.server.rate_limited:
            return self.reply(429, {}, {'Retry-After': '30'})
        if self.path.endswith('/sessions'):
            self.reply(200, {'session_id': 'a' * 32, 'session_token': 'b' * 32,
                             'verification_url': self.server.verify_url})
        else:
            self.reply(200, {'tracking_id': 'MCC-123', 'state': 'confirmation_pending'})


class ReportingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.origin = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.server.calls = []
        self.server.enabled = True
        self.server.verified = False
        self.server.rate_limited = False
        self.server.verify_url = self.origin + '/verify/' + 'a' * 32
        self.client = ReportingClient(self.origin, enabled=True, allow_loopback_http=True)

    def test_disabled_never_contacts_service(self):
        with self.assertRaises(ReportingDisabled):
            desktop_client().start_session()
        self.assertEqual(self.server.calls, [])

    def test_origin_restrictions(self):
        for url in ('http://example.com', 'https://user:pass@example.com',
                    'https://example.com/path', 'https://example.com?key=x'):
            with self.assertRaises(ValueError):
                ReportingClient(url, enabled=True)

    def test_capability_required(self):
        self.server.enabled = False
        with self.assertRaises(ReportingDisabled):
            self.client.start_session()
        self.assertEqual(len(self.server.calls), 1)

    def test_browser_url_must_match_origin(self):
        for url in ('https://evil.example/verify', 'http://127.0.0.1.evil.example/verify',
                    self.origin + '/verify?token=secret', self.origin + '/verify#fragment'):
            self.server.verify_url = url
            with self.assertRaises(ReportingError):
                self.client.start_session()

    def test_verified_submission_and_token_handling(self):
        session = self.client.start_session()
        self.assertNotIn(session.token, repr(session))
        with self.assertRaises(ReportingError):
            self.client.submit(session, {'subject': 'test'})
        self.server.verified = True
        self.assertEqual(self.client.submit(session, {'subject': 'test'}), 'MCC-123')
        method, path, auth, body = self.server.calls[-1]
        self.assertEqual(method, 'POST')
        self.assertEqual(auth, 'Bearer ' + session.token)
        self.assertNotIn(session.token, json.dumps(body))
        self.assertEqual(body['application_id'], 'sc4-icon-studio')

    def test_rate_limit(self):
        self.server.rate_limited = True
        with self.assertRaises(ReportingError) as ctx:
            self.client.start_session()
        self.assertEqual(ctx.exception.status, 429)
        self.assertEqual(ctx.exception.retry_after, 30)

    def test_offline_error_is_sanitized(self):
        with patch('sc4studio.reporting_client.http.client.HTTPConnection.request',
                   side_effect=OSError('secret connection detail')):
            with self.assertRaises(ReportingError) as ctx:
                self.client.start_session()
        self.assertNotIn('secret', str(ctx.exception))

    def test_payload_and_diagnostics(self):
        d = diagnostics()
        self.assertEqual(d['application_id'], 'sc4-icon-studio')
        fields = {'Title *': 'Title', 'Description *': 'Description', 'Email *': 'a@example.com',
                  'Severity': 'Normal'}
        payload = desktop_report('Bug Report', fields, d, '', [])
        self.assertEqual(payload['subject'], 'Title')
        self.assertEqual(payload['email'], 'a@example.com')
        self.assertNotIn('Email *', payload['details'])


class ReportingUITests(unittest.TestCase):
    def test_wizard_is_gated_and_diagnostics_automatic(self):
        from PySide6.QtWidgets import QApplication
        from sc4studio.window import StudioWindow
        from sc4studio.dialogs import ReportPreview
        app = QApplication.instance() or QApplication([])
        parent = StudioWindow()
        dialog = ReportPreview(parent)
        try:
            self.assertTrue(dialog.cards[0].check.isChecked())
            dialog.fields['Title *'].setText('Example')
            dialog.fields['Description *'].setPlainText('Description')
            dialog.fields['Email *'].setText('reporter@example.com')
            dialog.stage(1)
            dialog.stage(2)
            self.assertFalse(dialog.verify.isEnabled())
            self.assertFalse(dialog.next.isEnabled())
            self.assertTrue(dialog.report()['system'])
            dialog.privacy.setChecked(True)
            dialog.submit()
            self.assertFalse(dialog.submitted)
        finally:
            dialog.close()
            parent.close()
            app.processEvents()
