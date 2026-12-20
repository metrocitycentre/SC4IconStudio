"""Loopback-only development service. Verification and email are simulated."""
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlsplit
import json,secrets,threading,time
from pathlib import Path
from sys import path
path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from sc4studio.reporting import valid_email,MAX_FILE,MAX_TOTAL,TYPES
import base64
sessions={};reports={};lock=threading.Lock()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,data,status=200,html=False):
        body=(data if html else json.dumps(data)).encode()
        self.send_response(status);self.send_header('Content-Type','text/html' if html else 'application/json')
        self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def do_GET(self):self.handle_request()
    def do_POST(self):self.handle_request()
    def handle_request(self):
        p=urlsplit(self.path).path.split('/')[1:];method=self.command
        try:
            size=int(self.headers.get('Content-Length',0))
            if size>18000000:return self.reply({'error':'too large'},413)
            raw=self.rfile.read(size)
            if p==['challenges'] and method=='POST':
                cid,token=secrets.token_hex(16),secrets.token_hex(32)
                with lock:sessions[cid]={'token':token,'verified':False,'expires':time.time()+900}
                return self.reply({'id':cid,'token':token,'url':f'http://127.0.0.1:{self.server.server_port}/verify/{cid}'})
            if len(p)==2 and p[0] in ('verify','challenges'):
                cid=p[1]
                with lock:
                    c=sessions.get(cid)
                    if not c or c['expires']<time.time():return self.reply({'error':'expired'},410)
                    if p[0]=='verify':
                        if method=='POST':c['verified']=True;return self.reply('Mock verification complete. Return to the app.',html=True)
                        return self.reply('<h1>Local mock verification</h1><p>Development only.</p><form method="post"><button>Simulate verification</button></form>',html=True)
                    if self.headers.get('Authorization')!='Bearer '+c['token']:return self.reply({'error':'unauthorized'},403)
                    return self.reply({'verified':c['verified']})
            if p==['reports'] and method=='POST':
                data=json.loads(raw);cid=data['challenge_id'];r=data['report'];f=r['fields']
                with lock:
                    c=sessions.get(cid)
                    if not c or not c['verified'] or self.headers.get('Authorization')!='Bearer '+c['token']:return self.reply({'error':'unauthorized'},403)
                    if not valid_email(f['Email *']) or not f['Title *'].strip() or not f['Description *'].strip():return self.reply({'error':'invalid'},400)
                    sizes=[len(base64.b64decode(a['data'],validate=True)) for a in r['attachments']]
                    if any(n>MAX_FILE for n in sizes) or sum(sizes)>MAX_TOTAL:return self.reply({'error':'size'},400)
                    rid=secrets.token_hex(16);reports[rid]={'state':'confirmation_pending','report':r}
                    del sessions[cid]
                return self.reply({'state':'confirmation_pending','mock_confirmation_url':f'http://127.0.0.1:{self.server.server_port}/confirm/{rid}'})
            if len(p)==2 and p[0]=='confirm' and p[1] in reports:
                if method=='POST':
                    reports[p[1]]['state']='created';return self.reply('Mock issue created locally. No GitHub request was made.',html=True)
                return self.reply('<h1>Mock email confirmation</h1><form method="post"><button>Simulate confirmation</button></form>',html=True)
            return self.reply({'error':'not found'},404)
        except (ValueError,KeyError,TypeError):return self.reply({'error':'invalid request'},400)
if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',8765),Handler)
    print('Mock listening on http://127.0.0.1:8765',flush=True)
    server.serve_forever()
