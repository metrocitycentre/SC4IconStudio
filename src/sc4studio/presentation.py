"""Metropolitan desktop components and interactive SC4 menu inspection."""
import random,time
from PySide6.QtCore import Qt,QRectF,QTimer,Signal,QPointF
from PySide6.QtGui import (QPainter,QColor,QPen,QLinearGradient,QRadialGradient,QPixmap,
                           QImage,QIcon,QFont,QPainterPath)
from PySide6.QtWidgets import (QWidget,QLabel,QToolButton,QHBoxLayout,QVBoxLayout,
    QPushButton,QCheckBox,QButtonGroup,QStackedWidget,QFrame,QSizePolicy,QStyle)
from .theme import (art,pil_pixmap,NAVY,PANEL,ELEVATED,EDGE,CYAN,TEXT,MUTED,GREEN,GOLD,ERROR,ASSETS)
from .helptext import HELP

class Header(QWidget):
    def __init__(self):
        super().__init__();self.banner=art('banner-blended.png');self.logo=art('mcc-studio-master.png')
        self.setMinimumHeight(125);self.setMaximumHeight(140)
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        g=QLinearGradient(0,0,self.width(),0);g.setColorAt(0,QColor('#092448'));g.setColorAt(.6,QColor('#203d76'));g.setColorAt(1,QColor(NAVY))
        p.fillRect(self.rect(),g)
        # Reserve text space, then fit the complete skyline to the remaining area.
        available=max(0,self.width()-630)
        w=min(available,round((self.height()-4)*self.banner.width()/self.banner.height()))
        h=w*self.banner.height()/self.banner.width()
        if w:p.drawPixmap(QRectF(self.width()-w,self.height()-1-h,w,h),self.banner,QRectF(self.banner.rect()))
        side=min(96,self.height()-22);p.drawPixmap(QRectF(22,(self.height()-side)/2,side,side),self.logo,QRectF(self.logo.rect()))
        p.setPen(QPen(QColor(EDGE),1));p.drawLine(132,18,132,self.height()-18)
        p.setPen(QColor(TEXT));p.setFont(QFont('Segoe UI',24,QFont.Weight.Bold))
        p.drawText(151,self.height()//2-2,'SC4 Icon Studio')
        p.setFont(QFont('Segoe UI',10));p.setPen(QColor(MUTED))
        p.drawText(152,self.height()//2+24,"Create Maxis-inspired four-state menu icons using Panda's Circle Template.")
        p.setPen(QPen(QColor(EDGE),1));p.drawLine(0,self.height()-1,self.width(),self.height()-1)

class Sidebar(QWidget):
    def __init__(self):
        super().__init__();self.setFixedWidth(190);self.art=art('sidebar.png')
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        p.fillRect(self.rect(),QColor(NAVY))
        w=self.width();h=w*self.art.height()/self.art.width()
        p.drawPixmap(QRectF(0,self.height()-h-52,w,h),self.art,QRectF(self.art.rect()))
        p.setPen(QColor(TEXT));p.setFont(QFont('Segoe UI',12,QFont.Weight.Bold))
        p.drawText(0,self.height()-46,w,22,Qt.AlignmentFlag.AlignCenter,'SC4 Icon Studio')
        p.setFont(QFont('Segoe UI',9));p.setPen(QColor(MUTED))
        p.drawText(0,self.height()-23,w,20,Qt.AlignmentFlag.AlignCenter,'v0.4.0 · RC')

class Help(QToolButton):
    def __init__(self,key):
        super().__init__();self.setText('?');self.setAccessibleName('Help: '+key)
        self.setToolTip(HELP[key]);self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setFixedSize(20,20);self.popup=None
        self.setStyleSheet('QToolButton {border:1px solid #5686b5;border-radius:10px;background:#102d50;color:#b6c9dd;font-weight:bold;} QToolButton:hover,QToolButton:focus {border-color:#19c8ff;color:white;}')
        self.clicked.connect(self.open_help)
    def open_help(self):
        from PySide6.QtWidgets import QMenu,QWidgetAction
        if self.popup and self.popup.isVisible():self.popup.close();return
        menu=QMenu(self);self.popup=menu
        label=QLabel(self.toolTip());label.setWordWrap(True);label.setFixedWidth(255)
        label.setStyleSheet('padding:10px;color:#f4f8ff;background:#102d50;')
        action=QWidgetAction(menu);action.setDefaultWidget(label);menu.addAction(action)
        menu.aboutToHide.connect(lambda: self.clear_popup(menu))
        menu.popup(self.mapToGlobal(self.rect().bottomLeft()))
    def clear_popup(self,menu):
        if self.popup is menu:self.popup=None
        menu.deleteLater()

def caption(text,key):
    w=QWidget();r=QHBoxLayout(w);r.setContentsMargins(0,0,0,0);r.setSpacing(6)
    r.addWidget(QLabel(text));r.addWidget(Help(key));r.addStretch();return w

class Toggle(QCheckBox):
    def __init__(self,text):
        super().__init__(text);self.setMinimumHeight(26);self.setMinimumWidth(self.fontMetrics().horizontalAdvance(text)+48)
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r=QRectF(1,(self.height()-20)/2,36,20)
        p.setPen(QPen(QColor(CYAN if self.isChecked() else EDGE),1))
        p.setBrush(QColor('#007dc4' if self.isChecked() else '#142d4b'));p.drawRoundedRect(r,10,10)
        p.setPen(Qt.PenStyle.NoPen);p.setBrush(QColor(TEXT if self.isEnabled() else MUTED))
        p.drawEllipse(QRectF(19 if self.isChecked() else 4,r.top()+3,14,14))
        p.setPen(QColor(TEXT if self.isEnabled() else MUTED))
        p.drawText(QRectF(44,0,self.width()-44,self.height()),Qt.AlignmentFlag.AlignVCenter,self.text())
        if self.hasFocus():
            p.setPen(QPen(QColor(CYAN),1,Qt.PenStyle.DotLine));p.setBrush(Qt.BrushStyle.NoBrush);p.drawRect(self.rect().adjusted(0,0,-1,-1))

def reduced_motion():
    import os,sys
    if os.environ.get('SC4_REDUCED_MOTION'):return True
    if sys.platform=='win32':
        try:
            import ctypes
            enabled=ctypes.c_int()
            if ctypes.windll.user32.SystemParametersInfoW(0x1042,0,ctypes.byref(enabled),0):
                return not bool(enabled.value)
        except (AttributeError,OSError):pass
    return False

class ChainActivity(QWidget):
    """Stationary logo with a slow travelling highlight, shared across operations."""
    def __init__(self):
        super().__init__();self.setFixedSize(28,28);self.logo=art('mcc-chainlink.webp')
        self.phase=0;self.busy=False;self.reduced=reduced_motion();self.timer=QTimer(self);self.timer.setInterval(65);self.timer.timeout.connect(self.tick)
    def set_busy(self,busy):
        self.busy=busy
        if busy and not self.reduced:self.timer.start()
        else:self.timer.stop();self.update()
    def tick(self):self.phase=(self.phase+1)%32;self.update()
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        layer=QImage(self.size(),QImage.Format.Format_ARGB32_Premultiplied);layer.fill(Qt.GlobalColor.transparent)
        q=QPainter(layer);q.drawPixmap(self.rect(),self.logo)
        level=getattr(self,'level','success')
        color={'success':GREEN,'warning':GOLD,'error':ERROR,'busy':CYAN}.get(level,GREEN)
        q.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        q.fillRect(layer.rect(),QColor(color))
        if self.busy and not self.reduced:
            q.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceAtop)
            g=QLinearGradient(0,self.phase*2-25,0,self.phase*2-5)
            g.setColorAt(0,QColor(125,240,255,0));g.setColorAt(.5,QColor(210,255,255,200));g.setColorAt(1,QColor(125,240,255,0))
            q.fillRect(layer.rect(),g)
        q.end();p.drawImage(0,0,layer)

class StatusBar(QWidget):
    """Operation tokens prevent concurrent work from overwriting another operation."""
    def __init__(self):
        super().__init__();self.setFixedHeight(34);self.tokens={};self.conditions={};self.notice=None;self.until=0
        row=QHBoxLayout(self);row.setContentsMargins(8,2,12,2);row.setSpacing(14)
        self.activity=ChainActivity();row.addWidget(self.activity)
        self.text=QLabel('READY');row.addWidget(self.text,1)
        self.service=QLabel('');self.service.setStyleSheet('color:'+MUTED);row.addWidget(self.service)
        row.addWidget(QLabel('SC4 Icon Studio  |  v0.4.0 RC'))
        self.clock=QTimer(self);self.clock.setInterval(250);self.clock.timeout.connect(self.refresh);self.clock.start()
        self.refresh()
    def set_service(self,message):self.service.setText(message)
    def begin(self,key,message):self.tokens[key]=message;self.refresh()
    def end(self,key):self.tokens.pop(key,None);self.refresh()
    def message(self,message,level='success',seconds=5):
        priority={'success':0,'warning':1,'error':2}
        if self.notice and time.monotonic()<self.until and priority[level]<priority[self.notice[1]]:
            return
        self.notice=(message,level);self.until=time.monotonic()+seconds;self.refresh()
    def condition(self,key,message=None,level='warning'):
        if message:self.conditions[key]=(message,level)
        else:self.conditions.pop(key,None)
        self.refresh()
    def refresh(self):
        if self.notice and time.monotonic()>=self.until:self.notice=None
        busy=bool(self.tokens);self.activity.set_busy(busy) if self.activity.busy!=busy else None
        options=list(self.conditions.values())+([self.notice] if self.notice else [])
        priority={'success':0,'warning':1,'error':2}
        notice=max(options,key=lambda x:priority[x[1]]) if options else ('READY','success')
        msg,level=(next(reversed(self.tokens.values())),'busy') if busy else notice
        self.text.setText(msg);self.text.setStyleSheet('color:'+{'busy':TEXT,'success':GREEN,'warning':GOLD,'error':ERROR}[level])
        self.setProperty('level',level);self.activity.level=level;self.activity.update();self.update()
    def paintEvent(self,e):
        p=QPainter(self);p.fillRect(self.rect(),QColor(PANEL))
        p.setPen(QPen(QColor({'busy':CYAN,'success':GREEN,'warning':GOLD,'error':ERROR}.get(self.property('level'),EDGE)),2))
        p.drawLine(0,0,self.width(),0)

class GamePreview(QWidget):
    """Compact, interactive simulation of one icon in a SimCity menu strip."""
    def __init__(self):
        super().__init__();self.image=None;self.palette=None;self.hover=False;self.down=False
        self.setMouseTracking(True);self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMinimumSize(120,130);self.setMaximumSize(210,210)
        rng=random.Random(72);self.grass=QImage(128,128,QImage.Format.Format_RGB32)
        for y in range(128):
            for x in range(128):
                v=rng.randrange(-17,18);self.grass.setPixelColor(x,y,QColor(75+v,102+v,51+v//2))
        self.grass_pix=QPixmap.fromImage(self.grass)
    def set_image(self,image):self.image=pil_pixmap(image) if image else None;self.update()
    def set_context(self,palette):self.palette=palette;self.update()
    def icon_rect(self):
        s=min(52,self.width()*.38,self.height()*.42)
        return QRectF((self.width()-s)/2,(self.height()-s)/2,s,s)
    def state(self):return 2 if self.down else 3 if self.hover else 1
    def leaveEvent(self,e):self.hover=False;self.down=False;self.update()
    def mouseMoveEvent(self,e):self.hover=self.icon_rect().contains(e.position());self.update()
    def mousePressEvent(self,e):
        if e.button()==Qt.MouseButton.LeftButton and self.icon_rect().contains(e.position()):self.down=True;self.update()
    def mouseReleaseEvent(self,e):self.down=False;self.hover=self.icon_rect().contains(e.position());self.update()
    def keyPressEvent(self,e):
        if e.key() in (Qt.Key.Key_Space,Qt.Key.Key_Return):self.down=True;self.update()
        else:super().keyPressEvent(e)
    def keyReleaseEvent(self,e):self.down=False;self.update()
    def paintEvent(self,e):
        p=QPainter(self);p.drawTiledPixmap(self.rect(),self.grass_pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        # Menu families follow the original ring palette: terrain, zoning,
        # transportation, utilities and civic respectively.
        colours=[(110,170,83),(130,156,115),(167,118,163),(180,164,47),(213,143,46)]
        m=self.palette[0] if self.palette else 0
        rgb=colours[min(m,len(colours)-1)]
        rect=self.icon_rect();cx=self.width()/2
        strip=QRectF(cx-rect.width()*.72,8,rect.width()*1.44,self.height()-16)
        p.setPen(QPen(QColor(*rgb,190),1.5));p.setBrush(QColor(*rgb,115));p.drawRoundedRect(strip,16,16)
        if self.image:
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,False)
            p.drawPixmap(rect,self.image,QRectF(self.state()*44,0,44,44))
        if self.hasFocus():
            p.setPen(QPen(QColor(CYAN),1,Qt.PenStyle.DotLine));p.setBrush(Qt.BrushStyle.NoBrush);p.drawRect(self.rect().adjusted(1,1,-1,-1))
