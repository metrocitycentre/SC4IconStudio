import copy, os, sys, tempfile, unittest
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
os.environ.setdefault('SC4_OFFLINE_TEST','1')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from PIL import Image,ImageDraw
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainterPath
from sc4studio.engine import render,render_sprite
from sc4studio.online import alpha_sprite,processed_artwork
from sc4studio.tracing import trace_image
from sc4studio.draw_model import record,DrawingDocument
from sc4studio.draw_adapter import fit_icon
from sc4studio.services import Settings

class TemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def test_square_states_palette_alpha_and_colour(self):
        sprite=bytearray(3872);sprite[(22*44+22)*2]=255
        im=render_sprite(0,0,bytes(sprite),template='square')
        self.assertEqual(im.size,(176,44))
        self.assertEqual(im.getpixel((66,22))[:3],(199,205,221))
        self.assertEqual(im.getpixel((154,22))[:3],(255,255,255))
        self.assertEqual(im.getpixel((0,0))[3],0)
        self.assertNotEqual(im.crop((44,0,88,44)).tobytes(),im.crop((132,0,176,44)).tobytes())
        self.assertNotEqual(im.tobytes(),render_sprite(4,0,bytes(sprite),template='square').tobytes())
        self.assertNotEqual(im.tobytes(),render_sprite(0,0,bytes(sprite),template='circle').tobytes())
    def test_source_variants_keep_square_corners_and_colours(self):
        im=Image.new('RGBA',(100,100),(120,20,60,255))
        circle=alpha_sprite(im.getchannel('A'));square=alpha_sprite(im.getchannel('A'),True)
        corner=(8*44+8)*2
        self.assertEqual(circle[corner],0);self.assertGreater(square[corner],0)
        ImageDraw.Draw(im).rectangle((0,0,99,99),fill=(120,20,60,0))
        ImageDraw.Draw(im).rectangle((5,5,94,94),fill=(120,20,60,255))
        for process in (trace_image,processed_artwork):
            a,c=process(im);b,d=process(im,square=True)
            self.assertEqual(len(a),len(b));self.assertEqual(len(c),len(d))
            self.assertGreater(sum(d[3::4]),sum(c[3::4]))
    def test_fit_icon_square_and_document_roundtrip(self):
        doc=DrawingDocument();p=QPainterPath();p.addRect(QRectF(80,80,80,80))
        doc.add(record(p));fit_icon(doc,True)
        bounds=doc.items[doc.selected()[0]].sceneBoundingRect()
        self.assertAlmostEqual(bounds.width(),250,delta=1)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'test.sc4draw';doc.save(path);before=copy.deepcopy(doc.data)
            doc.reset(doc.empty());doc.open(path);self.assertEqual(before,doc.data)
    def test_switch_all_tabs_without_mutating_document(self):
        from sc4studio.window import StudioWindow
        w=StudioWindow();w.start_ai=lambda:None
        p=QPainterPath();p.addRect(QRectF(70,70,120,120))
        w.draw_workspace.document.add(record(p))
        before=copy.deepcopy(w.draw_workspace.document.data)
        im=Image.new('RGBA',(80,80));ImageDraw.Draw(im).rectangle((10,10,70,70),fill='red')
        w.traced,w.colours=trace_image(im);w.import_square=trace_image(im,True)
        w.generated,w.generated_colours=processed_artwork(im)
        w.generated_square=processed_artwork(im,True)
        w.icon=0;w.online_selected=None
        original=[]
        for tab in range(4):
            w.tabs.setCurrentIndex(tab);w.refresh_preview()
            original.append(w.current_image.tobytes())
        cfg=copy.copy(w.settings);cfg.icon_template='square';self.assertTrue(w.apply_settings(cfg))
        self.assertTrue(w.draw_workspace.view.square)
        for tab in range(4):
            w.tabs.setCurrentIndex(tab);w.refresh_preview()
            self.assertIsNotNone(w.current_image)
            self.assertNotEqual(original[tab],w.current_image.tobytes())
        cfg=copy.copy(w.settings);cfg.icon_template='circle';w.apply_settings(cfg)
        self.assertFalse(w.draw_workspace.view.square)
        self.assertEqual(before,w.draw_workspace.document.data)
        for tab in range(4):
            w.tabs.setCurrentIndex(tab);w.refresh_preview()
            self.assertEqual(original[tab],w.current_image.tobytes())
        w.draw_workspace.document.history.setClean();w.close()
    def test_settings_persist_and_legacy_defaults(self):
        with tempfile.TemporaryDirectory() as folder:
            old=os.environ.get('SC4_STUDIO_HOME');os.environ['SC4_STUDIO_HOME']=folder
            try:
                self.assertEqual(Settings.load().icon_template,'circle')
                Settings(icon_template='square').save()
                self.assertEqual(Settings.load().icon_template,'square')
                (Path(folder)/'settings.json').write_text('{"output":"test"}')
                self.assertEqual(Settings.load().icon_template,'circle')
            finally:
                if old is None:os.environ.pop('SC4_STUDIO_HOME',None)
                else:os.environ['SC4_STUDIO_HOME']=old
