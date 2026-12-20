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
from sc4studio.ollama import Ollama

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
                Settings(output=d,ai_enabled=False).save()
                self.assertEqual(Settings.load().output,d);self.assertFalse(Settings.load().ai_enabled)
            finally:
                if previous is None:os.environ.pop('SC4_STUDIO_HOME',None)
                else:os.environ['SC4_STUDIO_HOME']=previous
    def test_ollama_unavailable(self):
        from sc4studio.services import Task
        task=Task(lambda t:None)
        o=Ollama()
        o.request=lambda *a,**k: (_ for _ in ()).throw(RuntimeError('offline'))
        with self.assertRaises(RuntimeError):o.ensure('llama3.2:3b',task,start=False)
