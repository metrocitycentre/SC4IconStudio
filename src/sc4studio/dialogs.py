"""Metropolitan dialog prototypes. Reporting remains local and non-operational."""
import random
from PySide6.QtCore import Qt, QRectF, QSize
from PySide6.QtGui import QPainter, QColor, QIcon, QPixmap, QFont, QLinearGradient, QRadialGradient, QPen
from PySide6.QtWidgets import (QDialog,QWidget,QLabel,QVBoxLayout,QHBoxLayout,QGridLayout,
    QLineEdit,QTextEdit,QComboBox,QCheckBox,QStackedWidget,QScrollArea,QPushButton,QFrame,
    QApplication,QSizePolicy)
from .theme import ASSETS, STYLE, GlowButton, art, TEXT, MUTED, EDGE, CYAN

ICON=ASSETS/'theme/mcc-studio.ico'

class DialogBanner(QWidget):
    def __init__(self,title,subtitle):
        super().__init__();self.title=title;self.subtitle=subtitle
        self.setMinimumHeight(105)
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        g=QLinearGradient(0,0,0,self.height());g.setColorAt(0,QColor('#12365D'));g.setColorAt(1,QColor('#06152B'))
        p.fillRect(self.rect(),g)
        glow=QRadialGradient(self.width()*.78, self.height(),self.width()*.45)
        glow.setColorAt(0,QColor(55,80,180,100));glow.setColorAt(1,QColor(55,80,180,0));p.fillRect(self.rect(),glow)
        banner=art('banner.png');p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        w=min(self.width()*.40,self.height()*banner.width()/banner.height())
        h=w*banner.height()/banner.width()
        p.drawPixmap(QRectF(self.width()-w-12,self.height()-h,w,h),banner,QRectF(banner.rect()))
        p.drawPixmap(17,14,76,76,QIcon(str(ICON)).pixmap(96,96))
        p.setPen(QColor(TEXT));p.setFont(QFont('Segoe UI',21,QFont.Weight.Bold))
        p.drawText(104,44,self.title)
        p.setFont(QFont('Segoe UI',10));p.setPen(QColor(MUTED));p.drawText(105,70,self.subtitle)
        p.setPen(QPen(QColor(EDGE),1));p.drawLine(0,self.height()-1,self.width(),self.height())

def button(text,fn=None,glyph=None):
    b=GlowButton(text);b.glyph=glyph;b.setMinimumHeight(40)
    b.setMinimumWidth(b.fontMetrics().horizontalAdvance(text)+32+(36 if glyph else 0))
    if fn:b.clicked.connect(fn)
    return b

def label(text,muted=False):
    w=QLabel(text)
    if muted:w.setStyleSheet('color: #B6C9DD;')
    return w

class MetroDialog(QDialog):
    def __init__(self,parent,title,subtitle):
        super().__init__(parent);self.setWindowTitle(title);self.setWindowIcon(QIcon(str(ICON)))
        self.setStyleSheet(STYLE+'QDialog, QScrollArea { background: #06152B; }')
        self.outer=QVBoxLayout(self);self.outer.setContentsMargins(0,0,0,0);self.outer.setSpacing(0)
        self.outer.addWidget(DialogBanner(title,subtitle))
        self.body=QWidget();self.content=QVBoxLayout(self.body)
        self.content.setContentsMargins(24,18,24,18);self.content.setSpacing(12)
        self.outer.addWidget(self.body)

class EggWindow(QDialog):
    """Borderless, screen-constrained photo viewer."""
    def __init__(self,parent):
        super().__init__(parent,Qt.WindowType.Dialog|Qt.WindowType.FramelessWindowHint)
        self.setModal(True)
        files=sorted((ASSETS/'easter-egg').glob('*.webp'))
        self.image_path=random.choice(files)
        self.pix=QPixmap(str(self.image_path))
        available=(parent.screen() or QApplication.primaryScreen()).availableGeometry().size()
        size=self.pix.size().scaled(available,Qt.AspectRatioMode.KeepAspectRatio)
        if size.width()>self.pix.width():size=self.pix.size()
        self.setFixedSize(size)
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        p.drawPixmap(QRectF(self.rect()),self.pix,QRectF(self.pix.rect()))
    def mousePressEvent(self,event):self.accept()

class HiddenTrigger(QPushButton):
    def __init__(self,parent):
        super().__init__('',parent);self.setFlat(True);self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setStyleSheet('QPushButton, QPushButton:hover, QPushButton:pressed { background:transparent; border:none; }')
        self.clicked.connect(self.open_egg)
    def open_egg(self):EggWindow(self.window()).exec()

