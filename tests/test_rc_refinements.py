import os,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
os.environ.setdefault('SC4_OFFLINE_TEST','1')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from PySide6.QtWidgets import QApplication
from sc4studio.online import svg_sprite
from sc4studio.window import StudioWindow
from sc4studio.engine import palette

class SvgTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def test_documents_fragments_and_inline_paint(self):
        for svg in (
            b'<path d="M4 4h16v16H4z"/><circle cx="12" cy="12" r="3"/>',
            b'<?xml version="1.0"?><svg width="24" height="24"><path style="fill:currentColor" d="M4 4h16v16H4z"/></svg>',
            b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><g transform="translate(2 2)"><path fill="none" stroke="currentColor" stroke-width="2" d="M4 4h12v12H4z"/></g></svg>',
            b'<svg viewBox="0 0 24 24"><defs><clipPath id="c"><rect width="18" height="18"/></clipPath></defs><rect width="24" height="24" clip-path="url(#c)"/></svg>',
        ):
            with self.subTest(svg=svg):self.assertEqual(len(svg_sprite(svg)),3872)
    def test_reject_external_and_executable_content(self):
        for svg in (b'<!DOCTYPE svg><svg/>',b'<svg><script>alert(1)</script></svg>',
                    b'<svg><use href="https://example.com/a"/></svg>',
                    b'<svg><rect style="fill:url(https://example.com)"/></svg>'):
            with self.subTest(svg=svg),self.assertRaises(ValueError):svg_sprite(svg)

class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{'SC4_STUDIO_HOME':self.tmp.name});self.env.start()
        self.w=StudioWindow();self.w.show();self.app.processEvents()
    def tearDown(self):self.w.close();self.app.processEvents();self.env.stop();self.tmp.cleanup()
    def wait(self,fn):
        end=time.monotonic()+8
        while not fn() and time.monotonic()<end:self.app.processEvents();time.sleep(.01)
        self.assertTrue(fn())
    def test_online_thumbnail_loading_and_page_switch(self):
        w=self.w;w.search.setText('no-built-in-match')
        w.online_results=['mdi:home','mdi:tree'];w.online_meta={x:{'license':'Apache-2.0'} for x in w.online_results}
        sprite=svg_sprite(b'<svg viewBox="0 0 24 24"><path d="M4 4h16v16H4z"/></svg>')
        with patch.object(w.iconify,'icon',return_value=sprite) as fetch:
            w.refresh(True);self.wait(lambda:len(w.online_images)==2 and not w.pending)
            self.assertEqual(fetch.call_count,2)
            self.assertFalse(w.tiles[0].icon().isNull())
            w.select_tile(0);self.assertIsNotNone(w.current_image)
            w.palette_search.restore('Zoning Industrial')
            self.assertEqual(w.online_selected,'mdi:home');self.assertIsNotNone(w.current_image)
    def test_cooldown_clears_without_refresh(self):
        w=self.w;w.generator.last_classic=time.monotonic()-44.5
        w.update_generate_state();self.assertEqual(w.status.property('level'),'warning')
        self.assertEqual(w.status.text.text(),'Please wait before generating a new image.')
        w.generator.last_classic=time.monotonic()-46;w.update_generate_state()
        self.assertEqual(w.status.property('level'),'success')
