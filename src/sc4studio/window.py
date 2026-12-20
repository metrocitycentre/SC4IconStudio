"""Responsive Metropolitan workspace. All controls are live Qt widgets."""
from PySide6.QtCore import Qt,Signal,QSignalBlocker,QSize,QRectF
from PySide6.QtGui import QIcon,QPainter,QColor,QPen,QFont,QLinearGradient,QAction
from PySide6.QtWidgets import (QMainWindow,QWidget,QLabel,QLineEdit,QComboBox,QTabWidget,
 QVBoxLayout,QHBoxLayout,QGridLayout,QScrollArea,QCompleter,QToolButton,QPushButton,
 QCheckBox,QMessageBox,QSizePolicy,QTabBar)
from .theme import STYLE,GlowButton,MetroCombo,ASSETS,EDGE,PANEL,CYAN,TEXT,MUTED,pil_pixmap
from .presentation import Header,Sidebar,StatusBar,GamePreview,Toggle,Help,caption
from .categories import CATEGORIES,palette_for
from .engine import CATALOG,thumbnail
from .workflows import Workflows
from .discovery import Discovery,PAGE_SIZE

TABS_STYLE="""
QMainWindow, QWidget#studioRoot {background:#06152B;}
QTabWidget::pane {background:#0A2040;border:1px solid #32618E;border-radius:9px;top:-1px;border-top:0px;}
QTabBar::tab {background:#173552;color:#b6c9dd;border:1px solid #32618e;border-bottom:none;
 border-top-left-radius:9px;border-top-right-radius:9px;padding:10px 12px;min-height:26px;}
QTabBar::tab:selected {background:#0A2040;color:#f4f8ff;border:1px solid #19c8ff;border-bottom:0px;font-weight:bold;}
QTabBar::tab:hover:!selected {background:#24557f;color:white;}
"""
def layout_col(widget,margin=0,spacing=8):
    l=QVBoxLayout(widget);l.setContentsMargins(margin,margin,margin,margin);l.setSpacing(spacing);return l
def row(): 
    l=QHBoxLayout();l.setSpacing(8);return l
def action(text,fn,glyph=None):
    b=GlowButton(text);b.glyph=glyph;b.setMinimumHeight(36);b.setMinimumWidth(b.fontMetrics().horizontalAdvance(text)+(42 if glyph else 32));b.clicked.connect(fn);return b
def icon(name):return QIcon(str(ASSETS/'theme'/(name+'.svg')))

class FullTabBar(QTabBar):
    def sizeHint(self):
        size=super().sizeHint()
        if self.parentWidget():size.setWidth(max(size.width(),self.parentWidget().width()-4))
        return size

class PaletteSelector(QWidget):
    changed=Signal()
    def __init__(self):
        super().__init__();r=row();self.setLayout(r)
        a=QWidget();al=layout_col(a,0,3);al.addWidget(caption('Main Menu','main'))
        self.main=MetroCombo();self.main.addItem('Select a Main Menu');self.main.addItems([c.name for c in CATEGORIES]);al.addWidget(self.main)
        b=QWidget();bl=layout_col(b,0,3);bl.addWidget(caption('Submenu','sub'))
        self.sub=MetroCombo();bl.addWidget(self.sub);r.addWidget(a,1);r.addWidget(b,1)
        self.populate();self.main.currentIndexChanged.connect(self.main_changed)
        self.sub.currentIndexChanged.connect(lambda _:self.changed.emit())
    def populate(self):
        with QSignalBlocker(self.sub):
            self.sub.clear();self.sub.addItem('Select an Icon Type')
            m=self.main.currentIndex()-1
            if m>=0:self.sub.addItems([s[0] for s in CATEGORIES[m].submenus])
    def main_changed(self,_):self.populate();self.changed.emit()
    def value(self):
        m,s=self.main.currentIndex()-1,self.sub.currentIndex()-1
        return (m,s) if m>=0 and s>=0 else None
    def palette(self):
        v=self.value()
        return palette_for(*v) if v else None
    def restore(self,main,sub):
        names=[c.name for c in CATEGORIES]
        if main in names:
            self.main.setCurrentIndex(names.index(main)+1)
            subs=[s[0] for s in CATEGORIES[names.index(main)].submenus]
            if sub in subs:self.sub.setCurrentIndex(subs.index(sub)+1)

