"""Headless checks for the interactive Phase B prototype."""
import os,sys,unittest
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
os.environ.setdefault('SC4_OFFLINE_TEST','1')
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from PySide6.QtWidgets import QApplication
from sc4studio.window import StudioWindow
from sc4studio.engine import CATALOG,render

class PrototypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])
    def setUp(self):
        self.win=StudioWindow()
        self.win.resize(1536,1024);self.win.show();self.app.processEvents()
    def tearDown(self):
        self.win.close();self.win.deleteLater();self.app.processEvents()
    def test_pagination_and_search(self):
        w=self.win
        w.all.setChecked(True)
        self.assertEqual(len(w.results),len(CATALOG['names']))
        self.assertEqual(sum(not b.isHidden() for b in w.tiles),15)
        w.turn(1)
        self.assertEqual(w.page_index,1)
        w.search.setText('mountain')
        self.assertEqual(w.page_index,0)
        self.assertTrue(w.results)
        self.assertTrue(all('mountain' in CATALOG['names'][i].casefold() for i in w.results))
        w.search_clear()
        self.assertEqual(len(w.results),len(CATALOG['names']))
    def test_palette_controls_remain_enabled(self):
        w=self.win
        w.all.setChecked(True);w.main.setCurrentIndex(1)
        self.assertTrue(w.main.isEnabled());self.assertTrue(w.subbox.isEnabled())
        w.subbox.setCurrentIndex(1)
        self.assertEqual(w.sub,0)
        self.assertIsNotNone(w.preview.image)
        self.assertEqual((w.preview.image.width(),w.preview.image.height()),render(1,0,w.icon).size)
    def test_tabs_and_selection(self):
        w=self.win
        w.all.setChecked(True);w.select_tile(2)
        self.assertEqual(w.icon,w.results[2])
        for tab in (1,2,0):
            w.switch(tab);self.app.processEvents()
            self.assertEqual(w.page,tab)
            self.assertTrue(w.tabs[tab].selected)
        self.assertIsNotNone(w.preview.image)
    def test_dialog_previews(self):
        for name in ('Settings','About','Report a Problem'):
            d=self.win.make_dialog(name);d.show();self.app.processEvents()
            self.assertTrue(d.isVisible())
            if name=='Report a Problem':
                d.fields["Title *"].setText("Test");d.fields["Description *"].setPlainText("Test description");d.fields["Email *"].setText("test@example.com");d.stage(1);d.stage(2);self.assertFalse(d.next.isEnabled());d.stage(1);d.stage(0)
            d.close()
    def test_six_original_egg_images_preserved(self):
        from PIL import Image
        paths=sorted((ROOT/'assets/easter-egg').glob('*.webp'))
        self.assertEqual(len(paths),6)
        for p in paths:
            with Image.open(p) as im:self.assertGreater(im.width,0)

if __name__=='__main__':unittest.main()
