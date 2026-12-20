"""Metropolitan visual system and reusable Qt controls."""
from pathlib import Path
from PySide6.QtCore import Qt, QRectF, QSize
from PySide6.QtGui import QColor, QPainter, QPen, QLinearGradient, QRadialGradient, QPixmap, QIcon, QFont, QImage
from PySide6.QtWidgets import QWidget, QPushButton, QComboBox, QLineEdit, QCheckBox
from .engine import ASSETS

NAVY="#06152B"; PANEL="#0A2040"; ELEVATED="#102D50"; INPUT="#142D4B"
EDGE="#32618E"; BLUE="#008CFF"; CYAN="#19C8FF"; TEXT="#F4F8FF"
MUTED="#B6C9DD"; GOLD="#F2C75B"; GREEN="#3CCB79"; ERROR="#FF6474"

def pil_pixmap(im):
    im=im.convert("RGBA")
    return QPixmap.fromImage(QImage(im.tobytes(),im.width,im.height,im.width*4,QImage.Format.Format_RGBA8888).copy())

def art(name): return QPixmap(str(ASSETS/"theme"/name))

STYLE = """
QWidget { color: #F4F8FF; }
QMenuBar { background: #081B33; color: #F4F8FF; border-bottom: 1px solid #32618E; }
QMenuBar::item { background: transparent; padding: 4px 12px; }
QMenuBar::item:selected { background: #12558B; }
QMenu { background: #102D50; border: 1px solid #32618E; }
QMenu::item { padding: 7px 24px; }
QMenu::item:selected { background: #0065AD; }
QMenu::item:disabled { color: #70869A; }
QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox {
 background: #142D4B; color: #F4F8FF; border: 1px solid #5686B5;
 border-radius: 6px; padding: 5px 10px; selection-background-color: #006DB8;
}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus { border: 2px solid #19C8FF; }
QComboBox { padding-right: 27px; }
QComboBox::drop-down { subcontrol-origin: padding; subcontrol-position: top right; width: 26px; border: none; }
QComboBox::down-arrow { width: 0px; height: 0px; }
QComboBox QAbstractItemView { background: #102D50; color: #F4F8FF; selection-background-color: #0065AD; border: 1px solid #32618E; }
QCheckBox { background: transparent; spacing: 8px; }
QCheckBox::indicator { width: 17px; height: 17px; border: 1px solid #82A7CA; border-radius: 3px; background: #142D4B; }
QCheckBox::indicator:checked { background: #008CFF; border: 2px solid #79DEFF; image: url(CHECK_ASSET); }
QCheckBox:focus { color: #19C8FF; }
QToolTip { background: #102D50; color: #F4F8FF; border: 1px solid #32618E; padding: 5px; }
QScrollBar:vertical { background: #0A2040; width: 12px; }
QScrollBar::handle:vertical { background: #32618E; min-height: 20px; border-radius: 5px; }
"""

STYLE = STYLE.replace("CHECK_ASSET", (ASSETS/"theme/check.svg").as_posix())

