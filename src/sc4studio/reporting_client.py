"""Reusable, UI-independent desktop reporting client.

The desktop protocol is a proposed contract. Keep enabled=False until the
service implements and advertises it. See docs/CENTRAL-REPORTING.md.
"""
from dataclasses import dataclass, field
import http.client
import json
import re
import ssl
from urllib.parse import quote, urlsplit

PROTOCOL = 'turnstile-session-v1'
MAX_RESPONSE = 65536
MAX_REQUEST = 18_000_000
_ID = re.compile(r'[A-Za-z0-9_-]{16,128}\Z')


class ReportingError(RuntimeError):
    """A user-safe service error; never includes server bodies or credentials."""
    def __init__(self, message, status=None, retry_after=None):
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after


class ReportingDisabled(ReportingError):
    pass


@dataclass(frozen=True)
class VerificationSession:
    id: str
    token: str = field(repr=False)
    url: str


def _origin(value, allow_loopback_http=False):
    try:
        u = urlsplit(value)
        port = u.port
        if (not u.hostname or u.username is not None or u.password is not None
                or u.query or u.fragment or u.path not in ('', '/')
                or not (u.scheme == 'https' or
                        (allow_loopback_http and u.scheme == 'http' and
                         u.hostname in ('127.0.0.1', 'localhost', '::1')))):
            raise ValueError()
        return (u.scheme, u.hostname.lower(), port or (443 if u.scheme == 'https' else 80))
    except (ValueError, TypeError):
        raise ValueError('Reporting requires a valid HTTPS origin.') from None


class ReportingClient:
    """No network activity occurs unless explicitly enabled and advertised."""
    def __init__(self, origin, app_id='sc4-icon-studio', *, enabled=False,
                 allow_loopback_http=False, timeout=15):
        self.origin = _origin(origin, allow_loopback_http)
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}', app_id):
            raise ValueError('Invalid reporting application ID.')
        self.app_id = app_id
        self.enabled = enabled
        self.allow_loopback_http = allow_loopback_http
        self.timeout = timeout

    def _require_enabled(self):
        if not self.enabled:
            raise ReportingDisabled('Desktop reporting is not enabled yet.')

    def _request(self, method, path, body=None, token=None, task=None):
        self._require_enabled()
        scheme, host, port = self.origin
        if scheme == 'https':
            conn = http.client.HTTPSConnection(host, port, timeout=self.timeout,
                                               context=ssl.create_default_context())
        else:
            conn = http.client.HTTPConnection(host, port, timeout=self.timeout)
        if task:
            task.abort = conn.close
        try:
            if task:
                task.check()
            data = None if body is None else json.dumps(body, ensure_ascii=False).encode('utf-8')
            if data is not None and len(data) > MAX_REQUEST:
                raise ReportingError('The report is too large.')
            headers = {'Accept': 'application/json'}
            if data is not None:
                headers['Content-Type'] = 'application/json'
            if token:
                headers['Authorization'] = 'Bearer ' + token
            # http.client does not follow redirects. Session tokens never leave this origin.
            conn.request(method, path, body=data, headers=headers)
            response = conn.getresponse()
            if response.status == 429:
                retry = response.getheader('Retry-After', '')
                seconds = min(int(retry), 86400) if retry.isdigit() and len(retry) <= 6 else None
                message = 'Reporting rate limit reached.'
                if seconds is not None:
                    message += f' Try again in {seconds} seconds.'
                raise ReportingError(message, 429, seconds)
            if response.status in (502, 503, 504):
                raise ReportingError('Reporting service is temporarily unavailable.', response.status)
            if response.status in (401, 403, 410):
                raise ReportingError('Reporting session is invalid or expired. Start a new verification.', response.status)
            if not 200 <= response.status < 300:
                raise ReportingError(f'Reporting service returned HTTP {response.status}.', response.status)
            raw = response.read(MAX_RESPONSE + 1)
            if len(raw) > MAX_RESPONSE:
                raise ReportingError('Invalid reporting service response.')
            result = json.loads(raw)
            if not isinstance(result, dict):
                raise ValueError()
            return result
        except (OSError, http.client.HTTPException, ValueError, UnicodeError):
            raise ReportingError('Cannot reach the reporting service or read its response.') from None
        finally:
            conn.close()
            if task:
                task.abort = None

    def check_capability(self, task=None):
        result = self._request('GET', '/api/v1/config/' + quote(self.app_id, safe=''), task=task)
        capability = result.get('desktop_reporting')
        if (not isinstance(capability, dict) or capability.get('enabled') is not True
                or capability.get('protocol') != PROTOCOL):
            raise ReportingDisabled('The service does not support desktop reporting yet.')
        return True

    def _verification_url(self, value):
        try:
            u = urlsplit(value)
            if u.username is not None or u.password is not None or u.fragment or u.query or not u.path.startswith('/'):
                raise ValueError()
            if _origin(f'{u.scheme}://{u.netloc}', self.allow_loopback_http) != self.origin:
                raise ValueError()
            return value
        except (ValueError, TypeError):
            raise ReportingError('The service returned an invalid verification URL.') from None

    def start_session(self, task=None):
        self.check_capability(task)
        result = self._request('POST', '/api/v1/reporting/desktop/sessions',
                               {'application_id': self.app_id}, task=task)
        sid, token = result.get('session_id'), result.get('session_token')
        if not isinstance(sid, str) or not _ID.fullmatch(sid) or not isinstance(token, str) or not _ID.fullmatch(token):
            raise ReportingError('The service returned an invalid reporting session.')
        return VerificationSession(sid, token, self._verification_url(result.get('verification_url')))

    def session_verified(self, session, task=None):
        result = self._request('GET', '/api/v1/reporting/desktop/sessions/' + quote(session.id, safe=''),
                               token=session.token, task=task)
        return result.get('verified') is True

    def submit(self, session, report, task=None):
        self._require_enabled()
        if not self.session_verified(session, task):
            raise ReportingError('Complete browser verification before submitting.')
        result = self._request('POST', '/api/v1/reporting/desktop/reports',
                               {'application_id': self.app_id, 'session_id': session.id, 'report': report},
                               token=session.token, task=task)
        tracking = result.get('tracking_id')
        if not isinstance(tracking, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', tracking):
            raise ReportingError('The service did not return a valid tracking ID.')
        if result.get('state') != 'confirmation_pending':
            raise ReportingError('Unexpected report confirmation state.')
        return tracking
