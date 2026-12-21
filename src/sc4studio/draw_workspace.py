"""Drawing workspace controls and document lifecycle."""
import copy,io
from pathlib import Path
from PySide6.QtCore import Qt,Signal,QSignalBlocker,QTimer,QSettings,QSize
from PySide6.QtGui import QColor,QIcon,QPixmap,QPainter,QPen,QPainterPath,QKeySequence,QShortcut
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QFormLayout,QGroupBox,QLabel,
    QPushButton,QToolButton,QButtonGroup,QCheckBox,QListWidget,QListWidgetItem,QLineEdit,
    QDoubleSpinBox,QColorDialog,QFileDialog,QMessageBox,QMenu,QScrollArea,QApplication,QComboBox,
    QSplitter,QFrame,QGridLayout,QSizePolicy,QAbstractSpinBox)
from .draw_model import DrawingDocument
from .draw_canvas import DrawingView
from .draw_adapter import render_drawing,fit_icon,import_svg,import_png
from .theme import pil_pixmap

TOOLS=('Select','Nodes','Rectangle','Ellipse','Line','Polygon','Pencil','Pen')

def tool_icon(name):
    return command_icon(name)

# SVG paths use the same 24-unit stroke grid as the navigation icons.
GLYPHS={
    'Select':'<path d="m5 3 3 18 4-7 7-2z"/>',
    'Nodes':'<path d="m5 18 7-13 8 11"/><rect x="3" y="16" width="4" height="4"/><rect x="10" y="3" width="4" height="4"/><rect x="18" y="14" width="4" height="4"/>',
    'Rectangle':'<rect x="4" y="5" width="16" height="14" rx="1"/>',
    'Ellipse':'<ellipse cx="12" cy="12" rx="8" ry="8"/>',
    'Line':'<path d="m4 20 16-16"/>',
    'Polygon':'<path d="m12 3 9 7-4 11-12-2-2-10z"/>',
    'Pencil':'<path d="m4 20 2-6L17 3l4 4L10 18z M14 6l4 4 M4 20l6-2"/>',
    'Pen':'<path d="M4 20c5-12 9 2 16-16"/><circle cx="4" cy="20" r="2"/><circle cx="20" cy="4" r="2"/>',
    'File':'<path d="M6 3h8l4 4v14H6z M14 3v5h4"/>',
    'Undo':'<path d="M9 5 4 10l5 5 M4 10h10a6 6 0 0 1 6 6"/>',
    'Redo':'<path d="m15 5 5 5-5 5 M20 10H10a6 6 0 0 0-6 6"/>',
    'Clear':'<path d="M4 7h16 M9 7V4h6v3 M6 7l1 14h10l1-14 M10 10v8 M14 10v8"/>',
    'Zoom Out':'<circle cx="10" cy="10" r="6"/><path d="m15 15 6 6 M7 10h6"/>',
    'Zoom In':'<circle cx="10" cy="10" r="6"/><path d="m15 15 6 6 M7 10h6 M10 7v6"/>',
    'Fit Canvas':'<path d="M9 3H3v6 M15 3h6v6 M3 15v6h6 M21 15v6h-6"/>',
    'Fit Icon':'<circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2"/><path d="M12 2v3 M12 19v3 M2 12h3 M19 12h3"/>',
    'Front':'<path d="M4 4h16 M6 16l6-7 6 7 M12 9v12"/>',
    'Back':'<path d="M4 20h16 M6 8l6 7 6-7 M12 3v12"/>',
    'Forward':'<path d="m6 14 6-6 6 6"/>',
    'Backward':'<path d="m6 10 6 6 6-6"/>',
    'Copy':'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V3H4v13h4"/>',
    'Delete':'<path d="M4 7h16 M9 7V4h6v3 M6 7l1 14h10l1-14"/>',
    'Lock':'<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
}

def command_icon(name):
    from PySide6.QtCore import QByteArray
    from PySide6.QtSvg import QSvgRenderer
    from PySide6.QtGui import QImage
    svg=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
         'fill="none" stroke="#cceeff" stroke-width="1.8" stroke-linecap="round" '
         'stroke-linejoin="round">'+GLYPHS[name]+'</svg>')
    renderer=QSvgRenderer(QByteArray(svg.encode()))
    icon=QIcon()
    for size in (24,36,48,72):
        image=QImage(size,size,QImage.Format.Format_ARGB32_Premultiplied)
        image.fill(Qt.GlobalColor.transparent);p=QPainter(image);renderer.render(p);p.end()
        icon.addPixmap(QPixmap.fromImage(image))
    return icon