class GlowButton(QPushButton):
    """Painted interactive button with a clear focus and selection state."""
    def __init__(self,text="",parent=None,kind="action"):
        super().__init__(text,parent); self.kind=kind; self.selected=False
        self.glyph=None
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    def set_selected(self,value):
        self.selected=value;self.update()
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r=QRectF(self.rect()).adjusted(1.5,1.5,-1.5,-1.5)
        active=self.selected or self.isChecked()
        hot=self.underMouse() or self.hasFocus()
        g=QLinearGradient(r.topLeft(),r.bottomLeft())
        if not self.isEnabled(): colors=("#172C40","#102438")
        elif self.isDown(): colors=("#075D9A","#063253")
        elif active: colors=("#087BC6","#063C70")
        elif hot: colors=("#24557F","#102D50")
        else: colors=("#23435F","#0C233C")
        g.setColorAt(0,QColor(colors[0]))
        if active and self.isEnabled():
            g.setColorAt(.12,QColor("#0865A8"));g.setColorAt(.80,QColor("#07365D"))
        g.setColorAt(1,QColor(colors[1]))
        if active or hot:
            p.setPen(QPen(QColor(25,200,255,55),5));p.setBrush(Qt.BrushStyle.NoBrush);p.drawRoundedRect(r,8,8)
        if active and self.isEnabled():
            p.setPen(QPen(QColor(25,200,255,110),2.5));p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(r.adjusted(1,1,-1,-1),7,7)
        p.setPen(QPen(QColor(CYAN if active or hot else EDGE),1.4));p.setBrush(g)
        p.drawRoundedRect(r,7,7)
        if active:
            f=self.font();f.setBold(True);p.setFont(f)
        p.setPen(QColor(TEXT if self.isEnabled() else "#748CA4"))
        rect=self.rect().adjusted(8,0,-8,0)
        if self.kind=="tile":
            pix=self.icon().pixmap(QSize(38,38))
            side=min(self.height()-8,42)
            if not pix.isNull():
                p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,False)
                p.drawPixmap(QRectF(7,(self.height()-side)/2,side,side),pix,QRectF(pix.rect()))
            rect=self.rect().adjusted(side+14,0,-7,0)
            text=self.fontMetrics().elidedText(self.text(),Qt.TextElideMode.ElideRight,rect.width())
            p.drawText(rect,Qt.AlignmentFlag.AlignVCenter|Qt.AlignmentFlag.AlignLeft,text)
        else:
            if self.glyph:
                pix=QIcon(str(ASSETS/"theme"/(self.glyph+".svg"))).pixmap(26,26)
                tw=self.fontMetrics().horizontalAdvance(self.text())
                x=max(8,(self.width()-tw-38)//2)
                p.drawPixmap(x,(self.height()-26)//2,26,26,pix)
                p.drawText(self.rect().adjusted(x+36,0,0,0),Qt.AlignmentFlag.AlignVCenter|Qt.AlignmentFlag.AlignLeft,self.text())
            else: p.drawText(rect,Qt.AlignmentFlag.AlignCenter,self.text())
        p.end()

class MetroCombo(QComboBox):
    def paintEvent(self,event):
        super().paintEvent(event)
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        x=self.width()-16;y=self.height()/2
        p.setPen(QPen(QColor(CYAN if self.hasFocus() else TEXT),2))
        p.drawLine(int(x-5),int(y-2),int(x),int(y+3))
        p.drawLine(int(x),int(y+3),int(x+5),int(y-2));p.end()

class Backdrop(QWidget):
    """Paint the atmosphere and decorative art beneath live Qt controls."""
    def __init__(self,parent=None):
        super().__init__(parent);self.banner=art("banner-blended.png");self.side=art("sidebar.png")
        self.logo=QIcon(str(ASSETS/"theme/mcc-studio.ico"))
    def fit_art(self,p,pix,box):
        # Preserve the source aspect ratio even when the design canvas resizes.
        sx,sy=self.width()/1536,self.height()/954
        ratio=pix.width()/pix.height()
        w=min(box.width()*sx,box.height()*sy*ratio)
        h=w/ratio
        target=QRectF(box.center().x()-w/(2*sx),box.bottom()-h/sy,w/sx,h/sy)
        p.drawPixmap(target,pix,QRectF(pix.rect()))
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.scale(self.width()/1536,self.height()/954)
        g=QLinearGradient(0,0,0,954);g.setColorAt(0,QColor("#09284D"));g.setColorAt(.20,QColor(NAVY));g.setColorAt(1,QColor("#07172B"))
        p.fillRect(QRectF(0,0,1536,954),g)
        # Full-width atmosphere with no rectangular image boundary.
        for x,y,r,col in [(850,92,530,(64,69,174,130)),(1120,80,390,(28,119,224,55)),(132,798,195,(0,119,255,115))]:
            glow=QRadialGradient(x,y,r);glow.setColorAt(0,QColor(*col));glow.setColorAt(1,QColor(col[0],col[1],col[2],0))
            p.fillRect(QRectF(x-r,y-r,r*2,r*2),glow)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,True)
        p.save();p.setClipRect(QRectF(0,0,1536,114))
        h=840*self.banner.height()/self.banner.width()
        p.drawPixmap(QRectF(696,114-h,840,h),self.banner,QRectF(self.banner.rect()));p.restore()
        self.fit_art(p,self.side,QRectF(4,635,260,186))
        logo=art("mcc-studio-master.png")
        p.drawPixmap(QRectF(23,3,105,105),logo,QRectF(logo.rect()))
        p.setPen(QPen(QColor(EDGE),1));p.drawLine(145,15,145,99)
        p.drawLine(0,114,1536,114)
        for rect in [QRectF(277,180,1240,423),QRectF(277,613,1240,268)]:
            g=QLinearGradient(rect.topLeft(),rect.bottomLeft());g.setColorAt(0,QColor("#102D50"));g.setColorAt(.12,QColor(PANEL));g.setColorAt(1,QColor("#091D36"))
            p.setPen(QPen(QColor(EDGE),1.5));p.setBrush(g);p.drawRoundedRect(rect,13,13)
        # The active tab opens into the panel below.
        active=getattr(self,'active_page',0)
        x=277+active*414
        p.fillRect(QRectF(x+5,178,404,5),QColor(PANEL))
        p.setPen(QPen(QColor("#32618E"),1));p.drawLine(16,344,254,344)
        # Perspective lines converge above the footer and brighten at the horizon.
        p.save();p.setClipRect(QRectF(0,881,1536,41))
        glow=QRadialGradient(768,886,700);glow.setColorAt(0,QColor(0,140,255,65));glow.setColorAt(1,QColor(0,140,255,0))
        p.fillRect(QRectF(0,881,1536,41),glow)
        line=QLinearGradient(0,881,0,922);line.setColorAt(0,QColor(25,200,255,20));line.setColorAt(.28,QColor(25,200,255,185));line.setColorAt(1,QColor(0,140,255,26))
        p.setPen(QPen(line,.85))
        for x in range(-2800,4400,220):p.drawLine(round(768+(x-768)*.13),881,x,923)
        for y in (884,887,891,897,905,916):p.drawLine(0,y,1536,y)
        p.restore()
        p.setPen(QPen(QColor(CYAN),1));p.drawLine(8,922,1528,922)
        p.setPen(QPen(QColor(EDGE),1));p.setBrush(QColor("#0A2040"))
        p.drawRoundedRect(QRectF(3,923,1530,29),7,7)
        p.setPen(Qt.PenStyle.NoPen);p.setBrush(QColor(getattr(self.window(),"status_colour",GREEN)));p.drawEllipse(QRectF(17,930,17,17))
        p.setPen(QPen(QColor("#063323"),2));p.drawLine(21,938,24,941);p.drawLine(24,941,30,934)
        p.end()
