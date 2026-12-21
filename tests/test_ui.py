"""Integrated Qt regression checks for the release candidate."""
import os,sys,time,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
os.environ.setdefault('SC4_OFFLINE_TEST','1')
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from PySide6.QtCore import Qt,QPoint
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from PIL import Image,ImageDraw
from sc4studio.window import StudioWindow
from sc4studio.engine import CATALOG,render
from sc4studio.categories import CATEGORIES,palette_for
from sc4studio.services import Settings
from sc4studio.dialogs import EggWindow

class UITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{'SC4_STUDIO_HOME':self.tmp.name});self.env.start()
        self.w=StudioWindow();self.w.show();self.app.processEvents()
    def tearDown(self):
        self.w.close();self.app.processEvents();self.env.stop();self.tmp.cleanup()
    def wait(self,condition,timeout=5):
        end=time.monotonic()+timeout
        while not condition() and time.monotonic()<end:self.app.processEvents();time.sleep(.01)
        self.assertTrue(condition())
    def test_initial_and_pagination(self):
        w=self.w
        self.assertEqual(w.palette_search.value(),(0,0));self.assertIsNone(w.current_image)
        self.assertEqual(len(w.results),len(CATALOG['names']))
        self.assertEqual(sum(not b.isHidden() for b in w.tiles),25)
        w.turn(1);self.assertEqual(w.page_index,1)
        w.search.setText('office building');self.assertEqual(w.page_index,0)
        self.assertIn(CATALOG['names'].index('Office building'),w.results)
        w.search.clear();self.assertEqual(len(w.results),len(CATALOG['names']))
    def test_zoning_default_and_legacy_palettes(self):
        from sc4studio.engine import palette
        w=self.w
        self.assertEqual([c.name for c in CATEGORIES].count('Zoning'),1)
        self.assertEqual([palette(1,i) for i in range(3)],[1,5,6])
        for old in ('Zoning Residential','Zoning Commercial','Zoning Industrial'):
            w.palette_search.restore(old,'Low Wealth')
            m,s=w.palette_search.palette()
            self.assertEqual(palette(m,s),1)
            w.select_tile(0)
            self.assertEqual(w.current_image.tobytes(),render(m,s,w.icon).tobytes())
        self.assertEqual(Settings.load().selected_menu,'Zoning')
    def test_all_categories_have_valid_palettes(self):
        for i,c in enumerate(CATEGORIES):
            for j,_ in enumerate(c.submenus):
                m,s=palette_for(i,j);self.assertTrue(0<=m<len(CATALOG['menus']))
                self.assertTrue(0<=s<len(CATALOG['menus'][m]['submenus']))
    def test_preview_interactions(self):
        w=self.w;w.palette_search.restore('Civic','Police');w.select_tile(0)
        from PySide6.QtCore import QEvent,QPointF
        from PySide6.QtGui import QMouseEvent
        game=w.game;self.app.processEvents();point=game.icon_rect().center()
        def send(kind,button,buttons):
            event=QMouseEvent(kind,point,QPointF(game.mapToGlobal(point.toPoint())),button,buttons,Qt.KeyboardModifier.NoModifier)
            self.app.sendEvent(game,event)
        send(QEvent.Type.MouseMove,Qt.MouseButton.NoButton,Qt.MouseButton.NoButton)
        self.assertEqual(game.state(),3)
        send(QEvent.Type.MouseButtonPress,Qt.MouseButton.LeftButton,Qt.MouseButton.LeftButton)
        self.assertEqual(game.state(),2)
        send(QEvent.Type.MouseButtonRelease,Qt.MouseButton.LeftButton,Qt.MouseButton.NoButton)
        self.assertEqual(game.state(),3)
        self.assertIsNotNone(game.image)
        self.assertFalse(game.grab().isNull())
    def test_palette_change_preserves_selected_artwork(self):
        w=self.w;w.select_tile(0);selected=w.icon;before=w.current_image.tobytes()
        w.palette_search.restore('Civic')
        self.assertEqual(w.icon,selected);self.assertNotEqual(w.current_image.tobytes(),before)
        w.tabs.setCurrentIndex(1);w.palette_import.restore('Zoning Industrial')
        self.assertEqual(w.palette_import.palette(),(1,0))
        w.tabs.setCurrentIndex(3);w.palette_generate.restore('Zoning Commercial')
        self.assertEqual(w.palette_generate.palette(),(1,0))
    def test_click_help(self):
        from sc4studio.presentation import Help
        h=self.w.findChild(Help);QTest.mouseClick(h,Qt.MouseButton.LeftButton)
        self.app.processEvents();self.assertTrue(h.popup and h.popup.isVisible())
        QTest.keyClick(h.popup,Qt.Key.Key_Escape);self.app.processEvents()
        self.assertIsNone(h.popup)
    def test_import_export(self):
        w=self.w;w.tabs.setCurrentIndex(1);w.palette_import.restore('Zoning Industrial','Low Wealth')
        path=Path(self.tmp.name)/'shape.png';im=Image.new('RGBA',(100,100));ImageDraw.Draw(im).rectangle((20,20,80,80),fill='white');im.save(path)
        w.ipath.setText(str(path));w.import_file();self.wait(lambda:w.imported_image is not None)
        w.trace_import();self.wait(lambda:w.traced is not None)
        self.assertIsNotNone(w.current_image);w.keep.setChecked(True)
        w.settings.output=self.tmp.name;w.save_png()
        out=list(Path(self.tmp.name).glob('*.png'));self.assertEqual(len(out),2)
        with Image.open(next(p for p in out if p!=path)) as exported:self.assertEqual(exported.size,(176,44))
        w.delete_import();self.assertIsNone(w.current_image)
    def test_single_generated_image_modes(self):
        w=self.w;w.tabs.setCurrentIndex(3);w.palette_generate.restore('Civic')
        im=Image.new('RGB',(80,80),'white');ImageDraw.Draw(im).rectangle((15,10,60,65),fill='red')
        w.provider_ready=True;w.prompt.setText('house');w.update_generate_state()
        with patch.object(w.generator,'generate_raw',return_value=[im]) as generate:
            w.generate_icon();self.wait(lambda:w.generated is not None and not w.generating)
            self.assertEqual(generate.call_count,1)
            w.generator.last_request=time.monotonic();w.update_generate_state()
            original=w.generated_original.tobytes()
            QTest.mouseClick(w.gen_original,Qt.MouseButton.LeftButton);self.assertTrue(w.generated_colour_mode)
            QTest.mouseClick(w.gen_trace,Qt.MouseButton.LeftButton);self.assertFalse(w.generated_colour_mode)
            self.assertEqual(w.generated_original.tobytes(),original)
            self.assertIsNotNone(w.current_image)
            self.assertFalse(w.generate_button.isEnabled())
    def test_dialogs_and_egg(self):
        for name in ('Settings','About','Report a Problem'):
            d=self.w.make_dialog(name);d.show();self.app.processEvents()
            if name=='About':
                egg=EggWindow(d);egg.show();self.app.processEvents()
                QTest.mouseClick(egg,Qt.MouseButton.LeftButton);self.assertFalse(egg.isVisible())
            if name=='Report a Problem':
                d.fields['Title *'].setText('Test');d.fields['Description *'].setPlainText('Description')
                d.fields['Email *'].setText('test@example.com');d.stage(1);d.stage(2);self.assertFalse(d.next.isEnabled())
            d.close()
    def test_status_priority(self):
        s=self.w.status;s.message('Failure','error',.1);s.message('Success')
        self.assertEqual(s.notice[1],'error')
        time.sleep(.12);s.refresh();self.assertIsNone(s.notice)
    def test_online_preference_persistence(self):
        w=self.w;w.iconify_state='Available';w.update_online_indicator();w.online_toggle.setChecked(False)
        self.assertFalse(Settings.load().include_online)
        w.iconify_state='Unavailable';w.update_online_indicator();self.assertTrue(w.online_toggle.isEnabled())
        w.iconify_state='Available';w.update_online_indicator();self.assertTrue(w.online_toggle.isEnabled())
    def test_stale_search_ignored(self):
        w=self.w;w.iconify_state='Available';w.settings.include_online=True
        callbacks=[]
        with patch.object(w,'task',side_effect=lambda fn,success,**kw:callbacks.append(success) or None):
            w.search.setText('house');w.search_online()
            w.search.setText('tree');w.search_online()
            callbacks[0]([('test:house',{'license':'MIT'})])
            self.assertNotIn('test:house',w.online_results)
            callbacks[1]([('test:tree',{'license':'MIT'})])
            self.assertIn('test:tree',w.online_results)
