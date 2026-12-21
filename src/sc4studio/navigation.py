"""Connected workflow tabs painted from the same geometry as their panel."""
from PySide6.QtCore import Qt,Signal,QRectF,QSize
from PySide6.QtGui import QPainter,QPainterPath,QPen,QColor,QFont,QLinearGradient
from PySide6.QtWidgets import QWidget,QTabBar,QStackedWidget,QVBoxLayout
from .theme import PANEL,EDGE,CYAN,TEXT,MUTED

class WorkflowBar(QTabBar):
    def __init__(self):
        super().__init__();self.setExpanding(True);self.setDrawBase(False)
        self.setFixedHeight(44);self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    def tabSizeHint(self,index):return QSize(150,44)
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for i in range(self.count()):
            r=QRectF(self.tabRect(i)).adjusted(.5,.5,-.5,0)
            selected=i==self.currentIndex()
            g=QLinearGradient(r.topLeft(),r.bottomLeft())
            g.setColorAt(0,QColor('#14558a' if selected else '#23435f'))
            g.setColorAt(1,QColor(PANEL if selected else '#102b48'))
            path=QPainterPath();path.moveTo(r.left(),r.bottom())
            path.lineTo(r.left(),r.top()+8);path.quadTo(r.left(),r.top(),r.left()+8,r.top())
            path.lineTo(r.right()-8,r.top());path.quadTo(r.right(),r.top(),r.right(),r.top()+8)
            path.lineTo(r.right(),r.bottom())
            p.fillPath(path,g);p.setPen(QPen(QColor(CYAN if selected else EDGE),1));p.drawPath(path)
            if not selected:p.drawLine(r.bottomLeft(),r.bottomRight())
            f=QFont(self.font());f.setPointSizeF(f.pointSizeF()+1);f.setBold(selected);p.setFont(f)
            ico=self.tabIcon(i);text=self.tabText(i);tw=p.fontMetrics().horizontalAdvance(text)
            x=r.center().x()-(tw+28)/2
            ico.paint(p,round(x),round(r.center().y()-11),22,22)
            p.setPen(QColor(TEXT if selected else MUTED))
            p.drawText(QRectF(x+28,r.top(),tw+2,r.height()),Qt.AlignmentFlag.AlignVCenter,text)

class ConnectedTabs(QWidget):
    currentChanged=Signal(int)
    def __init__(self):
        super().__init__();l=QVBoxLayout(self);l.setContentsMargins(0,0,0,0);l.setSpacing(0)
        self.bar=WorkflowBar();l.addWidget(self.bar)
        self.stack=QStackedWidget();self.stack.setContentsMargins(1,1,1,1);l.addWidget(self.stack,1)
        self.bar.currentChanged.connect(self.change)
    def addTab(self,widget,icon,title):
        self.stack.addWidget(widget);return self.bar.addTab(icon,title)
    def change(self,n):
        self.stack.setCurrentIndex(n);self.update();self.currentChanged.emit(n)
    def currentIndex(self):return self.bar.currentIndex()
    def setCurrentIndex(self,n):self.bar.setCurrentIndex(n)
    def tabBar(self):return self.bar
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r=QRectF(.5,self.bar.geometry().bottom()+.5,self.width()-1,
                 self.height()-self.bar.geometry().bottom()-1)
        p.setPen(QPen(QColor(EDGE),1));p.setBrush(QColor(PANEL));p.drawRoundedRect(r,8,8)
        # Fill the top seam directly under the active tab using its actual rectangle.
        active=self.bar.tabRect(self.bar.currentIndex())
        p.fillRect(QRectF(active.left()+1,r.top()-1,active.width()-2,3),QColor(PANEL))
