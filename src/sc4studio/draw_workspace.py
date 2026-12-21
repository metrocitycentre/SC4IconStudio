"""Qt-native drawing workspace foundation. No unimplemented tool is enabled."""
from dataclasses import dataclass,field
from PySide6.QtCore import Qt,QRectF
from PySide6.QtGui import QPen,QColor,QUndoStack,QPainter
from PySide6.QtWidgets import (QWidget,QGraphicsScene,QGraphicsView,QVBoxLayout,QHBoxLayout,
    QLabel,QPushButton,QGroupBox,QFormLayout,QCheckBox)

@dataclass
class DrawingDocument:
    scene:QGraphicsScene=field(default_factory=QGraphicsScene)
    history:QUndoStack=field(default_factory=QUndoStack)
    def __post_init__(self):self.scene.setSceneRect(0,0,100,100)

class DrawingView(QGraphicsView):
    def __init__(self,document):
        super().__init__(document.scene);self.grid=True;self.snap=True
        self.setMinimumSize(160,140);self.setBackgroundBrush(QColor('#142d4b'))
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff);self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    def resizeEvent(self,event):
        super().resizeEvent(event)
        self.fitInView(self.sceneRect().adjusted(-4,-4,4,4),Qt.AspectRatioMode.KeepAspectRatio)
    def drawBackground(self,p,rect):
        super().drawBackground(p,rect);p.fillRect(self.sceneRect(),QColor('#10243c'))
        if self.grid:
            p.setPen(QPen(QColor('#294664'),0))
            for x in range(0,101,10):
                p.drawLine(x,0,x,100);p.drawLine(0,x,100,x)

class DrawingWorkspace(QWidget):
    def __init__(self):
        super().__init__();self.document=DrawingDocument();self.view=DrawingView(self.document)
        self.setStyleSheet('''
            QPushButton:disabled { background: #17324e; color: #a1b4c9;
                border: 1px solid #365878; border-radius: 5px; padding: 5px 9px; }
            QGroupBox { border: 1px solid #365878; border-radius: 7px;
                margin-top: 12px; padding-top: 6px; }
            QGroupBox::title { subcontrol-origin: margin; left: 8px; }
        ''')
        outer=QVBoxLayout(self);outer.setContentsMargins(12,12,12,12)
        outer.addWidget(QLabel('Drawing workspace · foundation'))
        row=QHBoxLayout();outer.addLayout(row,1)
        tools=QGroupBox('Tools');tl=QVBoxLayout(tools)
        select=QPushButton('Select / move');select.setCheckable(True);select.setChecked(True);tl.addWidget(select)
        select.setEnabled(False)  # There are no drawable objects in this release.
        for name in ('Pen','Line','Rectangle','Ellipse'):
            b=QPushButton(name);b.setEnabled(False);b.setToolTip('Planned for a future release');tl.addWidget(b)
        tl.addWidget(QLabel('Tools planned'));tl.addStretch();row.addWidget(tools)
        row.addWidget(self.view,1)
        props=QGroupBox('Properties');form=QFormLayout(props)
        for name in ('Fill','Stroke','Position','Dimensions','Rotation'):
            label=QLabel('—');form.addRow(name,label)
        row.addWidget(props)
        bottom=QHBoxLayout();outer.addLayout(bottom)
        grid=QCheckBox('Grid');grid.setChecked(True);grid.toggled.connect(self.toggle_grid);bottom.addWidget(grid)
        snap=QCheckBox('Snap');snap.setChecked(True);snap.setEnabled(False);snap.setToolTip('Available when drawing tools are implemented');bottom.addWidget(snap)
        for name in ('Undo','Redo'):
            b=QPushButton(name);b.setEnabled(False);bottom.addWidget(b)
        bottom.addStretch()
    def toggle_grid(self,value):self.view.grid=value;self.view.viewport().update()

def export_drawing(document):
    """Future adapter entry point for scene objects; empty documents cannot export."""
    if not document.scene.items():raise ValueError('The drawing is empty.')
    raise NotImplementedError('Drawing export is planned for a future release.')
