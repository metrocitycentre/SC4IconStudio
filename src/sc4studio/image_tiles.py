"""Reusable, aspect-preserving selectable image previews."""
from PySide6.QtCore import Qt,QRectF,Signal
from PySide6.QtGui import QPainter,QPen,QColor,QPixmap
from PySide6.QtWidgets import QPushButton
from .theme import EDGE,CYAN,MUTED,PANEL

class ImageTile(QPushButton):
    def __init__(self,placeholder,selectable=False):
        super().__init__(placeholder);self.pix=QPixmap();self.placeholder=placeholder
        self.setCheckable(selectable);self.setMinimumSize(100,68);self.setMaximumHeight(130)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    def setPixmap(self,pix):
        self.pix=pix;self.update()
    def setText(self,text):
        self.pix=QPixmap();super().setText(text);self.update()
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r=QRectF(self.rect()).adjusted(1,1,-1,-1)
        p.setPen(QPen(QColor(CYAN if self.isChecked() or self.hasFocus() else EDGE),2 if self.isChecked() else 1))
        p.setBrush(QColor(PANEL));p.drawRoundedRect(r,8,8)
        if not self.pix.isNull():
            area=r.adjusted(7,7,-7,-7);size=self.pix.size().scaled(area.size().toSize(),Qt.AspectRatioMode.KeepAspectRatio)
            target=QRectF(area.center().x()-size.width()/2,area.center().y()-size.height()/2,size.width(),size.height())
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform);p.drawPixmap(target,self.pix,QRectF(self.pix.rect()))
        else:
            p.setPen(QColor(MUTED));p.drawText(r,Qt.AlignmentFlag.AlignCenter,self.text())
