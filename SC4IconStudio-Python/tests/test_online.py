import io,json,os,sys,tempfile,threading,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from PIL import Image,ImageDraw
from sc4studio.online import Generator,Iconify,Cache,svg_sprite,request
from sc4studio.services import Settings
from sc4studio.credentials import Credentials

class Handler(BaseHTTPRequestHandler):
    seen=[]
    def log_message(self,*args):pass
    def do_HEAD(self):
        self.send_response(200);self.end_headers()
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.seen.append((body,self.headers.get('Authorization')))
        image=Image.new('RGB',(64,64),'white')
        ImageDraw.Draw(image).rectangle((15,10,48,53),fill='black')
        buf=io.BytesIO();image.save(buf,format='PNG')
        self.send_response(200);self.end_headers();self.wfile.write(buf.getvalue())
    def do_GET(self):
        self.send_response(429);self.end_headers()

class OnlineTests(unittest.TestCase):
    def test_custom_provider_contract(self):
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            url='http://127.0.0.1:%d/generate'%server.server_port
            cfg=Settings(provider='custom',endpoint=url)
            g=Generator();self.assertTrue(g.test(cfg,secret='test-key'))
            sprite=g.generate(cfg,'pool hall','Civic / Recreation','test-key',None)
            self.assertEqual(len(sprite),3872)
            body,auth=Handler.seen[-1]
            self.assertIn('pool hall',body['prompt']);self.assertIn('Civic',body['prompt'])
            self.assertEqual(auth,'Bearer test-key')
            self.assertEqual((body['width'],body['height']),(512,512))
            with self.assertRaisesRegex(RuntimeError,'rate limit'):request(url)
        finally:server.shutdown();server.server_close();thread.join()
    def test_search_license_and_cache(self):
        with tempfile.TemporaryDirectory() as d:
            cache=Cache(Path(d)/'cache.db');service=Iconify(cache)
            search={'icons':['mdi:home','other:home','bad:home','mdi:home','bad/unsafe']}
            collections={'mdi':{'name':'Material','license':{'spdx':'Apache-2.0'},'author':{'name':'Author'}},
                         'other':{'license':{'spdx':'MIT'}},'bad':{'license':{'spdx':'unknown'}}}
            def fake(url,**kw):
                return json.dumps(collections if url.endswith('/collections') else search).encode(),{}
            with patch('sc4studio.online.request',side_effect=fake) as call:
                self.assertEqual([x[0] for x in service.search('home')],['mdi:home','other:home','bad:home'])
                self.assertEqual(service.metadata('mdi:home')['license'],'Apache-2.0')
                service.search('home');self.assertEqual(call.call_count,2)
    def test_credentials_are_scoped(self):
        a=Credentials('custom','https://example.com/a');b=Credentials('custom','https://example.com/b')
        self.assertNotEqual(a.target,b.target)
        if sys.platform!='win32':
            a.save('test-key')
            self.assertEqual(Credentials('custom','https://example.com/a').read(),'test-key')
            self.assertEqual(b.read(),'');a.save('')
    def test_multicolour_svg_rejected(self):
        svg=b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect fill="#f00" width="12" height="12"/><circle fill="#00f" cx="16" cy="16" r="4"/></svg>'
        with self.assertRaises(ValueError):svg_sprite(svg)

class CandidateProviderTests(unittest.TestCase):
    def test_multiple_candidates_one_request(self):
        import base64
        from sc4studio.online import process_candidate
        im=Image.new('RGB',(32,32),'white');ImageDraw.Draw(im).rectangle((6,6,25,25),fill='black')
        data=io.BytesIO();im.save(data,format='PNG')
        payload=json.dumps({'images':[base64.b64encode(data.getvalue()).decode()]*3}).encode()
        cfg=Settings(provider='custom',endpoint='https://example.com/generate')
        with patch('sc4studio.online.request',return_value=(payload,{})) as call:
            candidates=Generator().generate_raw(cfg,'house','Zoning',None,None)
            self.assertEqual(len(candidates),3);self.assertEqual(call.call_count,1)
            self.assertEqual(len(process_candidate(candidates[2])),3872)
    def test_invalid_candidate_response(self):
        cfg=Settings(provider='custom',endpoint='https://example.com/generate')
        with patch('sc4studio.online.request',return_value=(b'{"images":[]}',{})):
            with self.assertRaisesRegex(ValueError,'Invalid candidate'):Generator().generate_raw(cfg,'house','menu',None,None)
    def test_classic_cooldown_prevents_second_request(self):
        im=Image.new('RGB',(32,32),'white');ImageDraw.Draw(im).rectangle((6,6,25,25),fill='black')
        buf=io.BytesIO();im.save(buf,format='PNG');g=Generator();cfg=Settings()
        with patch('sc4studio.online.request',return_value=(buf.getvalue(),{})) as call:
            g.generate_raw(cfg,'house','menu',None,None)
            self.assertGreater(g.cooldown(cfg),0)
            with self.assertRaisesRegex(RuntimeError,'45 seconds'):g.generate_raw(cfg,'house','menu',None,None)
            self.assertEqual(call.call_count,1)
    def test_network_timeout(self):
        import urllib.error
        with patch('sc4studio.online.urllib.request.build_opener') as opener:
            opener.return_value.open.side_effect=urllib.error.URLError('secret-url')
            with self.assertRaisesRegex(RuntimeError,'unavailable') as cm:request('https://example.com/private')
            self.assertNotIn('secret-url',str(cm.exception))

    def test_classic_first_request_after_boot(self):
        im=Image.new('RGB',(32,32),'white');ImageDraw.Draw(im).rectangle((6,6,25,25),fill='black')
        buf=io.BytesIO();im.save(buf,format='PNG')
        with patch('sc4studio.online.time.monotonic',return_value=1), patch('sc4studio.online.request',return_value=(buf.getvalue(),{})) as call:
            g=Generator();g.generate_raw(Settings(),'house','menu',None,None)
            self.assertEqual(call.call_count,1);self.assertGreater(g.cooldown(Settings()),0)