TOOLTIPS={
    'Select':'Select and move objects on the canvas. Hold Shift to select multiple objects.',
    'Nodes':'Edit individual points and curves in a selected vector path.',
    'Rectangle':'Click and drag to draw a rectangle. Hold Shift to create a square.',
    'Ellipse':'Click and drag to draw an ellipse. Hold Shift to create a circle.',
    'Line':'Click and drag to draw a line. Hold Shift to constrain its angle.',
    'Polygon':'Click to add corners. Double-click or press Enter to finish the polygon.',
    'Pencil':'Drag to draw a freehand path.',
    'Pen':'Click to place points or drag to shape curves. Double-click or press Enter to finish.',
    'Undo':'Reverse your most recent drawing or editing action. Ctrl+Z.',
    'Redo':'Restore the last action you undid. Ctrl+Y or Ctrl+Shift+Z.',
    'Clear':'Remove all objects after confirmation. Undo can restore them.',
    'Zoom Out':'Zoom out to see more of the workspace.',
    'Zoom In':'Zoom in to inspect the artwork more closely.',
    'Fit Canvas':'Adjust zoom so the entire drawing canvas fits in the workspace.',
    'Fit Icon':'Fit visible artwork within the SC4 icon safe area while preserving proportions.',
    'Grid':'Show or hide the drawing grid. The grid is not exported.',
    'Snap':'Align objects to grid positions and supported guides while drawing or moving. Hold Alt to bypass.',
    'Safe Area':'Show the recommended artwork boundary for the selected icon template.',
    'Actual Size':'Show the icon at its final game size to check fine details.',
    'Preserve Colours':'Keep the drawing’s original colours instead of converting it to a white silhouette.',
    'Drawing file':'Create, open or save a drawing, or import SVG and PNG reference artwork.',
    'Front':'Move the selected object to the front of the stack.',
    'Back':'Move the selected object to the back of the stack.',
    'Forward':'Move the selected object one layer forward.',
    'Backward':'Move the selected object one layer backward.',
    'Copy':'Duplicate the selected objects. Ctrl+D.',
    'Delete':'Delete the selected objects. Delete.',
    'Lock':'Toggle the lock on the selected object to prevent canvas edits.',
}

class ResponsiveToolbar(QWidget):
    """Wrap whole functional groups onto additional rows as space permits."""
    def __init__(self):
        super().__init__();self.groups=[];self.rows=[];self.placement=None
        self.stack=QVBoxLayout(self);self.stack.setContentsMargins(0,0,0,0);self.stack.setSpacing(4)
        self.setSizePolicy(QSizePolicy.Policy.Ignored,QSizePolicy.Policy.Preferred)
    def add_group(self,widgets,separator=True):
        group=QWidget(self);row=QHBoxLayout(group);row.setContentsMargins(0,0,0,0);row.setSpacing(3)
        if separator:
            line=QFrame();line.setFrameShape(QFrame.Shape.VLine);line.setStyleSheet('color:#365878;')
            row.addWidget(line)
        for w in widgets:row.addWidget(w)
        group.setSizePolicy(QSizePolicy.Policy.Fixed,QSizePolicy.Policy.Fixed)
        self.groups.append(group);self.arrange()
    def refresh(self):
        # Visibility changes (notably Actual Size) can change a group's width
        # without a resize event on the toolbar itself.
        QTimer.singleShot(0,self.arrange)
    def arrange(self):
        if not self.groups:return
        width=max(self.width(),1);lines=[[]];used=0
        for group in self.groups:
            group.layout().invalidate()
            w=group.sizeHint().width()+5
            if used and used+w>width:lines.append([]);used=0
            lines[-1].append(group);used+=w
        key=tuple(tuple(self.groups.index(group) for group in line) for line in lines)
        if key==self.placement:return
        self.placement=key
        for group in self.groups:
            for row in self.rows:row.layout().removeWidget(group)
            group.setParent(self)
        for row in self.rows:self.stack.removeWidget(row);row.deleteLater()
        self.rows=[]
        for line in lines:
            row=QWidget(self);layout=QHBoxLayout(row);layout.setContentsMargins(0,0,0,0);layout.setSpacing(5)
            for group in line:layout.addWidget(group);group.show()
            layout.addStretch();self.stack.addWidget(row);self.rows.append(row)
        self.updateGeometry()
    def minimumSizeHint(self):
        return QSize(max((g.sizeHint().width() for g in self.groups),default=0),0)
    def resizeEvent(self,event):
        super().resizeEvent(event);self.arrange()

