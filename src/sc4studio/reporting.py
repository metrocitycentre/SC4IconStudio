"""Explicitly configured reporting service protocol; no privileged client secrets."""
import base64, http.client, json, platform, re, sys
from pathlib import Path
from urllib.parse import urlsplit, quote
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
    return {'Application':'SC4 Icon Studio 0.4.0','OS':platform.system()+' '+platform.release(),
            'Architecture':platform.machine(),'Python':platform.python_version(),'Qt':qVersion()}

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

class ReportClient:
    def __init__(self,endpoint):
        u=urlsplit(endpoint.rstrip('/'))
        if not u.hostname or u.username or u.password or u.query or u.fragment or (
            u.scheme!='https' and not (u.scheme=='http' and u.hostname in ('localhost','127.0.0.1','::1'))):
            raise ValueError('Configure an HTTPS reporting endpoint or a loopback mock.')
        self.url=u
    def request(self,method,path,body=None,token=None,task=None):
        cls=http.client.HTTPSConnection if self.url.scheme=='https' else http.client.HTTPConnection
        conn=cls(self.url.hostname,self.url.port,timeout=30)
        if task:task.abort=conn.close;task.check()
        try:
            headers={'Content-Type':'application/json'}
            if token:headers['Authorization']='Bearer '+token
            conn.request(method,self.url.path+path,json.dumps(body).encode() if body is not None else None,headers)
            r=conn.getresponse();raw=r.read(1024*1024)
            if not 200<=r.status<300:raise RuntimeError(f'Reporting service returned HTTP {r.status}. Please retry.')
            return json.loads(raw)
        except (OSError,ValueError,http.client.HTTPException) as e:
            raise RuntimeError('Reporting service unavailable. Please retry.') from e
        finally:
            conn.close()
            if task:task.abort=None
    def challenge(self,task=None):return self.request('POST','/challenges',{},task=task)
    def status(self,id,token,task=None):return self.request('GET','/challenges/'+quote(id,safe=''),token=token,task=task)
    def submit(self,id,token,report,task=None):
        return self.request('POST','/reports',{'challenge_id':id,'report':report},token,task)
