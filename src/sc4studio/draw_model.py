"""Editable vector document and bounded, versioned project format."""
import base64, copy, json, math
from pathlib import Path
from uuid import uuid4
from PySide6.QtCore import Qt,QObject,Signal,QPointF,QRectF
from PySide6.QtGui import QColor,QPainterPath,QPen,QBrush,QTransform,QImage,QUndoStack,QUndoCommand
from PySide6.QtWidgets import QGraphicsScene,QGraphicsPathItem,QGraphicsPixmapItem
from PySide6.QtGui import QPixmap

LIMIT=500
MAX_POINTS=10000
MAX_FILE=12*1024*1024

def path_data(path):
    out=[];i=0
    while i<path.elementCount():
        e=path.elementAt(i)
        if e.isMoveTo():out.append(['M',e.x,e.y])
        elif e.isLineTo():out.append(['L',e.x,e.y])
        elif e.isCurveTo():
            if i+2>=path.elementCount():raise ValueError('Invalid curve')
            a,b=path.elementAt(i+1),path.elementAt(i+2)
            out.append(['C',e.x,e.y,a.x,a.y,b.x,b.y]);i+=2
        i+=1
    return out

def make_path(data):
    if not isinstance(data,list) or len(data)>MAX_POINTS:raise ValueError('Invalid path')
    path=QPainterPath()
    for command in data:
        if not isinstance(command,list) or not command:raise ValueError('Invalid path command')
        op,*v=command
        if op not in {'M':2,'L':2,'C':6,'Z':0} or len(v)!={'M':2,'L':2,'C':6,'Z':0}[op]:raise ValueError('Invalid path command')
        if any(type(n) not in (int,float) or not math.isfinite(n) or abs(n)>100000 for n in v):raise ValueError('Invalid coordinate')
        if op=='M':path.moveTo(*v)
        elif op=='L':path.lineTo(*v)
        elif op=='C':path.cubicTo(*v)
        else:path.closeSubpath()
    path.setFillRule(Qt.FillRule.OddEvenFill)
    return path

def record(path,name='Shape',**kw):
    d=dict(id=uuid4().hex,name=name,path=path_data(path),fill='#ffffff',stroke='#ffffff',
           filled=True,stroked=False,stroke_width=3,opacity=1,x=0,y=0,sx=1,sy=1,
           rotation=0,visible=True,locked=False,cap='Round',join='Round',fill_rule='EvenOdd')
    d.update(kw);return d

def validate(doc):
    if not isinstance(doc,dict) or doc.get('version')!=1 or doc.get('canvas')!=[256,256]:
        raise ValueError('Unsupported drawing version or canvas')
    objects=doc.get('objects')
    if not isinstance(objects,list) or len(objects)>LIMIT:raise ValueError('Too many objects')
    ids=set()
    for r in objects:
        if not isinstance(r,dict) or not isinstance(r.get('id'),str) or len(r['id'])>64 or r['id'] in ids:raise ValueError('Invalid object identifier')
        ids.add(r['id']);make_path(r.get('path'))
        if not isinstance(r.get('name'),str) or len(r['name'])>120:raise ValueError('Invalid object name')
        for k in ('x','y','sx','sy','rotation','opacity','stroke_width'):
            n=r.get(k)
            if type(n) not in (float,int) or not math.isfinite(n) or abs(n)>100000:raise ValueError('Invalid transform')
        if not 0<=r['opacity']<=1 or not 0<=r['stroke_width']<=256 or not 0.001<=r['sx']<=1000 or not 0.001<=r['sy']<=1000:raise ValueError('Invalid dimensions')
        for k in ('fill','stroke'):
            if not isinstance(r.get(k),str) or not QColor(r[k]).isValid():raise ValueError('Invalid colour')
        for k in ('filled','stroked','visible','locked'):
            if type(r.get(k)) is not bool:raise ValueError('Invalid object state')
        if r.get('fill_rule','EvenOdd') not in ('EvenOdd','NonZero'):raise ValueError('Invalid fill rule')
        if r.get('cap','Round') not in ('Round','Flat','Square') or r.get('join','Round') not in ('Round','Miter','Bevel'):raise ValueError('Invalid stroke style')
        if 'png' in r:
            try:
                raw=base64.b64decode(r['png'],validate=True)
                if len(raw)>4*1024*1024 or not raw.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError()
                import struct
                w,h=struct.unpack('>II',raw[16:24])
                if not w or not h or w*h>4_000_000:raise ValueError()
                if QImage.fromData(raw,'PNG').isNull():raise ValueError()
            except Exception:raise ValueError('Invalid reference image') from None
    if not isinstance(doc.get('menu','Landscape'),str):raise ValueError('Invalid menu')
    if doc.get('mode','silhouette') not in ('silhouette','colour'):raise ValueError('Invalid mode')
    return doc

class Snapshot(QUndoCommand):
    def __init__(self,doc,before,after,label):
        super().__init__(label);self.doc=doc;self.before=before;self.after=after
    def undo(self):self.doc.restore(self.before)
    def redo(self):self.doc.restore(self.after)