class DrawingWorkspace(QWidget):
    previewChanged=Signal()
    menuChanged=Signal(str)
    def __init__(self):
        super().__init__();self.document=DrawingDocument();self.view=DrawingView(self.document)
        self.path=None;self.clipboard=None;self.syncing=False;self.locked_selection=set();self.square=False
        self.setStyleSheet('''
          QGroupBox {border:1px solid #365878;border-radius:6px;margin-top:10px;padding-top:5px;}
          QGroupBox::title {subcontrol-origin:margin;left:8px;}
          QPushButton, QToolButton {background:#193653;color:#dceeff;border:1px solid #365878;border-radius:5px;padding:4px 7px;min-height:20px;}
          QPushButton:hover, QToolButton:hover {border-color:#19c8ff;background:#234765;}
          QToolButton:checked {background:#14558a;border-color:#19c8ff;}
          QToolButton:pressed {background:#0b4169;}
          QToolButton:disabled, QPushButton:disabled {color:#71889f;background:#10243c;border-color:#294660;}
          QLineEdit, QDoubleSpinBox, QListWidget {background:#132d49;color:#e5f3ff;border:1px solid #365878;border-radius:4px;padding:3px;min-height:19px;}
          QLineEdit:disabled, QDoubleSpinBox:disabled {color:#829ab1;background:#10243c;}
          QScrollArea, QScrollArea > QWidget > QWidget, QWidget#drawingPropertiesBody {background:#0c223d;}
          QScrollArea QScrollBar:vertical {background:#17324e;width:10px;}
          QScrollArea QScrollBar::handle:vertical {background:#365878;min-height:20px;}
        ''')
        outer=QVBoxLayout(self);outer.setContentsMargins(8,5,8,5);outer.setSpacing(5)
        self.toolbar=ResponsiveToolbar();outer.addWidget(self.toolbar)
        filebox=QWidget();fr=QHBoxLayout(filebox);fr.setContentsMargins(0,0,0,0);fr.setSpacing(3)
        self.file=QToolButton();self.file.setText('Drawing file')
        self.file.setIcon(command_icon('File'));self.file.setIconSize(QSize(22,22))
        self.file.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.file.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.file.setToolTip(TOOLTIPS['Drawing file'])
        menu=QMenu(self);menu.setToolTipsVisible(True)
        for label,fn in [('New Drawing',self.new),('Open Drawing',self.open),('Save Drawing',self.save),('Save Drawing As',lambda:self.save(True)),('Import SVG',lambda:self.import_art(False)),('Add PNG reference',lambda:self.import_art(True))]:
            action=menu.addAction(label,fn)
            action.setToolTip({'New Drawing':'Start a blank drawing.',
                'Open Drawing':'Open an existing SC4 drawing.',
                'Save Drawing':'Save the current drawing.',
                'Save Drawing As':'Save the drawing under a new name.',
                'Import SVG':'Import editable vector artwork.',
                'Add PNG reference':'Add a locked image reference.'}[label])
        self.file.setMenu(menu);fr.addWidget(self.file);self.toolbar.add_group([filebox],False)
        self.group=QButtonGroup(self);self.group.setExclusive(True);self.tool_buttons={}
        tools=[]
        for name in TOOLS:
            b=self.icon_button(name,tool_icon(name));b.setCheckable(True);b.setChecked(name=='Select')
            self.group.addButton(b);self.tool_buttons[name]=b;tools.append(b)
            b.clicked.connect(lambda _,n=name:self.view.set_tool(n))
        self.toolbar.add_group(tools)
        self.view.toolChanged.connect(lambda n:self.tool_buttons[n].setChecked(True))
        commands=[]
        self.commands={}
        for name,fn in [('Undo',self.document.history.undo),('Redo',self.document.history.redo),
                ('Clear',self.clear_objects),('Zoom Out',lambda:self.view.zoom_by(1/1.2)),
                ('Zoom In',lambda:self.view.zoom_by(1.2)),('Fit Canvas',self.view.fit_canvas),
                ('Fit Icon',lambda:fit_icon(self.document,self.square))]:
            b=self.icon_button(name);b.clicked.connect(fn);commands.append(b);self.commands[name]=b
        self.toolbar.add_group(commands)
        self.grid=QCheckBox('Grid');self.grid.setChecked(True)
        self.snap=QCheckBox('Snap');self.guide=QCheckBox('Safe Area');self.guide.setChecked(True)
        self.actual=QCheckBox('Actual Size');self.colour=QCheckBox('Preserve Colours')
        for w in (self.grid,self.snap,self.guide,self.actual,self.colour):w.setToolTip(TOOLTIPS[w.text()])
        self.actual_image=QLabel();self.actual_image.setFixedSize(48,48);self.actual_image.hide()
        # Options may wrap individually on a narrow window. Keep the actual-size
        # image with its checkbox so it never becomes detached from the option.
        self.toolbar.add_group([self.grid])
        self.toolbar.add_group([self.snap],False)
        self.toolbar.add_group([self.guide],False)
        self.toolbar.add_group([self.actual,self.actual_image],False)
        self.toolbar.add_group([self.colour],False)
        self.grid.toggled.connect(lambda v:self.guide_set('grid',v));self.snap.toggled.connect(lambda v:self.guide_set('snap',v))
        self.guide.toggled.connect(lambda v:self.guide_set('guide',v))
        self.colour.toggled.connect(self.mode_change);self.actual.toggled.connect(self.actual_image.setVisible)
        self.actual.toggled.connect(self.toolbar.refresh)
        self.splitter=QSplitter(Qt.Orientation.Horizontal);self.splitter.setChildrenCollapsible(False)
        outer.addWidget(self.splitter,1)
        self.view.setMinimumWidth(220);self.splitter.addWidget(self.view)
        objects=QGroupBox('Objects');ol=QVBoxLayout(objects);ol.setSpacing(4)
        self.list=QListWidget();self.list.setMinimumHeight(55);ol.addWidget(self.list,1)
        self.list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.list.itemSelectionChanged.connect(self.list_select);self.list.itemChanged.connect(self.list_changed)
        self.list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self.object_menu)
        self.object_buttons={}
        for specs in [
            [('Front',lambda:self.order('front')),('Forward',lambda:self.order(1)),('Backward',lambda:self.order(-1)),('Back',lambda:self.order('back'))],
            [('Copy',self.duplicate),('Delete',self.document.delete),('Lock',self.lock)]]:
            row=QHBoxLayout();row.setSpacing(2);ol.addLayout(row)
            for name,fn in specs:
                b=self.icon_button(name);b.clicked.connect(fn);row.addWidget(b);self.object_buttons[name]=b
            row.addStretch()
        objects.setMinimumWidth(172);self.splitter.addWidget(objects)
        props=QGroupBox('Properties');pl=QVBoxLayout(props);pl.setContentsMargins(5,8,5,5)
        side=QWidget();side.setObjectName('drawingPropertiesBody');form=QFormLayout(side);form.setContentsMargins(3,3,3,3);form.setSpacing(6)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        self.name=QLineEdit();self.name.setMaxLength(120);form.addRow('Name',self.name)
        self.filled=QCheckBox('Fill');self.stroked=QCheckBox('Stroke')
        self.fillbtn=QPushButton('Colour');self.strokebtn=QPushButton('Colour')
        for label,check,btn in [('Fill',self.filled,self.fillbtn),('Stroke',self.stroked,self.strokebtn)]:
            w=QWidget();r=QHBoxLayout(w);r.setContentsMargins(0,0,0,0);r.setSpacing(2)
            check.setText('');check.setToolTip('Enable '+label.lower());r.addWidget(check);r.addWidget(btn)
            form.addRow(label,w)
        self.cap=QComboBox();self.cap.addItems(['Round','Flat','Square']);form.addRow('Line cap',self.cap)
        self.join=QComboBox();self.join.addItems(['Round','Miter','Bevel']);form.addRow('Line join',self.join)
        self.cap.currentTextChanged.connect(lambda v:self.property_change({'cap':v}))
        self.join.currentTextChanged.connect(lambda v:self.property_change({'join':v}))
        self.fields={}
        for key,label,lo,hi in [('stroke_width','Stroke width',0,256),('opacity','Opacity',0,1),
                ('x','X',-100000,100000),('y','Y',-100000,100000),('width','Width',.01,100000),
                ('height','Height',.01,100000),('rotation','Rotation',-3600,3600)]:
            w=QDoubleSpinBox();w.setRange(lo,hi);w.setDecimals(2);w.setKeyboardTracking(False)
            w.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons);w.setMinimumWidth(68)
            self.fields[key]=w;form.addRow(label,w);w.editingFinished.connect(lambda k=key:self.property_number(k))
        self.name.editingFinished.connect(lambda:self.property_change({'name':self.name.text() or 'Shape'}))
        self.filled.toggled.connect(lambda v:self.property_change({'filled':v}))
        self.stroked.toggled.connect(lambda v:self.property_change({'stroked':v}))
        self.fillbtn.clicked.connect(lambda:self.choose_colour('fill'));self.strokebtn.clicked.connect(lambda:self.choose_colour('stroke'))
        scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff);scroll.setWidget(side);pl.addWidget(scroll)
        props.setMinimumWidth(205);self.splitter.addWidget(props)
        self.splitter.setStretchFactor(0,1);self.splitter.setStretchFactor(1,0);self.splitter.setStretchFactor(2,0)
        self.splitter.setSizes([520,155,225])
        self.panel_settings=QSettings('MetroCityCentre','SC4 Icon Studio')
        state=self.panel_settings.value('Draw/workspaceSplitter')
        if state:self.splitter.restoreState(state)
        self.splitter.splitterMoved.connect(lambda *_:self.panel_settings.setValue('Draw/workspaceSplitter',self.splitter.saveState()))
        self.document.selection_updated=self.sync
        self.document.changed.connect(self.document_changed)
        self.document.history.canUndoChanged.connect(self.commands['Undo'].setEnabled)
        self.document.history.canRedoChanged.connect(self.commands['Redo'].setEnabled)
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
        self.commands['Undo'].setEnabled(self.document.history.canUndo())
        self.commands['Redo'].setEnabled(self.document.history.canRedo())
    def icon_button(self,name,icon=None):
        b=QToolButton();b.setIcon(icon or command_icon(name));b.setIconSize(QSize(22,22))
        b.setFixedSize(32,32);b.setAccessibleName(name);b.setToolTip(TOOLTIPS[name])
        return b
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
                self.list.addItem(item);item.setSelected(r['id'] in ids or r['id'] in self.locked_selection)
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
            self.commands['Clear'].setEnabled(bool(self.document.data['objects']))
            self.commands['Fit Icon'].setEnabled(any(r['visible'] and 'png' not in r for r in self.document.data['objects']))
            order=[r['id'] for r in self.document.data['objects']]
            index=order.index(ids[0]) if len(ids)==1 and ids[0] in order else None
            for key,button in self.object_buttons.items():
                enabled=bool(ids)
                if key in ('Front','Forward'):enabled=index is not None and index<len(order)-1
                elif key in ('Back','Backward'):enabled=index is not None and index>0
                elif key=='Lock':enabled=bool(ids or self.locked_selection)
                button.setEnabled(enabled)
            with QSignalBlocker(self.colour):self.colour.setChecked(self.document.data['mode']=='colour')
        finally:self.syncing=False
    def list_select(self):
        if self.syncing:return
        ids=[i.data(Qt.ItemDataRole.UserRole) for i in self.list.selectedItems()]
        self.locked_selection={r['id'] for r in self.document.data['objects'] if r['locked'] and r['id'] in ids}
        self.document.select(ids)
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
        ids=[i.data(Qt.ItemDataRole.UserRole) for i in self.list.selectedItems()]
        if not ids:return
        records=[r for r in self.document.data['objects'] if r['id'] in ids]
        lock=any(not r['locked'] for r in records)
        self.locked_selection=set(ids) if lock else set()
        self.document.update(ids,{'locked':lock},'Lock objects' if lock else 'Unlock objects')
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
    def set_template(self,template):
        self.square=template=='square';self.view.square=self.square;self.view.viewport().update()
    def render(self):return render_drawing(self.document,self.square)