class FourPreview(QWidget):
    def __init__(self):
        super().__init__();self.image=None;self.setMinimumHeight(120)
    def set_image(self,im):self.image=pil_pixmap(im) if im else None;self.update()
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r=QRectF(self.rect()).adjusted(2,2,-2,-2);p.setPen(QPen(QColor(EDGE),1));p.setBrush(QColor(PANEL));p.drawRoundedRect(r,8,8)
        inner=r.adjusted(8,8,-8,-26);p.save();p.setClipRect(inner)
        for y in range(int(inner.top()),int(inner.bottom())+8,8):
            for x in range(int(inner.left()),int(inner.right())+8,8):
                p.fillRect(x,y,8,8,QColor('#213645' if ((x-int(inner.left()))//8+(y-int(inner.top()))//8)%2 else '#172836'))
        if self.image:
            w=min(inner.width(),inner.height()*4);h=w/4
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,False)
            p.drawPixmap(QRectF(inner.center().x()-w/2,inner.center().y()-h/2,w,h),self.image,QRectF(self.image.rect()))
        p.restore();p.setPen(QColor(TEXT))
        for i,t in enumerate(('Disabled','Normal','Active','Highlighted')):
            p.drawText(QRectF(r.left()+i*r.width()/4,r.bottom()-25,r.width()/4,24),Qt.AlignmentFlag.AlignCenter,t)

class CandidateBox(QWidget):
    selected=Signal(int)
    def __init__(self):
        super().__init__();self.buttons=[];l=layout_col(self,0,4);l.addWidget(caption('Generated candidates','candidates'))
        r=row();l.addLayout(r)
        for i in range(3):
            b=QPushButton('');b.setCheckable(True);b.setMinimumSize(70,78);b.setIconSize(QSize(68,68));b.setStyleSheet('QPushButton {background:#102d50;border:1px solid #32618e;border-radius:8px;} QPushButton:checked,QPushButton:focus {border:2px solid #19c8ff;}')
            b.setAccessibleName('Candidate '+str(i+1));b.clicked.connect(lambda checked=False,n=i:self.selected.emit(n))
            r.addWidget(b);self.buttons.append(b)
        self.set_candidates([],None)
    def set_candidates(self,images,selected):
        for i,b in enumerate(self.buttons):
            b.setVisible(i<len(images));b.setChecked(i==selected)
            if i<len(images):b.setIcon(QIcon(pil_pixmap(images[i])));b.setText('')

class StudioWindow(Discovery,Workflows,QMainWindow):
    def __init__(self):
        super().__init__();self.setWindowTitle('SC4 Icon Studio — v0.4.0 RC')
        self.setWindowIcon(QIcon(str(ASSETS/'theme/mcc-studio.ico')))
        self.setMinimumSize(1050,740);self.resize(1440,940);self.setStyleSheet(STYLE+TABS_STYLE)
        self.page=0;self.page_index=0;self.results=[];self.icon=None;self.online_selected=None
        self.tiles=[];self.current_image=None
        self.build_menu();self.build_ui();self.init_workflows()
        self.palette_search.restore(self.settings.selected_menu,self.settings.selected_sub)
        self.init_discovery();self.refresh(True)
    def build_menu(self):
        f=self.menuBar().addMenu('File');f.addAction('Settings',lambda:self.dialog('Settings'));f.addSeparator();f.addAction('Exit',self.close)
        h=self.menuBar().addMenu('Help');h.addAction('Support',lambda:self.dialog('Report a Problem'))
        h.addAction('Report a Problem',lambda:self.dialog('Report a Problem'));h.addSeparator()
        h.addAction('About',lambda:self.dialog('About'));h.addAction('Recheck online services',self.check_connection)
    def build_ui(self):
        root=QWidget();root.setObjectName('studioRoot');self.setCentralWidget(root);outer=layout_col(root,0,0);outer.addWidget(Header())
        body=row();body.setContentsMargins(12,10,12,10);outer.addLayout(body,1)
        side=Sidebar();body.addWidget(side)
        sl=layout_col(side,4,8)
        for name,g in [('Settings','settings'),('Report a Problem','mail'),('About','info'),('Exit','exit')]:
            if name=='Exit':sl.addSpacing(8)
            sl.addWidget(action(name,lambda checked=False,n=name:self.close() if n=='Exit' else self.dialog(n),g))
        sl.addStretch()
        main=QWidget();body.addWidget(main,1);ml=layout_col(main,0,8)
        self.tabs=QTabWidget();self.tabs.setTabBar(FullTabBar());self.tabs.setDocumentMode(False);self.tabs.tabBar().setExpanding(True);ml.addWidget(self.tabs,1)
        self.build_search();self.build_import();self.build_generate()
        self.tabs.currentChanged.connect(self.switch)
        self.build_preview();ml.addWidget(self.preview_panel);outer.addWidget(self.build_status())
    def build_status(self):
        self.status=StatusBar();return self.status
    def build_search(self):
        w=QWidget();l=layout_col(w,12,7)
        self.palette_search=PaletteSelector();l.addWidget(self.palette_search)
        self.palette_search.changed.connect(self.search_palette_changed)
        r=row();l.addLayout(r,0)
        col=QWidget();cl=layout_col(col,0,3);cl.addWidget(caption('Search or Select an Icon Type','search'))
        self.search=MetroCombo();self.search.setEditable(True);self.search.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.search.addItems(CATALOG['names']);self.search.setCurrentIndex(-1)
        self.search.lineEdit().setPlaceholderText('Search built-in and online icons…')
        self.search.lineEdit().setClearButtonEnabled(True)
        comp=QCompleter(CATALOG['names'],self.search);comp.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        comp.setFilterMode(Qt.MatchFlag.MatchContains);comp.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.search.setCompleter(comp);cl.addWidget(self.search);r.addWidget(col,1)
        self.count=QLabel('');self.count.setMinimumWidth(145);r.addWidget(self.count)
        self.prev=action('‹ Previous',lambda:self.turn(-1));self.next=action('Next ›',lambda:self.turn(1))
        r.addWidget(self.prev);r.addWidget(self.next)
        self.search.lineEdit().returnPressed.connect(lambda:self.search_online())
        r=row();l.addLayout(r);self.online_toggle=Toggle('Include Online Results');r.addWidget(self.online_toggle)
        r.addWidget(Help('online'));self.online_state=QLabel('Checking service…');r.addWidget(self.online_state);r.addStretch()
        self.source_button=action('Source & license',self.show_source);r.addWidget(self.source_button);r.addWidget(Help('source'))
        grid=QGridLayout();grid.setSpacing(6);l.addLayout(grid,1)
        for i in range(PAGE_SIZE):
            b=GlowButton('',kind='tile');b.setMinimumHeight(42);b.setMaximumHeight(58);b.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding)
            b.setIconSize(QSize(32,32));b.clicked.connect(lambda checked=False,k=i:self.select_tile(k))
            grid.addWidget(b,i//5,i%5);self.tiles.append(b)
        for c in range(5):grid.setColumnStretch(c,1)
        for n in range(4):grid.setRowStretch(n,0)
        grid.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.tabs.addTab(w,icon('search'),'Search for an Icon')
    def build_import(self):
        w=QWidget();l=layout_col(w,12,8)
        self.palette_import=PaletteSelector();l.addWidget(self.palette_import)
        self.palette_import.changed.connect(lambda:self.refresh_preview())
        l.addWidget(caption('Import Image','import'))
        r=row();l.addLayout(r);self.ipath=QLineEdit();self.ipath.setReadOnly(True);r.addWidget(self.ipath,1)
        r.addWidget(action('Browse…',self.browse,'folder'))
        r=row();l.addLayout(r)
        for name,fn in [('Import',self.import_file),('Delete',self.delete_import),('Trace Image',self.trace_import)]:
            r.addWidget(action(name,fn))
        r.addWidget(Help('trace'));r.addStretch()
        r=row();l.addLayout(r);self.keep=QCheckBox('Keep Imported Colours');r.addWidget(self.keep);r.addWidget(Help('colours'));r.addStretch()
        r=row();l.addLayout(r,1)
        self.original=self.image_box(r,'Original');self.processed=self.image_box(r,'Processed')
        l.addWidget(QLabel('Import tips  ·  Use a simple silhouette with strong contrast and a transparent background. Fine details may disappear.'))
        self.tabs.addTab(w,icon('image'),'Import an Icon')
    def image_box(self,r,title):
        w=QWidget();l=layout_col(w,0,3);l.addWidget(QLabel(title));a=QLabel('No image')
        a.setAlignment(Qt.AlignmentFlag.AlignCenter);a.setMinimumSize(110,90)
        a.setStyleSheet('background:#102d50;border:1px solid #32618e;border-radius:9px;')
        l.addWidget(a,1);r.addWidget(w,1);return a
    def build_generate(self):
        w=QWidget();l=layout_col(w,12,8)
        self.palette_generate=PaletteSelector();l.addWidget(self.palette_generate)
        l.addWidget(caption('Generation Prompt','prompt'))
        self.prompt=QLineEdit();self.prompt.setPlaceholderText('Describe one recognizable icon');self.prompt.setMaxLength(300);l.addWidget(self.prompt)
        r=row();l.addLayout(r);self.generate_button=action('Generate',self.generate_icon,'sparkle')
        self.cancel_generate=action('Cancel',self.cancel_generation);self.cancel_generate.hide()
        self.clear_candidates=action('Clear candidates',self.clear_generated)
        r.addWidget(self.generate_button);r.addWidget(self.cancel_generate);r.addWidget(self.clear_candidates);r.addStretch()
        r=row();l.addLayout(r,1)
        tips=QWidget();tl=layout_col(tips,0,5);tl.addWidget(QLabel('Prompt tips'))
        tip=QLabel('• Use 3–4 clear keywords.\n• Choose a simple, recognizable object.\n• Avoid landmarks, text and tiny details.');tip.setWordWrap(True);tl.addWidget(tip);tl.addStretch()
        r.addWidget(tips,1)
        from .window import CandidateBox
        self.candidate_box=CandidateBox();self.candidate_box.selected.connect(self.select_candidate)
        r.addWidget(self.candidate_box,1)
        self.tabs.addTab(w,icon('sparkle'),'Generate an Icon')
    def build_preview(self):
        panel=QWidget();l=layout_col(panel,0,0)
        r=row();l.addLayout(r)
        self.preview_tabs=QTabWidget();self.preview_tabs.setMinimumHeight(170);self.preview_tabs.setMaximumHeight(245)
        self.preview=FourPreview();self.game=GamePreview()
        self.preview_tabs.addTab(self.preview,'Four-State Preview');self.preview_tabs.addTab(self.game,'In-Game Preview')
        r.addWidget(self.preview_tabs,1)
        actions=QWidget();al=layout_col(actions,0,5);actions.setMinimumWidth(175);actions.setMaximumWidth(245)
        self.refresh_button=action('Refresh preview',self.refresh_preview,'refresh')
        self.save_button=action('Save PNG',self.save_png,'save')
        for b in (self.refresh_button,self.save_button,action('Open Output Folder',self.open_output,'folder')):al.addWidget(b)
        al.addStretch();r.addWidget(actions);self.preview_tabs.currentChanged.connect(lambda _:self.game.reset())
        r=row();l.addLayout(r);r.addWidget(QLabel('Four states'));r.addWidget(Help('four'));r.addWidget(QLabel('In-game'));r.addWidget(Help('game'))
        self.disabled_demo=QCheckBox('Disabled demonstration');self.disabled_demo.toggled.connect(self.game.set_disabled)
        self.reset_game=action('Reset preview',self.reset_preview);r.addWidget(self.disabled_demo);r.addWidget(self.reset_game);r.addStretch()
        self.preview_tabs.currentChanged.connect(lambda n:(self.disabled_demo.setVisible(n==1),self.reset_game.setVisible(n==1)))
        self.disabled_demo.hide();self.reset_game.hide()
        self.preview_panel=panel
    def reset_preview(self):self.disabled_demo.setChecked(False);self.game.reset()
    def switch(self,n):
        self.page=n
        if hasattr(self,'settings'):self.log.info('Tab changed tab=%s',n);self.refresh_preview()
    def search_palette_changed(self):
        if hasattr(self,'settings'):
            v=self.palette_search.value()
            self.settings.selected_menu=CATEGORIES[v[0]].name if v else ''
            self.settings.selected_sub=CATEGORIES[v[0]].submenus[v[1]][0] if v else ''
            try:self.settings.save()
            except OSError:self.log.warning('Palette preference could not be saved')
        self.refresh(True)
    def available(self):
        v=self.palette_search.value()
        if not v:return range(len(CATALOG['names']))
        m,s=v;cat=CATEGORIES[m]
        return cat.submenus[s][1]
    def refresh(self,reset=False):
        if not hasattr(self,'tiles') or not self.tiles:return
        if reset:self.page_index=0
        words=self.search.currentText().casefold().split()
        ids=[i for i in self.available() if all(w in CATALOG['names'][i].casefold() for w in words)]
        self.results=ids+list(self.online_results if hasattr(self,'online_results') else [])
        if self.icon is not None and self.icon not in ids:self.icon=None
        pages=max(1,(len(self.results)+PAGE_SIZE-1)//PAGE_SIZE);self.page_index=min(self.page_index,pages-1)
        self.count.setText(f'{len(self.results)} results · {self.page_index+1} / {pages}')
        self.prev.setEnabled(self.page_index>0);self.next.setEnabled(self.page_index+1<pages)
        pal=self.palette_search.palette() or (0,0)
        for k,b in enumerate(self.tiles):
            pos=self.page_index*PAGE_SIZE+k
            if pos>=len(self.results):b.hide();continue
            item=self.results[pos];b.show()
            if isinstance(item,int):
                name=CATALOG['names'][item];b.setText(name);b.setToolTip(name+' · Built-in')
                b.setIcon(QIcon(pil_pixmap(thumbnail(*pal,item))))
                b.set_selected(item==self.icon and self.online_selected is None)
            else:
                meta=self.online_meta.get(item,{})
                lic=meta.get('license') or 'License information unavailable'
                b.setText(item.split(':')[1]+' · Iconify')
                b.setToolTip(f"{item}\n{meta.get('collection') or item.split(':')[0]}\n{lic}\n{meta.get('license_url','')}")
                sprite=self.online_images.get(item)
                if sprite:
                    from .engine import render_sprite
                    b.setIcon(QIcon(pil_pixmap(render_sprite(*pal,sprite).crop((44,0,88,44)))))
                else:b.setIcon(icon('image'))
                b.set_selected(item==self.online_selected)
        self.source_button.setEnabled(self.online_selected is not None or self.icon is not None)
        if hasattr(self,'settings') and self.page==0:self.refresh_preview()
    def select_tile(self,k):
        pos=self.page_index*PAGE_SIZE+k
        if pos>=len(self.results):return
        item=self.results[pos]
        if isinstance(item,int):self.icon=item;self.online_selected=None
        else:self.online_selected=item;self.icon=None;self.load_online(item)
        self.log.info('Icon selected source=%s','built-in' if isinstance(item,int) else 'Iconify')
        self.refresh()
    def turn(self,n):self.page_index+=n;self.refresh()
    def show_source(self):
        if not self.online_selected:
            if self.icon is not None:QMessageBox.information(self,'Icon source and license',CATALOG['names'][self.icon]+"\nBuilt-in · Panda's Circle Template reference artwork.\nLicense information unavailable")
            return
        m=self.online_meta.get(self.online_selected,{})
        QMessageBox.information(self,'Icon source and license','\n'.join([
            self.online_selected,'Collection: '+(m.get('collection') or self.online_selected.split(':')[0]),
            'Author: '+(m.get('author') or 'Unavailable'),'License: '+(m.get('license') or 'License information unavailable'),
            m.get('license_url',''),m.get('source','')]))
    def browse(self):
        from PySide6.QtWidgets import QFileDialog
        path,_=QFileDialog.getOpenFileName(self,'Select an image','','Images (*.png *.jpg *.jpeg *.gif)')
        if path:self.ipath.setText(path)
    def make_dialog(self,name):
        from . import dialogs
        return dialogs.about(self) if name=='About' else dialogs.settings(self) if name=='Settings' else dialogs.ReportPreview(self)
    def dialog(self,name):self.make_dialog(name).exec()
