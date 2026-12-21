import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ.setdefault('SC4_OFFLINE_TEST', '1')
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QSpinBox, QStyle, QStyleOptionSpinBox
from sc4studio.dialogs import settings
from sc4studio.window import StudioWindow


class SettingsAppearanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_background_and_timeout_buttons(self):
        parent = StudioWindow()
        dialog = settings(parent)
        dialog.show()
        self.app.processEvents()
        try:
            body = dialog.findChild(type(dialog.body), 'metroDialogBody')
            footer = dialog.findChild(type(dialog.body), 'metroDialogFooter')
            self.assertIsNotNone(body)
            self.assertIsNotNone(footer)
            colour = footer.grab().toImage().pixelColor(2, 2).name()
            self.assertEqual(colour, '#06152b')
            scroll = body.parentWidget().parentWidget()
            self.assertEqual(scroll.grab().toImage().pixelColor(2, 2).name(), colour)
            spin = dialog.findChild(QSpinBox, 'generationTimeout')
            spin.setValue(90)
            option = QStyleOptionSpinBox()
            spin.initStyleOption(option)
            for control, expected in ((QStyle.SubControl.SC_SpinBoxUp, 91),
                                      (QStyle.SubControl.SC_SpinBoxDown, 90)):
                rect = spin.style().subControlRect(QStyle.ComplexControl.CC_SpinBox,
                                                   option, control, spin)
                self.assertFalse(rect.isEmpty())
                QTest.mouseClick(spin, Qt.MouseButton.LeftButton, pos=rect.center())
                self.assertEqual(spin.value(), expected)
        finally:
            dialog.close()
            parent.close()