def settings(parent):
    d=MetroDialog(parent,'Settings','Configure SC4 Icon Studio')
    d.resize(630,430);c=d.content
    c.addWidget(label('PNG output folder'))
    row=QHBoxLayout();row.addWidget(QLineEdit('SC4 Icon Studio/Icons'),1);row.addWidget(button('Browse…',glyph='folder'));c.addLayout(row)
    c.addWidget(label('Local AI'));c.addWidget(label('Ollama status will appear in the functional build.',True))
    c.addWidget(button('Reinstall / Update Ollama'));c.addWidget(QCheckBox('Enable Log'))
    c.addStretch();row=QHBoxLayout();row.addStretch()
    save=button('Save');save.setEnabled(False);row.addWidget(save);row.addWidget(button('Cancel',d.reject));c.addLayout(row)
    return d

def about(parent):
    d=MetroDialog(parent,'About SC4 Icon Studio','Application information')
    d.resize(570,405);c=d.content
    c.addWidget(label('SC4 Icon Studio  ·  v0.4.0 prototype  ·  19 Dec 2026'))
    c.addWidget(label("Create Maxis-inspired four-state menu icons\nBased on Panda's Circle Template",True))
    links=QLabel('<a style="color:#19C8FF" href="https://metrocitycentre.github.io/">License</a>  ·  <a style="color:#19C8FF" href="https://metrocitycentre.github.io/">Support</a>')
    links.setOpenExternalLinks(True);c.addWidget(links);c.addWidget(label('Developed by',True))
    word=QLabel();word.setPixmap(art('wordmark.png').scaledToWidth(270,Qt.TransformationMode.SmoothTransformation))
    word.setStyleSheet('background:#F4F8FF; padding:5px; border-radius:4px;');word.setFixedSize(290,45)
    c.addWidget(word)
    # Intentionally invisible region beneath the chain-link portion of the wordmark.
    target=QWidget();target.setFixedSize(290,14)
    trigger=HiddenTrigger(target);trigger.setGeometry(5,0,35,13);d.egg_trigger=trigger
    c.addWidget(target)
    c.addStretch();row=QHBoxLayout();row.addStretch();row.addWidget(button('Close',d.accept));c.addLayout(row)
    return d

class DiagnosticCard(QFrame):
    def __init__(self,title,description,glyph):
        super().__init__();self.setStyleSheet('QFrame {background:#102D50; border:1px solid #32618E; border-radius:8px;} QCheckBox {background:transparent; border:none;} QLabel {background:transparent; border:none;}')
        row=QHBoxLayout(self);row.setContentsMargins(12,10,12,10)
        icon=QLabel();icon.setPixmap(QIcon(str(ASSETS/'theme'/(glyph+'.svg'))).pixmap(28,28));row.addWidget(icon)
        col=QVBoxLayout();col.setSpacing(3);col.addWidget(label(title));col.addWidget(label(description,True));row.addLayout(col,1)
        self.check=QCheckBox();self.check.setAccessibleName(title);row.addWidget(self.check)

