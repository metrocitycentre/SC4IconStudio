"""Drawing workspace controls and document lifecycle."""
import copy,io
from pathlib import Path
from PySide6.QtCore import Qt,Signal,QSignalBlocker,QTimer
from PySide6.QtGui import QColor,QIcon,QPixmap,QPainter,QPen,QPainterPath,QKeySequence,QShortcut
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QFormLayout,QGroupBox,QLabel,
    QPushButton,QToolButton,QButtonGroup,QCheckBox,QListWidget,QListWidgetItem,QLineEdit,
    QDoubleSpinBox,QColorDialog,QFileDialog,QMessageBox,QMenu,QScrollArea,QApplication,QComboBox)
from .draw_model import DrawingDocument
from .draw_canvas import DrawingView
from .draw_adapter import render_drawing,fit_icon,import_svg,import_png
from .theme import pil_pixmap

TOOLS=('Select','Nodes','Rectangle','Ellipse','Line','Polygon','Pencil','Pen')

def tool_icon(name):
    pix=QPixmap(24,24);pix.fill(Qt.GlobalColor.transparent);p=QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing);p.setPen(QPen(QColor('#cceeff'),1.8))
    if name=='Rectangle':p.drawRect(4,5,16,14)
    elif name=='Ellipse':p.drawEllipse(4,4,16,16)
    elif name=='Line':p.drawLine(4,20,20,4)
    elif name=='Select':
        q=QPainterPath();q.moveTo(5,3);q.lineTo(8,20);q.lineTo(12,14);q.lineTo(19,12);q.closeSubpath();p.drawPath(q)
    elif name=='Nodes':
        p.drawLine(5,18,12,5);p.drawLine(12,5,20,16)
        for x,y in ((5,18),(12,5),(20,16)):p.drawRect(x-2,y-2,4,4)
    elif name=='Polygon':
        q=QPainterPath();q.moveTo(12,3);q.lineTo(21,10);q.lineTo(17,21);q.lineTo(5,19);q.lineTo(3,9);q.closeSubpath();p.drawPath(q)
    elif name=='Pencil':
        p.drawLine(5,19,18,5);p.drawLine(3,21,8,19);p.drawLine(16,4,20,8)
    else:
        q=QPainterPath();q.moveTo(3,20);q.cubicTo(9,0,14,24,21,4);p.drawPath(q)
    p.end();return QIcon(pix)

