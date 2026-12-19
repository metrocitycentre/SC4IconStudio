import os,sys,unittest
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from sc4studio.dialogs import EggWindow,about

class BrandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def test_icon_sizes_and_alpha(self):
        with Image.open(ROOT/'assets/theme/mcc-studio.ico') as im:
            self.assertEqual(im.ico.sizes(),{(n,n) for n in (16,24,32,48,64,128,256)})
        with Image.open(ROOT/'assets/theme/mcc-studio-master.png') as im:
            self.assertEqual(im.size,(1024,1024));self.assertEqual(im.getpixel((0,0))[3],0)
    def test_egg_image_and_dismissal(self):
        d=about(None);self.assertTrue(d.egg_trigger.isFlat())
        for path in (ROOT/'assets/easter-egg').glob('*.webp'):
            self.assertFalse(QPixmap(str(path)).isNull(),str(path))
        egg=EggWindow(d);self.assertFalse(egg.pix.isNull())
        egg.show();self.app.processEvents()
        QTest.mouseClick(egg,Qt.MouseButton.LeftButton)
        self.assertFalse(egg.isVisible());d.close()
