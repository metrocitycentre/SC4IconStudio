"""Interactive vector canvas. Continuous gestures commit a single undo command."""
import math,copy
from PySide6.QtCore import Qt,QPointF,QRectF,Signal
from PySide6.QtGui import QPainter,QPainterPath,QPen,QColor,QTransform
from PySide6.QtWidgets import QGraphicsView,QGraphicsPathItem,QGraphicsView
from .draw_model import record,path_data,make_path

def pair(p):return (p.x(),p.y())
def rect_path(a,b):
    p=QPainterPath();p.addRect(QRectF(a,b).normalized());return p

class DrawingView(QGraphicsView):
    toolChanged=Signal(str)
    def __init__(self,doc):
        super().__init__(doc.scene);self.doc=doc;self.tool='Select'
        self.grid=True;self.snap=False;self.guide=True;self.space=False;self.square=False
        self.start=None;self.temp=None;self.points=[];self.drag=None;self.pan=None;self.shift_click=False
        self.setMinimumSize(210,160);self.setBackgroundBrush(QColor('#142d4b'))
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setSceneRect(-2048,-2048,4352,4352)
        self.setMouseTracking(True);self.zoom=1
    def fit_canvas(self):
        self.resetTransform();self.fitInView(self.doc.scene.sceneRect().adjusted(-12,-12,12,12),Qt.AspectRatioMode.KeepAspectRatio)
        self.zoom=1
    def resizeEvent(self,e):
        super().resizeEvent(e)
        if abs(self.zoom-1)<.001:self.fit_canvas()
    def zoom_by(self,f):
        n=max(.25,min(12,self.zoom*f));self.scale(n/self.zoom,n/self.zoom);self.zoom=n;self.viewport().update()
    def wheelEvent(self,e):self.zoom_by(1.2 if e.angleDelta().y()>0 else 1/1.2);e.accept()
    def set_tool(self,tool):
        self.cancel();self.tool=tool
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag if tool=='Select' else QGraphicsView.DragMode.NoDrag)
        self.setCursor(Qt.CursorShape.ArrowCursor if tool=='Select' else Qt.CursorShape.CrossCursor)
        self.toolChanged.emit(tool);self.viewport().update()
    def cancel(self):
        if self.temp is not None:
            self.scene().removeItem(self.temp);self.temp=None
        self.start=None;self.points=[];self.drag=None
        self.viewport().update()
    def point(self,p,mod=Qt.KeyboardModifier.NoModifier):
        if self.snap and not mod & Qt.KeyboardModifier.AltModifier:
            xs=[round(p.x()/16)*16,128];ys=[round(p.y()/16)*16,128]
            for ident,item in self.doc.items.items():
                if not item.isVisible() or item.isSelected():continue
                b=item.sceneBoundingRect()
                xs.extend((b.left(),b.center().x(),b.right()));ys.extend((b.top(),b.center().y(),b.bottom()))
            x=min(xs,key=lambda x:abs(x-p.x()));y=min(ys,key=lambda y:abs(y-p.y()))
            return QPointF(x if abs(x-p.x())<8 else p.x(),y if abs(y-p.y())<8 else p.y())
        return p
    def drawBackground(self,p,rect):
        super().drawBackground(p,rect);p.fillRect(self.doc.scene.sceneRect(),QColor('#10243c'))
        p.save();p.setClipRect(self.doc.scene.sceneRect())
        if self.grid:
            p.setPen(QPen(QColor('#294664'),0))
            for n in range(0,257,16):p.drawLine(n,0,n,256);p.drawLine(0,n,256,n)
        if self.guide:
            p.setPen(QPen(QColor('#6395ad'),0,Qt.PenStyle.DashLine));p.setBrush(Qt.BrushStyle.NoBrush)
            if self.square:p.drawRect(QRectF(4,4,248,248))
            else:p.drawEllipse(QRectF(0,0,256,256))
            p.drawLine(128,0,128,256);p.drawLine(0,128,256,128)
        p.restore()
    def handles(self):
        ids=self.doc.selected()
        if len(ids)!=1:return []
        item=self.doc.items[ids[0]];r=item.sceneBoundingRect()
        if self.tool=='Nodes':
            out=[]
            for n,c in enumerate(self.doc.data['objects']):
                if c['id']!=ids[0] or 'png' in c:continue
                for i,cmd in enumerate(c['path']):
                    for j in range(1,len(cmd),2):
                        out.append((item.mapToScene(QPointF(cmd[j],cmd[j+1])),('node',i,j)))
            return out
        return [(r.topLeft(),('resize',0)),(r.topRight(),('resize',1)),
                (r.bottomRight(),('resize',2)),(r.bottomLeft(),('resize',3)),
                (QPointF(r.center().x(),r.top()-20/self.transform().m11()),('rotate',))]
    def handle_at(self,pos):
        for p,kind in self.handles():
            q=self.mapFromScene(p)
            if (QPointF(q)-pos).manhattanLength()<12:return kind
    def drawForeground(self,p,rect):
        super().drawForeground(p,rect)
        if self.tool not in ('Select','Nodes'):return
        p.save();p.resetTransform()
        for pt,kind in self.handles():
            q=QPointF(self.mapFromScene(pt));p.setPen(QPen(QColor('#0a1b30'),1))
            p.setBrush(QColor('#19c8ff') if kind[0]!='rotate' else QColor('#ffbf55'))
            p.drawRoundedRect(QRectF(q.x()-4,q.y()-4,8,8),2,2)
        p.restore()
    def ghost(self,path):
        if self.temp is None:
            self.temp=QGraphicsPathItem();self.temp.setPen(QPen(QColor('#ffffff'),3));self.temp.setZValue(10000)
            self.scene().addItem(self.temp)
        self.temp.setPath(path)
    def finish(self,path,name,filled=True):
        self.cancel()
        if path.isEmpty():return
        self.doc.add(record(path,name,filled=filled,stroked=not filled))
    def mousePressEvent(self,e):
        if e.button()==Qt.MouseButton.MiddleButton or self.space:
            self.pan=e.position();self.setCursor(Qt.CursorShape.ClosedHandCursor);e.accept();return
        if e.button()!=Qt.MouseButton.LeftButton:return super().mousePressEvent(e)
        pos=self.mapToScene(e.position().toPoint());pt=self.point(pos,e.modifiers())
        if self.tool in ('Select','Nodes'):
            if e.modifiers() & Qt.KeyboardModifier.ShiftModifier and self.tool=='Select':
                for item in self.scene().items(pos):
                    if item in self.doc.items.values() and item.flags() & item.GraphicsItemFlag.ItemIsSelectable:
                        item.setSelected(not item.isSelected());self.shift_click=True;e.accept();return
            kind=self.handle_at(e.position())
            if kind:
                self.drag=(kind,pos,copy.deepcopy(self.doc.data),self.doc.selected()[0]);e.accept();return
            super().mousePressEvent(e);return
        if self.tool in ('Polygon','Pen'):
            self.points.append([pt,pt]);self.start=pt;self.update_poly(pt);e.accept();return
        self.start=pt;self.points=[[pt,pt]];self.ghost(QPainterPath(pt));e.accept()
    def update_poly(self,tail=None):
        if not self.points:return
        p=QPainterPath(self.points[0][0])
        for i in range(1,len(self.points)):
            a,out=self.points[i-1];b,bo=self.points[i]
            if self.tool=='Pen':p.cubicTo(out,b*2-bo,b)
            else:p.lineTo(b)
        if tail is not None:p.lineTo(tail)
        self.ghost(p)
    def mouseMoveEvent(self,e):
        if self.pan is not None:
            delta=e.position()-self.pan;self.pan=e.position()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value()-round(delta.x()))
            self.verticalScrollBar().setValue(self.verticalScrollBar().value()-round(delta.y()));return
        pos=self.mapToScene(e.position().toPoint());pt=self.point(pos,e.modifiers())
        if self.drag:
            kind,start,before,ident=self.drag;item=self.doc.items[ident]
            r=next(r for r in before['objects'] if r['id']==ident)
            box=item.sceneBoundingRect()
            if kind[0]=='rotate':
                c=box.center();a=math.atan2(start.y()-c.y(),start.x()-c.x());b=math.atan2(pos.y()-c.y(),pos.x()-c.x())
                local=item.boundingRect().center();pivot=item.mapToScene(local)
                item.setRotation(r['rotation']+math.degrees(b-a))
                item.setPos(item.pos()+pivot-item.mapToScene(local))
            elif kind[0]=='resize':
                original=QRectF(*self._drag_bounds) if hasattr(self,'_drag_bounds') else item.sceneBoundingRect()
                if not hasattr(self,'_drag_bounds'):self._drag_bounds=original.getRect()
                anchor=[original.bottomRight(),original.bottomLeft(),original.topLeft(),original.topRight()][kind[1]]
                dx=max(.01,abs(pt.x()-anchor.x())/max(1,original.width()))
                dy=max(.01,abs(pt.y()-anchor.y())/max(1,original.height()))
                if e.modifiers() & Qt.KeyboardModifier.ShiftModifier:dy=dx
                item.setTransform(QTransform.fromScale(r['sx']*dx,r['sy']*dy))
                old=QPointF(r['x'],r['y']);item.setPos(anchor+QPointF((old.x()-anchor.x())*dx,(old.y()-anchor.y())*dy))
            elif kind[0]=='node':
                data=copy.deepcopy(r['path']);local=item.mapFromScene(pt)
                data[kind[1]][kind[2]:kind[2]+2]=pair(local);item.setPath(make_path(data))
            self.viewport().update();return
        if self.tool in ('Polygon','Pen') and self.points:
            if self.tool=='Pen' and e.buttons() & Qt.MouseButton.LeftButton:self.points[-1][1]=pt;self.update_poly()
            else:self.update_poly(pt)
            return
        if self.start is not None:
            a=self.start;b=pt;shift=bool(e.modifiers() & Qt.KeyboardModifier.ShiftModifier)
            if self.tool=='Pencil':
                if (self.points[-1][0]-pt).manhattanLength()>1:self.points.append([pt,pt])
                p=QPainterPath(a)
                for i in range(1,len(self.points)):
                    prev=self.points[i-1][0];cur=self.points[i][0];p.quadTo(prev,(prev+cur)/2)
            else:
                if shift and self.tool in ('Rectangle','Ellipse'):
                    d=min(abs(b.x()-a.x()),abs(b.y()-a.y()));b=a+QPointF(math.copysign(d,b.x()-a.x()),math.copysign(d,b.y()-a.y()))
                if shift and self.tool=='Line':
                    d=b-a;ang=round(math.atan2(d.y(),d.x())/(math.pi/4))*math.pi/4
                    b=a+QPointF(math.cos(ang)*math.hypot(d.x(),d.y()),math.sin(ang)*math.hypot(d.x(),d.y()))
                p=QPainterPath()
                if self.tool=='Rectangle':p.addRect(QRectF(a,b).normalized())
                elif self.tool=='Ellipse':p.addEllipse(QRectF(a,b).normalized())
                else:p.moveTo(a);p.lineTo(b)
            self.ghost(p);return
        super().mouseMoveEvent(e)
    def mouseReleaseEvent(self,e):
        if self.shift_click:self.shift_click=False;e.accept();return
        if self.pan is not None:
            self.pan=None;self.setCursor(Qt.CursorShape.ArrowCursor);return
        if self.drag:
            kind,start,before,ident=self.drag;self.drag=None
            item=self.doc.items[ident];after=copy.deepcopy(before)
            r=next(r for r in after['objects'] if r['id']==ident)
            r['x'],r['y']=pair(item.pos())
            if kind[0]=='resize':
                r['sx'],r['sy']=item.transform().m11(),item.transform().m22()
            elif kind[0]=='rotate':
                r['rotation']=item.rotation()
            elif kind[0]=='node':r['path']=path_data(item.path())
            if hasattr(self,'_drag_bounds'):del self._drag_bounds
            self.doc.commit('Transform object',before,after,[ident]);self.viewport().update();return
        if self.start is not None and self.tool not in ('Polygon','Pen'):
            path=self.temp.path() if self.temp else QPainterPath()
            name=self.tool;self.finish(path,name,name in ('Rectangle','Ellipse'));return
        super().mouseReleaseEvent(e)
        if self.tool in ('Select','Nodes') and e.button()==Qt.MouseButton.LeftButton:
            if self.snap and not e.modifiers() & Qt.KeyboardModifier.AltModifier:
                for ident in self.doc.selected():
                    item=self.doc.items[ident];old=next(r for r in self.doc.data['objects'] if r['id']==ident)
                    if item.pos()!=QPointF(old['x'],old['y']):
                        b=item.sceneBoundingRect();item.setPos(item.pos()+self.point(b.center())-b.center())
            self.doc.move_commit()
    def complete(self,closed=False):
        if self.tool not in ('Polygon','Pen') or len(self.points)<2:return
        self.update_poly();p=self.temp.path()
        if closed:p.closeSubpath()
        self.finish(p,self.tool,closed)
    def mouseDoubleClickEvent(self,e):
        if self.tool in ('Polygon','Pen'):
            if len(self.points)>1 and (self.points[-1][0]-self.points[-2][0]).manhattanLength()<2:self.points.pop()
            self.complete(self.tool=='Polygon' or bool(e.modifiers() & Qt.KeyboardModifier.ShiftModifier));return
        super().mouseDoubleClickEvent(e)
    def keyPressEvent(self,e):
        if e.key()==Qt.Key.Key_Space and not e.isAutoRepeat():self.space=True;return
        if e.key()==Qt.Key.Key_Escape:self.cancel();self.doc.select([]);return
        if e.key() in (Qt.Key.Key_Return,Qt.Key.Key_Enter):self.complete(self.tool=='Polygon' or bool(e.modifiers() & Qt.KeyboardModifier.ShiftModifier));return
        super().keyPressEvent(e)
    def keyReleaseEvent(self,e):
        if e.key()==Qt.Key.Key_Space:self.space=False;return
        super().keyReleaseEvent(e)
