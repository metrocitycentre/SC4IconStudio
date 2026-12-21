import os, sys, unittest
from pathlib import Path
from unittest.mock import patch
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from PySide6.QtCore import Qt,QRectF,QSettings
from PySide6.QtGui import QPainterPath
from PySide6.QtWidgets import QApplication,QMessageBox
from sc4studio.draw_workspace import DrawingWorkspace,TOOLS
from sc4studio.draw_model import record

class ToolbarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def setUp(self):
        self.w=DrawingWorkspace();self.w.resize(1000,500);self.w.show();self.app.processEvents()
    def tearDown(self):
        self.w.close();self.w.deleteLater();self.app.processEvents()
    def add_shape(self):
        p=QPainterPath();p.addRect(QRectF(70,70,100,100))
        self.w.document.add(record(p,'Rectangle'));self.app.processEvents()
    def test_tools_and_tooltips(self):
        for name in TOOLS:
            b=self.w.tool_buttons[name];b.click()
            self.assertEqual(self.w.view.tool,name)
            self.assertEqual(sum(x.isChecked() for x in self.w.tool_buttons.values()),1)
            self.assertTrue(b.toolTip());self.assertFalse(b.icon().isNull())
        for b in self.w.commands.values():self.assertTrue(b.toolTip())
        self.w.view.set_tool('Select');self.assertTrue(self.w.tool_buttons['Select'].isChecked())
    def test_actions_options_and_clear(self):
        self.assertFalse(self.w.commands['Undo'].isEnabled())
        self.add_shape();self.assertTrue(self.w.commands['Undo'].isEnabled())
        self.w.commands['Undo'].click();self.assertTrue(self.w.commands['Redo'].isEnabled())
        self.w.commands['Redo'].click()
        for box in (self.w.grid,self.w.snap,self.w.guide,self.w.actual,self.w.colour):
            old=box.isChecked();box.click();self.assertNotEqual(old,box.isChecked());box.click()
        zoom=self.w.view.zoom;self.w.commands['Zoom In'].click();self.assertGreater(self.w.view.zoom,zoom)
        self.w.commands['Zoom Out'].click();self.w.commands['Fit Canvas'].click()
        self.w.commands['Fit Icon'].click()
        with patch.object(QMessageBox,'question',return_value=QMessageBox.StandardButton.Yes):
            self.w.commands['Clear'].click()
        self.assertFalse(self.w.document.data['objects'])
        self.w.commands['Undo'].click();self.assertTrue(self.w.document.data['objects'])
    def test_selection_properties_and_layers(self):
        self.add_shape()
        self.assertEqual(len(self.w.list.selectedItems()),1)
        self.w.name.setText('Renamed');self.w.name.editingFinished.emit()
        self.assertEqual(self.w.document.data['objects'][0]['name'],'Renamed')
        self.w.object_buttons['Copy'].click();self.assertEqual(self.w.list.count(),2)
        self.w.object_buttons['Front'].click()
        self.w.object_buttons['Lock'].click()
        self.assertTrue(any(r['locked'] for r in self.w.document.data['objects']))
        self.w.object_buttons['Lock'].click()
        self.assertFalse(any(r['locked'] for r in self.w.document.data['objects']))
    def test_responsive_splitter_does_not_edit_document(self):
        self.add_shape();before=repr(self.w.document.data)
        for width in (1100,800,650,1000):
            self.w.resize(width,500);self.app.processEvents()
            self.assertTrue(all(x>0 for x in self.w.splitter.sizes()))
            for group in self.w.toolbar.groups:self.assertTrue(group.isVisible())
        self.w.splitter.setSizes([450,180,230])
        self.assertEqual(before,repr(self.w.document.data))
    def test_options_wrap_without_changing_document(self):
        self.add_shape();before=repr(self.w.document.data)
        self.w.resize(650,500);self.app.processEvents()
        self.w.actual.setChecked(True)
        self.app.processEvents();self.app.processEvents()
        self.assertTrue(self.w.actual_image.isVisible())
        for group in self.w.toolbar.groups:
            self.assertLessEqual(group.width(),self.w.toolbar.width())
        self.w.actual.setChecked(False);self.app.processEvents()
        self.assertFalse(self.w.actual_image.isVisible())
        self.assertEqual(before,repr(self.w.document.data))
    def test_layer_commands_enable_only_when_applicable(self):
        self.add_shape()
        self.assertFalse(self.w.object_buttons['Front'].isEnabled())
        self.assertFalse(self.w.object_buttons['Back'].isEnabled())
        self.w.object_buttons['Copy'].click()
        self.assertTrue(self.w.object_buttons['Back'].isEnabled())
        self.assertFalse(self.w.object_buttons['Forward'].isEnabled())
        self.w.object_buttons['Back'].click()
        self.assertTrue(self.w.object_buttons['Front'].isEnabled())
        self.assertFalse(self.w.object_buttons['Backward'].isEnabled())
