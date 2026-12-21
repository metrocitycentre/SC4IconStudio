import os,sys,tempfile,unittest
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
os.environ.setdefault('SC4_OFFLINE_TEST','1')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from PySide6.QtCore import Qt,QPointF,QRectF,QEvent,QSignalBlocker
from PySide6.QtGui import QPainterPath,QMouseEvent
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from PIL import Image,ImageDraw
from sc4studio.draw_model import DrawingDocument,record,validate
from sc4studio.draw_canvas import DrawingView
from sc4studio.draw_adapter import render_drawing,fit_icon,import_svg,import_png
from sc4studio.engine import render_sprite

class DrawingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.doc=DrawingDocument();self.view=DrawingView(self.doc);self.view.resize(500,400)
        self.view.show();self.app.processEvents();self.view.fit_canvas()
    def tearDown(self):self.view.close();self.tmp.cleanup()
    def event(self,kind,point,button,buttons,mods=Qt.KeyboardModifier.NoModifier):
        p=QPointF(self.view.mapFromScene(QPointF(*point)))
        e=QMouseEvent(kind,p,p,button,buttons,mods)
        QApplication.sendEvent(self.view.viewport(),e);self.app.processEvents()
    def press(self,p,mods=Qt.KeyboardModifier.NoModifier):
        self.event(QEvent.Type.MouseButtonPress,p,Qt.MouseButton.LeftButton,Qt.MouseButton.LeftButton,mods)
    def move(self,p,mods=Qt.KeyboardModifier.NoModifier):
        self.event(QEvent.Type.MouseMove,p,Qt.MouseButton.NoButton,Qt.MouseButton.LeftButton,mods)
    def release(self,p):
        self.event(QEvent.Type.MouseButtonRelease,p,Qt.MouseButton.LeftButton,Qt.MouseButton.NoButton)
    def draw(self,tool,a=(75,75),b=(165,165)):
        self.view.set_tool(tool);self.press(a);self.move(b);self.release(b)
    def test_tools_and_undo(self):
        for tool in ('Rectangle','Ellipse','Line','Pencil'):
            with self.subTest(tool=tool):
                before=len(self.doc.data['objects']);self.draw(tool)
                self.assertEqual(len(self.doc.data['objects']),before+1)
                self.doc.history.undo();self.assertEqual(len(self.doc.data['objects']),before)
                self.doc.history.redo();self.assertEqual(len(self.doc.data['objects']),before+1)
        for tool in ('Polygon','Pen'):
            self.view.set_tool(tool)
            for p in [(70,70),(150,70),(120,150)]:
                self.press(p)
                if tool=='Pen':self.move((p[0]+8,p[1]+4))
                self.release(p)
            self.view.complete(tool=='Polygon')
        self.assertEqual(len(self.doc.data['objects']),6)
        self.assertTrue(any(c[0]=='C' for c in self.doc.data['objects'][-1]['path']))
    def test_edit_layer_transform_and_render(self):
        self.draw('Rectangle');ident=self.doc.data['objects'][0]['id']
        self.doc.update([ident],{'fill':'#f02030','stroked':True,'stroke_width':4,'rotation':15})
        self.doc.duplicate();other=self.doc.selected()[0]
        self.doc.reorder(other,'back')
        self.doc.update([other],{'visible':False,'locked':True})
        self.assertFalse(self.doc.items[other].isVisible())
        self.doc.select([ident]);self.doc.delete();self.assertEqual(len(self.doc.items),1)
        self.doc.history.undo();self.assertEqual(len(self.doc.items),2)
        sprite,colours=render_drawing(self.doc)
        self.assertEqual(len(sprite),3872);self.assertEqual(len(colours),44*44*4)
        self.assertEqual(render_sprite(0,0,sprite).size,(176,44))
        self.assertNotEqual(render_sprite(0,0,sprite).tobytes(),render_sprite(0,0,sprite,colours).tobytes())
    def test_selection_movement_nodes_and_zoom(self):
        self.draw('Rectangle');self.draw('Ellipse',(100,100),(190,190))
        self.view.set_tool('Select');self.press((90,90));self.release((90,90))
        self.press((145,145),Qt.KeyboardModifier.ShiftModifier);self.release((145,145))
        self.assertEqual(len(self.doc.selected()),2)
        self.doc.select([self.doc.data['objects'][0]['id']])
        self.press((90,90));self.move((100,95));self.release((100,95))
        self.assertNotEqual(self.doc.data['objects'][0]['x'],0)
        before=self.doc.data['objects'][0]['path']
        self.view.set_tool('Nodes');handles=self.view.handles();self.assertTrue(handles)
        p=handles[0][0];self.press((p.x(),p.y()));self.move((p.x()+8,p.y()+8));self.release((p.x()+8,p.y()+8))
        self.assertNotEqual(before,self.doc.data['objects'][0]['path'])
        data=repr(self.doc.data);self.view.zoom_by(1.5);self.view.fit_canvas()
        self.view.grid=False;self.view.snap=True
        self.assertEqual(self.view.point(QPointF(15,31)),QPointF(16,32))
        self.assertEqual(data,repr(self.doc.data))
    def test_resize_rotate_and_shortcuts(self):
        self.draw('Rectangle');ident=self.doc.data['objects'][0]['id']
        self.view.set_tool('Select');self.doc.select([ident])
        handles=self.view.handles()
        p=handles[2][0];self.press((p.x(),p.y()));self.move((p.x()+15,p.y()+15));self.release((p.x()+15,p.y()+15))
        self.assertGreater(self.doc.data['objects'][0]['sx'],1)
        p=self.view.handles()[-1][0]
        self.press((p.x(),p.y()));self.move((p.x()+30,p.y()+8));self.release((p.x()+30,p.y()+8))
        self.assertNotEqual(self.doc.data['objects'][0]['rotation'],0)
        self.doc.history.undo();self.assertEqual(self.doc.data['objects'][0]['rotation'],0)
    def test_visibility_and_palette_render(self):
        self.draw('Rectangle');ident=self.doc.data['objects'][0]['id']
        sprite,_=render_drawing(self.doc)
        self.doc.update([ident],{'visible':False})
        with self.assertRaises(ValueError):render_drawing(self.doc)
        self.doc.history.undo()
        self.assertNotEqual(render_sprite(0,0,sprite).tobytes(),render_sprite(4,0,sprite).tobytes())
    def test_save_open_invalid_and_fit(self):
        self.draw('Ellipse');fit_icon(self.doc)
        p=Path(self.tmp.name)/'test.sc4draw';self.doc.save(p)
        data=repr(self.doc.data);self.doc.reset(self.doc.empty());self.doc.open(p)
        self.assertEqual(data,repr(self.doc.data));self.assertTrue(self.doc.history.isClean())
        p.write_text('{"version":99}')
        with self.assertRaises(ValueError):self.doc.open(p)
        self.assertEqual(data,repr(self.doc.data))
    def test_svg_png_and_unsafe(self):
        p=Path(self.tmp.name)/'test.svg'
        p.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"><g transform="translate(5 6)"><rect x="1" y="2" width="30" height="40" fill="#ff0000"/><path d="M 0 0 Q 10 20 30 30" fill="none" stroke="white"/></g></svg>')
        objs=import_svg(p);self.assertEqual(len(objs),2)
        self.doc.edit('Import',lambda d:d['objects'].extend(objs))
        p.write_text('<svg><script>alert(1)</script></svg>')
        with self.assertRaises(ValueError):import_svg(p)
        png=Path(self.tmp.name)/'ref.png';Image.new('RGBA',(20,20),'white').save(png)
        r=import_png(png)[0];self.assertTrue(r['locked']);self.assertIn('png',r)
        self.doc.add(r);self.assertIsNotNone(render_drawing(self.doc))
    def test_shared_workspace_preview(self):
        from sc4studio.window import StudioWindow
        w=StudioWindow();w.show();w.tabs.setCurrentIndex(2)
        p=QPainterPath();p.addEllipse(QRectF(70,70,110,110))
        w.draw_workspace.document.add(record(p,'Circle'))
        w.draw_changed();self.assertIsNotNone(w.current_image)
        w.palette_draw.restore('Civic');self.assertIsNotNone(w.current_image)
        w.settings.output=self.tmp.name;w.save_png()
        self.assertTrue(list(Path(self.tmp.name).glob('*.png')))
        w.draw_workspace.document.history.undo()
        w.draw_workspace.document.history.undo()
        w.draw_workspace.document.history.setClean();w.close()