class DrawingDocument(QObject):
    changed=Signal()
    def __init__(self):
        super().__init__();self.scene=QGraphicsScene(self);self.scene.setSceneRect(0,0,256,256)
        self.history=QUndoStack(self);self.data=self.empty();self.items={};self.rebuilding=False
        self.scene.selectionChanged.connect(self.selection_changed)
        self.selection_updated=None
    @staticmethod
    def empty():return dict(version=1,canvas=[256,256],objects=[],menu='Landscape',mode='silhouette')
    def selection_changed(self):
        if not self.rebuilding and self.selection_updated:self.selection_updated()
    def restore(self,data,selection=None):
        if selection is None:selection=self.selected()
        self.rebuilding=True
        self.scene.clear();self.items={};self.data=copy.deepcopy(data)
        for z,r in enumerate(self.data['objects']):
            if 'png' in r:
                item=QGraphicsPixmapItem(QPixmap.fromImage(QImage.fromData(base64.b64decode(r['png']),'PNG')))
            else:
                path=make_path(r['path'])
                if r.get('fill_rule')=='NonZero':path.setFillRule(Qt.FillRule.WindingFill)
                item=QGraphicsPathItem(path)
                pen=QPen(QColor(r['stroke']),r['stroke_width']) if r['stroked'] else QPen(Qt.PenStyle.NoPen)
                pen.setCapStyle({'Round':Qt.PenCapStyle.RoundCap,'Flat':Qt.PenCapStyle.FlatCap,'Square':Qt.PenCapStyle.SquareCap}[r.get('cap','Round')])
                pen.setJoinStyle({'Round':Qt.PenJoinStyle.RoundJoin,'Miter':Qt.PenJoinStyle.MiterJoin,'Bevel':Qt.PenJoinStyle.BevelJoin}[r.get('join','Round')])
                item.setPen(pen);item.setBrush(QBrush(QColor(r['fill'])) if r['filled'] else QBrush(Qt.BrushStyle.NoBrush))
            item.setFlag(item.GraphicsItemFlag.ItemIsSelectable,not r['locked'])
            item.setFlag(item.GraphicsItemFlag.ItemIsMovable,not r['locked'])
            item.setPos(r['x'],r['y']);item.setTransform(QTransform.fromScale(r['sx'],r['sy']))
            item.setRotation(r['rotation']);item.setOpacity(r['opacity']);item.setVisible(r['visible']);item.setZValue(z)
            self.scene.addItem(item);self.items[r['id']]=item
            if r['id'] in selection and not r['locked'] and r['visible']:item.setSelected(True)
        self.rebuilding=False;self.changed.emit()
        if self.selection_updated:self.selection_updated()
    def selected(self):return [k for k,v in self.items.items() if v.isSelected()]
    def edit(self,label,fn,selection=None):
        before=copy.deepcopy(self.data);after=copy.deepcopy(before);fn(after);validate(after)
        if before==after:return
        self.history.push(Snapshot(self,before,after,label))
        if selection is not None:self.select(selection)
    def commit(self,label,before,after,selection=None):
        validate(after)
        if before!=after:self.history.push(Snapshot(self,before,after,label))
        else:self.restore(before)
        if selection is not None:self.select(selection)
    def add(self,r):
        self.edit('Create '+r['name'],lambda d:d['objects'].append(r),[r['id']])
    def update(self,ids,changes,label='Change properties'):
        def apply(d):
            for r in d['objects']:
                if r['id'] in ids:r.update(changes)
        self.edit(label,apply,ids)
    def delete(self):
        ids=self.selected()
        self.edit('Delete objects',lambda d:d.update(objects=[r for r in d['objects'] if r['id'] not in ids]),[])
    def duplicate(self,records=None):
        ids=self.selected()
        records=records if records is not None else [r for r in self.data['objects'] if r['id'] in ids]
        added=copy.deepcopy(records)
        for r in added:r.update(id=uuid4().hex,x=r['x']+8,y=r['y']+8,locked=False)
        self.edit('Duplicate objects',lambda d:d['objects'].extend(added),[r['id'] for r in added])
        return records
    def reorder(self,ident,delta):
        def apply(d):
            a=d['objects'];i=next(i for i,r in enumerate(a) if r['id']==ident)
            j=0 if delta=='back' else len(a)-1 if delta=='front' else max(0,min(len(a)-1,i+delta))
            a.insert(j,a.pop(i))
        self.edit('Change layer order',apply,[ident])
    def select(self,ids):
        self.rebuilding=True;self.scene.clearSelection()
        for k in ids:
            if k in self.items and self.items[k].flags() & self.items[k].GraphicsItemFlag.ItemIsSelectable:self.items[k].setSelected(True)
        self.rebuilding=False
        if self.selection_updated:self.selection_updated()
    def move_commit(self):
        positions={k:(v.pos().x(),v.pos().y()) for k,v in self.items.items()}
        def update(d):
            for r in d['objects']:r['x'],r['y']=positions[r['id']]
        self.edit('Move objects',update)
    def reset(self,data):
        validate(data);self.history.clear();self.restore(data,[]);self.history.setClean()
    def save(self,path):
        from PySide6.QtCore import QSaveFile,QIODevice
        out=QSaveFile(str(path))
        if not out.open(QIODevice.OpenModeFlag.WriteOnly):raise OSError(out.errorString())
        raw=json.dumps(self.data,ensure_ascii=False,indent=2).encode()
        if out.write(raw)!=len(raw) or not out.commit():raise OSError(out.errorString())
        self.history.setClean()
    def open(self,path):
        p=Path(path)
        if p.stat().st_size>MAX_FILE:raise ValueError('Drawing exceeds size limit')
        try:data=json.loads(p.read_text(encoding='utf-8'))
        except (ValueError,RecursionError):raise ValueError('Invalid drawing JSON') from None
        self.reset(validate(data))