class DrawingWorkspace(QWidget):
    previewChanged=Signal()
    menuChanged=Signal(str)
    def __init__(self):
        super().__init__();self.document=DrawingDocument();self.view=DrawingView(self.document)
        self.path=None;self.clipboard=None;self.syncing=False
        self.setStyleSheet('''
          QGroupBox {border:1px solid #365878;border-radius:6px;margin-top:10px;padding-top:5px;}
          QGroupBox::title {subcontrol-origin:margin;left:8px;}
          QPushButton, QToolButton {background:#193653;color:#dceeff;border:1px solid #365878;border-radius:5px;padding:4px 7px;min-height:20px;}
          QPushButton:hover, QToolButton:hover {border-color:#19c8ff;}
          QToolButton:checked {background:#14558a;border-color:#19c8ff;}
          QLineEdit, QDoubleSpinBox, QListWidget {background:#132d49;color:#e5f3ff;border:1px solid #365878;border-radius:4px;padding:3px;min-height:19px;}
          QLineEdit:disabled, QDoubleSpinBox:disabled {color:#829ab1;background:#10243c;}
        ''')
        outer=QVBoxLayout(self);outer.setContentsMargins(8,5,8,5);outer.setSpacing(5)
        bar=QHBoxLayout();outer.addLayout(bar)
        self.file=QToolButton();self.file.setText('Drawing file ▾');self.file.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu=QMenu(self)
        for label,fn in [('New Drawing',self.new),('Open Drawing',self.open),('Save Drawing',self.save),('Save Drawing As',lambda:self.save(True)),('Import SVG',lambda:self.import_art(False)),('Add PNG reference',lambda:self.import_art(True))]:
            menu.addAction(label,fn)
        self.file.setMenu(menu);bar.addWidget(self.file)
        self.colour=QCheckBox('Preserve colours');bar.addWidget(self.colour)
        self.actual=QCheckBox('Actual size');bar.addWidget(self.actual)
        self.actual_image=QLabel();self.actual_image.setFixedSize(48,48);self.actual_image.hide();bar.addWidget(self.actual_image)
        bar.addStretch()
        row=QHBoxLayout();outer.addLayout(row,1)
        tools=QGroupBox('Tools');tl=QVBoxLayout(tools);tl.setSpacing(3)
        self.group=QButtonGroup(self);self.group.setExclusive(True)
        for name in TOOLS:
            b=QToolButton();b.setIcon(tool_icon(name));b.setText(name);b.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
            b.setCheckable(True);b.setChecked(name=='Select');b.setToolTip(name+(' · edit path points' if name=='Nodes' else ''))
            self.group.addButton(b);tl.addWidget(b);b.clicked.connect(lambda _,n=name:self.view.set_tool(n))
        tl.addStretch();row.addWidget(tools)
        row.addWidget(self.view,1)
        side=QWidget();side.setObjectName('drawingInspector');side.setStyleSheet('QWidget#drawingInspector {background:#0c223d;}');sl=QVBoxLayout(side);sl.setContentsMargins(0,0,0,0);sl.setSpacing(4);side.setMaximumWidth(255)
        props=QGroupBox('Properties');form=QFormLayout(props);form.setSpacing(3)
        self.name=QLineEdit();self.name.setMaxLength(120);form.addRow('Name',self.name)
        self.filled=QCheckBox('Fill');self.stroked=QCheckBox('Stroke')
        self.fillbtn=QPushButton('Colour');self.strokebtn=QPushButton('Colour')
        for label,check,btn in [('Fill',self.filled,self.fillbtn),('Stroke',self.stroked,self.strokebtn)]:
            w=QWidget();r=QHBoxLayout(w);r.setContentsMargins(0,0,0,0);r.addWidget(check);r.addWidget(btn);form.addRow(label,w)
        self.cap=QComboBox();self.cap.addItems(['Round','Flat','Square']);form.addRow('Line cap',self.cap)
        self.join=QComboBox();self.join.addItems(['Round','Miter','Bevel']);form.addRow('Line join',self.join)
        self.cap.currentTextChanged.connect(lambda v:self.property_change({'cap':v}))
        self.join.currentTextChanged.connect(lambda v:self.property_change({'join':v}))
        self.fields={}
        for key,label,lo,hi in [('stroke_width','Stroke width',0,256),('opacity','Opacity',0,1),
                ('x','X',-100000,100000),('y','Y',-100000,100000),('width','Width',.01,100000),
                ('height','Height',.01,100000),('rotation','Rotation',-3600,3600)]:
            w=QDoubleSpinBox();w.setRange(lo,hi);w.setDecimals(2);w.setKeyboardTracking(False)
            self.fields[key]=w;form.addRow(label,w)
            w.editingFinished.connect(lambda k=key:self.property_number(k))
        self.name.editingFinished.connect(lambda:self.property_change({'name':self.name.text() or 'Shape'}))
        self.filled.toggled.connect(lambda v:self.property_change({'filled':v}))
        self.stroked.toggled.connect(lambda v:self.property_change({'stroked':v}))
        self.fillbtn.clicked.connect(lambda:self.choose_colour('fill'))
        self.strokebtn.clicked.connect(lambda:self.choose_colour('stroke'))
        sl.addWidget(props)
        layers=QGroupBox('Objects');ll=QVBoxLayout(layers);ll.setSpacing(3)
        self.list=QListWidget();self.list.setMinimumHeight(55);ll.addWidget(self.list,1)
        self.list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.list.itemSelectionChanged.connect(self.list_select)
        self.list.itemChanged.connect(self.list_changed)
        self.list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self.object_menu)
        rr=QHBoxLayout();ll.addLayout(rr)
        for text,fn in [('↑',lambda:self.order(1)),('↓',lambda:self.order(-1)),('Copy',self.duplicate),('Delete',self.document.delete)]:
            b=QPushButton(text);b.clicked.connect(fn);rr.addWidget(b)
        rr=QHBoxLayout();ll.addLayout(rr)
        for text,fn in [('Front',lambda:self.order('front')),('Back',lambda:self.order('back')),('Lock',self.lock)]:
            b=QPushButton(text);b.clicked.connect(fn);rr.addWidget(b)
        sl.addWidget(layers,1)
        side.setMinimumHeight(470)
        scroll=QScrollArea();scroll.setStyleSheet('QScrollArea {background:#0c223d;border:1px solid #365878;} QScrollBar:vertical {background:#17324e;width:10px;} QScrollBar::handle:vertical {background:#365878;min-height:20px;}');scroll.viewport().setStyleSheet('background:#0c223d');scroll.setWidgetResizable(True);scroll.setWidget(side)
        scroll.setMinimumWidth(245);scroll.setMaximumWidth(275);row.addWidget(scroll)
        bottom=QHBoxLayout();outer.addLayout(bottom)
        self.grid=QCheckBox('Grid');self.grid.setChecked(True);bottom.addWidget(self.grid)
        self.snap=QCheckBox('Snap');bottom.addWidget(self.snap)
        self.guide=QCheckBox('Safe area');self.guide.setChecked(True);bottom.addWidget(self.guide)
        self.grid.toggled.connect(lambda v:self.guide_set('grid',v));self.snap.toggled.connect(lambda v:self.guide_set('snap',v))
        self.guide.toggled.connect(lambda v:self.guide_set('guide',v))
        for text,fn in [('−',lambda:self.view.zoom_by(1/1.2)),('+',lambda:self.view.zoom_by(1.2)),
                ('Fit canvas',self.view.fit_canvas),('Fit icon',lambda:fit_icon(self.document)),
                ('Undo',self.document.history.undo),('Redo',self.document.history.redo),('Clear',self.clear_objects)]:
            b=QPushButton(text);b.clicked.connect(fn);bottom.addWidget(b)
        bottom.addStretch()
        self.colour.toggled.connect(self.mode_change);self.actual.toggled.connect(self.actual_image.setVisible)
        self.document.selection_updated=self.sync
        self.document.changed.connect(self.document_changed)
        self.preview_timer=QTimer(self);self.preview_timer.setSingleShot(True);self.preview_timer.setInterval(180)
        self.preview_timer.timeout.connect(self.previewChanged.emit)
        self.shortcuts=[]
        for key,fn in [('Ctrl+Z',self.document.history.undo),('Ctrl+Y',self.document.history.redo),
            ('Ctrl+Shift+Z',self.document.history.redo),('Delete',self.document.delete),
            ('Ctrl+D',self.duplicate),('Ctrl+C',self.copy),('Ctrl+V',self.paste),
            ('Ctrl+A',self.select_all),('Ctrl+S',self.save)]:
            sh=QShortcut(QKeySequence(key),self);sh.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            sh.activated.connect(fn);self.shortcuts.append(sh)
        self.sync()
    def object_menu(self,point):
        item=self.list.itemAt(point)
        if not item:return
        ident=item.data(Qt.ItemDataRole.UserRole)
        r=next(r for r in self.document.data['objects'] if r['id']==ident)
        menu=QMenu(self)
        menu.addAction('Unlock' if r['locked'] else 'Lock',lambda:self.document.update([ident],{'locked':not r['locked']},'Toggle lock'))
        if 'png' in r:menu.addAction('Trace reference',lambda:self.trace_reference(ident))
        menu.exec(self.list.mapToGlobal(point))
    def trace_reference(self,ident):
        import base64
        from PIL import Image
        from .tracing import trace_image
        from .draw_model import record
        r=next(r for r in self.document.data['objects'] if r['id']==ident)
        try:
            image=Image.open(io.BytesIO(base64.b64decode(r['png'])))
            sprite,_=trace_image(image)
            path=QPainterPath()
            # Merge contiguous coverage runs into vector rectangles on the icon canvas.
            for y in range(8,36):
                start=None
                for x in range(8,37):
                    on=x<36 and sprite[(y*44+x)*2]>100
                    if on and start is None:start=x
                    if not on and start is not None:
                        path.addRect((start-8)*256/28,(y-8)*256/28,(x-start)*256/28,256/28);start=None
            if path.isEmpty():raise ValueError('No silhouette found')
            obj=record(path,'Traced reference');self.document.add(obj)
        except (ValueError,OSError) as e:QMessageBox.warning(self,'Trace reference',str(e))
    def clear_objects(self):
        if not self.document.data['objects']:return
        if QMessageBox.question(self,'Clear drawing','Remove all objects?')==QMessageBox.StandardButton.Yes:
            self.document.edit('Clear objects',lambda d:d.update(objects=[]),[])
    def guide_set(self,key,value):
        setattr(self.view,key,value);self.view.viewport().update()
    def document_changed(self):
        self.sync()
        self.menuChanged.emit(self.document.data['menu'])
        if hasattr(self,'preview_timer'):self.preview_timer.start()
    def sync(self):
        if self.syncing:return
        self.syncing=True
        try:
            ids=self.document.selected();self.list.clear()
            for r in reversed(self.document.data['objects']):
                item=QListWidgetItem(('🔒 ' if r['locked'] else '')+r['name'])
                item.setData(Qt.ItemDataRole.UserRole,r['id']);item.setFlags(item.flags()|Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Checked if r['visible'] else Qt.CheckState.Unchecked)
                self.list.addItem(item);item.setSelected(r['id'] in ids)
            r=next((r for r in self.document.data['objects'] if len(ids)==1 and r['id']==ids[0]),None)
            for w in [self.name,self.filled,self.stroked,self.fillbtn,self.strokebtn,self.cap,self.join,*self.fields.values()]:w.setEnabled(bool(r) and 'png' not in r)
            if r:
                with QSignalBlocker(self.name):self.name.setText(r['name'])
                with QSignalBlocker(self.filled):self.filled.setChecked(r['filled'])
                with QSignalBlocker(self.stroked):self.stroked.setChecked(r['stroked'])
                for w,k in ((self.cap,'cap'),(self.join,'join')):
                    with QSignalBlocker(w):w.setCurrentText(r.get(k,'Round'))
                item=self.document.items[r['id']];b=item.boundingRect()
                values={**r,'width':max(.01,b.width()*r['sx']),'height':max(.01,b.height()*r['sy'])}
                for k,w in self.fields.items():
                    with QSignalBlocker(w):w.setValue(values[k])
                for btn,k in [(self.fillbtn,'fill'),(self.strokebtn,'stroke')]:btn.setStyleSheet('background:'+r[k]+';color:#202020')
            with QSignalBlocker(self.colour):self.colour.setChecked(self.document.data['mode']=='colour')
        finally:self.syncing=False
    def list_select(self):
        if not self.syncing:self.document.select([i.data(Qt.ItemDataRole.UserRole) for i in self.list.selectedItems()])
    def list_changed(self,item):
        if not self.syncing:
            self.document.update([item.data(Qt.ItemDataRole.UserRole)],{'visible':item.checkState()==Qt.CheckState.Checked},'Change visibility')
    def property_change(self,changes):
        if not self.syncing:self.document.update(self.document.selected(),changes)
    def property_number(self,k):
        ids=self.document.selected()
        if len(ids)!=1:return
        value=self.fields[k].value()
        if k in ('width','height'):
            r=next(r for r in self.document.data['objects'] if r['id']==ids[0]);b=self.document.items[ids[0]].boundingRect()
            size=b.width() if k=='width' else b.height()
            if size<.01:return
            self.property_change({'sx' if k=='width' else 'sy':max(.001,value/size)})
        else:self.property_change({k:value})
    def choose_colour(self,k):
        ids=self.document.selected()
        if not ids:return
        r=next(r for r in self.document.data['objects'] if r['id']==ids[0])
        c=QColorDialog.getColor(QColor(r[k]),self)
        if c.isValid():self.property_change({k:c.name()})
    def mode_change(self,v):
        self.document.edit('Change preview mode',lambda d:d.update(mode='colour' if v else 'silhouette'))
    def order(self,delta):
        ids=self.document.selected()
        if len(ids)==1:self.document.reorder(ids[0],delta)
    def lock(self):
        ids=self.document.selected()
        if ids:self.document.update(ids,{'locked':True},'Lock objects')
        else:
            items=self.list.selectedItems()
            if items:
                ident=items[0].data(Qt.ItemDataRole.UserRole)
                r=next(r for r in self.document.data['objects'] if r['id']==ident)
                self.document.update([ident],{'locked':not r['locked']},'Toggle lock')
    def select_all(self):self.document.select(list(self.document.items))
    def copy(self):
        ids=self.document.selected();self.clipboard=copy.deepcopy([r for r in self.document.data['objects'] if r['id'] in ids])
    def paste(self):
        if self.clipboard:self.document.duplicate(self.clipboard)
    def duplicate(self):self.document.duplicate()
    def discard(self):
        return self.document.history.isClean() or QMessageBox.question(self,'Drawing','Discard unsaved changes?',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No)==QMessageBox.StandardButton.Yes
    def new(self):
        if self.discard():self.document.reset(self.document.empty());self.path=None
    def open(self):
        if not self.discard():return
        path,_=QFileDialog.getOpenFileName(self,'Open drawing','','SC4 drawings (*.sc4draw)')
        if path:
            try:self.document.open(path);self.path=path;self.menuChanged.emit(self.document.data['menu'])
            except (ValueError,OSError,TypeError,KeyError,RecursionError) as e:QMessageBox.warning(self,'Open drawing',str(e))
    def save(self,as_new=False):
        path=self.path
        if as_new or not path:path,_=QFileDialog.getSaveFileName(self,'Save drawing',path or 'Drawing.sc4draw','SC4 drawings (*.sc4draw)')
        if path:
            try:self.document.save(path);self.path=path
            except OSError as e:QMessageBox.warning(self,'Save drawing',str(e))
    def import_art(self,png):
        path,_=QFileDialog.getOpenFileName(self,'Import artwork','','PNG (*.png)' if png else 'SVG (*.svg)')
        if not path:return
        try:
            records=import_png(path) if png else import_svg(path)
            self.document.edit('Import artwork',lambda d:d['objects'].extend(records),[r['id'] for r in records])
        except Exception as e:QMessageBox.warning(self,'Import artwork',str(e))
    def render(self):return render_drawing(self.document)