class ReportPreview(MetroDialog):
    """Reusable three-stage visual wizard. No data is sent or verified."""
    def __init__(self,parent):
        super().__init__(parent,'Report a Problem','Help make SC4 Icon Studio better')
        self.resize(1120,760);self.setMinimumSize(850,600)
        self.content.setContentsMargins(16,16,16,16);self.content.setSpacing(10)
        row=QHBoxLayout();row.setSpacing(16);self.content.addLayout(row,1)
        nav=QVBoxLayout();nav.setSpacing(10);row.addLayout(nav)
        self.nav=[];self.stack=QStackedWidget();row.addWidget(self.stack,1)
        for n,name in enumerate(('Issue Details','System & Logs','Review & Submit')):
            b=button(name,lambda checked=False,i=n:self.stage(i),('info','save','mail')[n]);b.setMinimumWidth(195)
            nav.addWidget(b);self.nav.append(b)
        nav.addStretch()
        city=QLabel();city.setPixmap(art('sidebar.png').scaledToWidth(195,Qt.TransformationMode.SmoothTransformation))
        nav.addWidget(city);nav.addWidget(label('SC4 Icon Studio  ·  v0.4.0',True))
        self.stack.addWidget(self.details());self.stack.addWidget(self.diagnostic());self.stack.addWidget(self.review())
        footer=QHBoxLayout();footer.addStretch()
        self.back=button('Back',lambda:self.stage(max(0,self.stack.currentIndex()-1)))
        self.next=button('Next: System & Logs',lambda:self.stage(min(2,self.stack.currentIndex()+1)))
        footer.addWidget(self.back);footer.addWidget(self.next);footer.addWidget(button('Cancel',self.reject))
        self.content.addLayout(footer);self.stage(0)
    def page(self,title):
        w=QWidget();l=QVBoxLayout(w);l.setContentsMargins(18,14,18,14);l.setSpacing(8)
        w.setStyleSheet('QWidget { background:#0A2040; }')
        h=label(title);f=h.font();f.setPointSize(17);f.setBold(True);h.setFont(f);l.addWidget(h)
        return w,l
    def details(self):
        w,l=self.page('Issue Details')
        l.addWidget(label('Issue type *'))
        types=QHBoxLayout();self.types=[]
        for name in ('Bug Report','Feature Request','Question','Other'):
            b=button(name,lambda checked=False,n=name:self.select_type(n));types.addWidget(b);self.types.append(b)
        l.addLayout(types);self.select_type('Bug Report')
        grid=QGridLayout();grid.setHorizontalSpacing(12);grid.setVerticalSpacing(6)
        self.fields={}
        specs=[('Title *','Brief, descriptive title',False),('Severity','',False),
               ('Description *','Tell us what happened',True),('Steps to reproduce','How can we reproduce it?',True),
               ('Expected result','What did you expect?',True),('Actual result','What happened?',True),
               ('Email *','Your email address',False),('Display name','Optional',False),
               ('GitHub username','Optional',False),('Simtropolis username','Optional',False)]
        for i,(name,placeholder,multi) in enumerate(specs):
            r,c=divmod(i,2);cell=QVBoxLayout();cell.setSpacing(3);cell.addWidget(label(name))
            if name=='Severity':
                field=QComboBox();field.addItems(['Low','Normal','High','Critical']);field.setCurrentIndex(1)
            else:
                field=QTextEdit() if multi else QLineEdit();field.setPlaceholderText(placeholder)
                if multi:field.setFixedHeight(62)
            self.fields[name]=field;cell.addWidget(field);grid.addLayout(cell,r,c)
        l.addLayout(grid);l.addStretch()
        scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(w);scroll.setFrameShape(QFrame.Shape.NoFrame)
        return scroll
    def select_type(self,name):
        self.issue_type=name
        for b in self.types:b.set_selected(b.text()==name)
    def diagnostic(self):
        w,l=self.page('System & Logs')
        l.addWidget(label('Choose what to include. Review diagnostic information before sharing.',True))
        self.cards=[]
        for title,desc,glyph in [
          ('System details','Windows and application version information.','info'),
          ('Application logs','Recent diagnostic messages from this session.','save'),
          ('Application screenshot','A capture of the application window.','image'),
          ('Supporting attachments','Files you choose to include with the report.','folder')]:
            card=DiagnosticCard(title,desc,glyph);self.cards.append(card);l.addWidget(card)
        l.addWidget(label('Visual preview only · capture and attachment handling are planned for Phase D.',True))
        l.addStretch();return w
    def review(self):
        w,l=self.page('Review & Submit')
        l.addWidget(label('Report summary'))
        self.summary=QTextEdit();self.summary.setReadOnly(True);self.summary.setMinimumHeight(110);l.addWidget(self.summary)
        l.addWidget(label('Included diagnostics & attachments'))
        self.attachments=label('No attachments selected.',True);l.addWidget(self.attachments)
        l.addWidget(QCheckBox('I have reviewed the report and acknowledge the privacy notice.'))
        notice=DiagnosticCard('Verification and email confirmation',
            'Unavailable in this prototype. A connected service will verify submissions.','mail')
        notice.check.hide();l.addWidget(notice);l.addStretch();return w
    def stage(self,i):
        self.stack.setCurrentIndex(i)
        for n,b in enumerate(self.nav):b.set_selected(n==i)
        if self.isVisible():self.nav[i].setFocus()
        self.back.setVisible(i>0)
        title=('Next: System & Logs','Next: Review & Submit','Send Report')[i]
        self.next.setText(title);self.next.setMinimumWidth(self.next.fontMetrics().horizontalAdvance(title)+32)
        self.next.setEnabled(i<2)
        if i==2:
            values=[]
            for key,field in self.fields.items():
                value=field.currentText() if isinstance(field,QComboBox) else field.toPlainText() if isinstance(field,QTextEdit) else field.text()
                values.append(key+': '+(value or '—'))
            self.summary.setPlainText(self.issue_type+'\n'+'\n'.join(values))
            names=[c.accessibleName() for card in self.cards for c in [card.check] if c.isChecked()]
            self.attachments.setText(', '.join(names) if names else 'No attachments selected.')
