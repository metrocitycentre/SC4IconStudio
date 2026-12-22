"""Explicitly configured reporting service protocol; no privileged client secrets."""
import base64, platform, re
from pathlib import Path
from PySide6.QtCore import qVersion
from .services import data_dir,log_directory

MAX_FILE=5*1024*1024
MAX_TOTAL=12*1024*1024
TYPES={'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.gif':'image/gif',
       '.txt':'text/plain','.log':'text/plain'}

def redact(text):
    text=re.sub(r'(?i)(bearer\s+|(?:token|password|api[_-]?key|secret)\s*[:=]\s*)[^\s,;]+',r'\1[redacted]',text)
    text=re.sub(r'\b(?:gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+|sk-[A-Za-z0-9_-]+)\b','[redacted]',text)
    text=re.sub(r'(?i)[A-Z]:\\Users\\[^\\\s]+',r'[user directory]',text)
    text=re.sub(r'/home/[^/\s]+','[user directory]',text)
    return text

def diagnostics():
    from . import __version__
    return {'application_id':'sc4-icon-studio', 'application':'SC4 Icon Studio',
            'version':__version__, 'os':platform.system()+' '+platform.release(),
            'os_build':platform.version(), 'architecture':platform.machine(), 'qt':qVersion()}

def recent_logs():
    try:return redact((log_directory()/'studio.log').read_text(encoding='utf-8',errors='replace')[-16000:])
    except (OSError,TypeError):return 'No application log is available.'

def attachment(name,data):
    name=Path(name).name
    ext=Path(name).suffix.lower()
    if ext not in TYPES or not data or len(data)>MAX_FILE:raise ValueError('Unsupported or oversized attachment.')
    signatures={'.png':b'\x89PNG\r\n\x1a\n','.jpg':b'\xff\xd8','.jpeg':b'\xff\xd8','.gif':b'GIF'}
    if ext in signatures and not data.startswith(signatures[ext]):raise ValueError('Image content does not match its extension.')
    if ext in ('.txt','.log'):
        data=redact(data.decode('utf-8',errors='replace')).encode()
    return {'name':name,'type':TYPES[ext],'data':base64.b64encode(data).decode(),'size':len(data)}

def valid_email(s):
    return len(s)<=254 and bool(re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',s))


# Live desktop endpoints are not deployed. Enabling requires a reviewed release
# after the backend advertises the documented protocol.
REPORTING_ORIGIN = 'https://api.metrocitycentre.com'
DESKTOP_REPORTING_ENABLED = False

from .reporting_client import ReportingClient as ReportClient

def desktop_client():
    return ReportClient(REPORTING_ORIGIN, 'sc4-icon-studio', enabled=DESKTOP_REPORTING_ENABLED)

def desktop_report(issue_type, fields, system, logs, attachments):
    return {'category':issue_type, 'subject':fields['Title *'],
            'description':fields['Description *'], 'email':fields['Email *'],
            'diagnostics':system, 'details':{k:v for k,v in fields.items()
                if k not in ('Title *','Description *','Email *') and v},
            'logs':logs, 'attachments':attachments}
