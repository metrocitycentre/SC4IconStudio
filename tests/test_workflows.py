import os,sys,unittest,tempfile,threading,time,json,base64
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from PIL import Image,ImageDraw
from PySide6.QtWidgets import QApplication
from sc4studio.tracing import trace_image,load_image
from sc4studio.engine import render_sprite
from sc4studio.reporting import attachment,valid_email,redact,ReportClient
from sc4studio.services import Settings
from sc4studio.drawing import drawing_sprite
from sc4studio.online import Generator,svg_sprite,Cache,validate_endpoint

class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def test_import_trace_and_render(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'shape.png';im=Image.new('RGBA',(120,120));ImageDraw.Draw(im).rectangle((30,20,90,100),fill='white');im.save(p)
            sprite,colours=trace_image(load_image(p))
            self.assertEqual(len(sprite),3872);self.assertEqual(len(colours),44*44*4)
            self.assertEqual(render_sprite(1,2,sprite).size,(176,44))
            self.assertEqual(render_sprite(1,2,sprite,colours).mode,'RGBA')
    def test_invalid_image_and_drawing(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.png';p.write_bytes(b'not an image')
            with self.assertRaises(Exception):load_image(p)
        self.assertEqual(len(drawing_sprite('C 50 50 20')),3872)
        with self.assertRaises(ValueError):drawing_sprite('C 500 50 20')
    def test_report_validation(self):
        self.assertTrue(valid_email('test@example.com'));self.assertFalse(valid_email('bad'))
        self.assertNotIn('abcdef',redact('token=abcdef'))
        self.assertEqual(attachment('log.txt',b'token=abcdef')['type'],'text/plain')
        with self.assertRaises(ValueError):attachment('bad.exe',b'abc')
        with self.assertRaises(ValueError):ReportClient('http://example.com')
    def test_settings_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            previous=os.environ.get('SC4_STUDIO_HOME');os.environ['SC4_STUDIO_HOME']=d
            try:
                Settings(output=d,provider="custom",endpoint="https://example.com/generate").save()
                self.assertEqual(Settings.load().output,d);self.assertEqual(Settings.load().provider,"custom")
            finally:
                if previous is None:os.environ.pop('SC4_STUDIO_HOME',None)
                else:os.environ['SC4_STUDIO_HOME']=previous
    def test_svg_safety_and_cache(self):
        svg=b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M4 4h16v16H4z"/></svg>'
        self.assertEqual(len(svg_sprite(svg)),3872)
        for bad in (b'<!DOCTYPE svg><svg/>',b'<svg><script>bad</script></svg>',
                    b'<svg><image href="https://example.com/x"/></svg>',
                    b'<svg><path fill="red" d="M0 0"/></svg>'):
            with self.assertRaises(ValueError):svg_sprite(bad)
        with tempfile.TemporaryDirectory() as d:
            cache=Cache(Path(d)/'cache.db');cache.put('test',svg,60)
            self.assertEqual(cache.get('test'),svg)
            cache.put('expired',b'x',-1);self.assertIsNone(cache.get('expired'))
    def test_endpoint_validation(self):
        for url in ('http://example.com','https://user:pass@example.com','https://example.com/?key=x'):
            with self.assertRaises(ValueError):validate_endpoint(url)
        self.assertEqual(validate_endpoint('http://127.0.0.1:8080/generate'),'http://127.0.0.1:8080/generate')
