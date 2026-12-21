import os,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
os.environ.setdefault('SC4_OFFLINE_TEST','1')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from PySide6.QtWidgets import QApplication
from sc4studio.online import svg_sprite
from sc4studio.discovery import ArtworkState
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
        end=time.monotonic()+20
        while not fn() and time.monotonic()<end:self.app.processEvents();time.sleep(.01)
        self.assertTrue(fn())
    def test_exact_svg_regressions(self):
        root=Path(__file__).parent/'fixtures/iconify'
        for name in ('arcticons-whph','iconoven-whale-sharp','iconaut-whale-duo','iconaut-whale-duotone'):
            with self.subTest(name=name):
                sprite=svg_sprite((root/(name+'.svg')).read_bytes())
                self.assertEqual(len(sprite),3872)
                self.assertTrue(any(sprite[::2]))
    def test_online_thumbnail_filter_and_refill(self):
        w=self.w;w.settings.include_online=True;w.iconify_state='Available'
        w.search.setText('not-a-built-in-match');w.search_timer.stop()
        ids=['test:bad','test:failed']+[f'test:good-{i}' for i in range(30)]
        sprite=svg_sprite(b'<svg viewBox="0 0 24 24"><path d="M4 4h16v16H4z"/></svg>')
        def fetch(ident,token):
            if ident=='test:bad':raise ValueError('unsupported fixture')
            if ident=='test:failed':raise RuntimeError('network interruption')
            return sprite
        with patch.object(w.iconify,'icon',side_effect=fetch) as call:
            w.online_results=ids;w.online_meta={i:{'license':'MIT'} for i in ids}
            w.artwork_states={i:ArtworkState.PENDING for i in ids}
            w.refresh(True);self.wait(lambda:len(w.results)>=26)
            self.assertNotIn(ids[0],w.results);self.assertNotIn(ids[1],w.results)
            self.assertEqual(w.results[0],ids[2]);self.assertFalse(w.tiles[0].icon().isNull())
            w.select_tile(0);self.assertIsNotNone(w.current_image)
            w.turn(1);self.wait(lambda:len(w.results)==30)
            self.assertEqual(w.page_index,1);self.assertFalse(w.tiles[0].icon().isNull())
            self.assertLessEqual(call.call_count,len(ids))
            w.palette_search.restore('Zoning')
            self.assertEqual(w.online_selected,ids[2]);self.assertIsNotNone(w.current_image)
    def test_stable_search_geometry(self):
        w=self.w;w.settings.include_online=False
        from sc4studio.engine import CATALOG
        geometries=[]
        for count in (1,5,25,26):
            with patch.object(w,'available',return_value=range(count)):
                w.refresh(True);self.app.processEvents()
                geometries.append(tuple((v.mapTo(w,v.rect().topLeft()).x(),v.mapTo(w,v.rect().topLeft()).y(),v.width(),v.height()) for v in
                    (w.search,w.count,w.tiles[0],w.preview,w.game)))
                self.assertEqual(sum(not b.isHidden() for b in w.tiles),min(count,25))
        self.assertTrue(all(g==geometries[0] for g in geometries))
    def test_draw_and_navigation_foundation(self):
        w=self.w;self.assertEqual(w.tabs.bar.count(),4)
        w.tabs.setCurrentIndex(2);self.app.processEvents()
        self.assertIsNotNone(w.draw_workspace.document.scene)
        self.assertTrue(w.draw_workspace.view.grid)
    def test_cooldown_clears_without_refresh(self):
        w=self.w;w.generator.last_classic=time.monotonic()-44.5
        w.update_generate_state();self.assertEqual(w.status.property('level'),'warning')
        self.assertEqual(w.status.text.text(),'Please wait before generating a new image.')
        w.generator.last_classic=time.monotonic()-46;w.update_generate_state()
        self.assertEqual(w.status.property('level'),'success')
