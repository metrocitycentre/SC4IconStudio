"""Responsive Metropolitan workspace. All controls are live Qt widgets."""
from PySide6.QtCore import Qt,Signal,QSignalBlocker,QSize,QRectF
from PySide6.QtGui import QIcon,QPainter,QColor,QPen,QFont,QLinearGradient,QAction
from PySide6.QtWidgets import (QMainWindow,QWidget,QLabel,QLineEdit,QComboBox,QTabWidget,
 QVBoxLayout,QHBoxLayout,QGridLayout,QScrollArea,QToolButton,QPushButton,
 QCheckBox,QMessageBox,QSizePolicy,QTabBar)
from .theme import STYLE,GlowButton,MetroCombo,ASSETS,EDGE,PANEL,CYAN,TEXT,MUTED,pil_pixmap
from .presentation import Header,Sidebar,StatusBar,GamePreview,Toggle,Help,caption
from .categories import CATEGORIES,palette_for
from .engine import CATALOG,thumbnail
from .workflows import Workflows
from .discovery import Discovery,PAGE_SIZE
from .navigation import ConnectedTabs
from .image_tiles import ImageTile
from .draw_workspace import DrawingWorkspace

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

class PaletteSelector(QWidget):
    changed=Signal()
    def __init__(self):
        super().__init__();r=row();r.setContentsMargins(0,0,0,0);self.setLayout(r)
        a=QWidget();al=layout_col(a,0,3);al.addWidget(caption('Main Menu','main'))
        self.main=MetroCombo();self.main.setMinimumHeight(32);self.main.addItems([c.name for c in CATEGORIES]);al.addWidget(self.main)
        r.addWidget(a,1)
        self.main.currentIndexChanged.connect(lambda _:self.changed.emit())
    def value(self):return self.main.currentIndex(),0
    def palette(self):return palette_for(*self.value())
    def restore(self,main,sub=''):
        if main in ('Zoning Residential','Zoning Commercial','Zoning Industrial'):main='Zoning'
        names=[c.name for c in CATEGORIES]
        if main in names:self.main.setCurrentIndex(names.index(main))

class FourPreview(QWidget):
    def __init__(self):
        super().__init__();self.cells=[];self.image=None
        self.setMinimumHeight(130)
        outer=QVBoxLayout(self);outer.setContentsMargins(8,5,8,5);outer.setSpacing(2);outer.addWidget(caption('Four-State Preview','four'))
        r=QWidget();l=QHBoxLayout(r);l.setContentsMargins(0,0,0,0);l.setSpacing(2);outer.addWidget(r,1)
        for name in ('Disabled','Normal','Active','Highlighted'):
            cell=QWidget();cl=QVBoxLayout(cell);cl.setContentsMargins(0,0,0,0);cl.setSpacing(2)
            art=StateArt(len(self.cells));cl.addWidget(art,1)
            r=QHBoxLayout();r.setContentsMargins(0,0,0,0);r.setSpacing(4);r.addStretch()
            r.addWidget(QLabel(name));r.addStretch();cl.addLayout(r)
            l.addWidget(cell,1);self.cells.append(art)
    def set_image(self,im):
        self.image=pil_pixmap(im) if im else None
        for c in self.cells:c.image=self.image;c.update()
    def paintEvent(self,e):
        p=QPainter(self);p.setPen(QPen(QColor(EDGE),1));p.setBrush(QColor(PANEL))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(.5,.5,-.5,-.5),8,8)

class StateArt(QWidget):
    def __init__(self,index):super().__init__();self.index=index;self.image=None
    def paintEvent(self,e):
        p=QPainter(self);r=self.rect().adjusted(2,2,-2,-2)
        p.setClipRect(r)
        for y in range(r.top(),r.bottom()+8,8):
            for x in range(r.left(),r.right()+8,8):
                p.fillRect(x,y,8,8,QColor('#213645' if ((x-r.left())//8+(y-r.top())//8)%2 else '#172836'))
        if self.image:
            size=min(r.width(),r.height());target=QRectF(r.center().x()-size/2,r.center().y()-size/2,size,size)
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,False)
            p.drawPixmap(target,self.image,QRectF(self.index*44,0,44,44))

class GameFrame(QWidget):
    def paintEvent(self,event):
        p=QPainter(self);p.setPen(QPen(QColor(EDGE),1));p.setBrush(QColor(PANEL))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(.5,.5,-.5,-.5),8,8)

class StudioWindow(Discovery,Workflows,QMainWindow):
    def __init__(self):
        super().__init__();self.setWindowTitle('SC4 Icon Studio — v0.4.0 RC')
        self.setWindowIcon(QIcon(str(ASSETS/'theme/mcc-studio.ico')))
        self.setMinimumSize(1050,690);self.resize(1440,820);self.setStyleSheet(STYLE+TABS_STYLE)
        self.page=0;self.page_index=0;self.results=[];self.icon=None;self.online_selected=None
        self.tiles=[];self.current_image=None
        self.build_menu();self.build_ui();self.init_workflows()
        self.init_discovery()
        self.palette_search.restore(self.settings.selected_menu,self.settings.selected_sub)
        self.refresh(True)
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
            b=action(name,lambda checked=False,n=name:self.close() if n=='Exit' else self.dialog(n),g);b.setMinimumHeight(40);b.setFont(QFont('Segoe UI',11));sl.addWidget(b)
        sl.addStretch()
        main=QWidget();body.addWidget(main,1);ml=layout_col(main,0,8)
        self.tabs=ConnectedTabs();ml.addWidget(self.tabs,1)
        self.build_search();self.build_import();self.build_draw();self.build_generate()
        self.tabs.currentChanged.connect(self.switch)
        self.build_preview();ml.addWidget(self.preview_panel);outer.addWidget(self.build_status())
    def build_status(self):
        self.status=StatusBar();return self.status
    def build_search(self):
        w=QWidget();l=layout_col(w,12,7)
        self.palette_search=PaletteSelector()
        self.palette_search.changed.connect(self.search_palette_changed)
        r=row();l.addLayout(r,0);r.addWidget(self.palette_search,1)
        col=QWidget();cl=layout_col(col,0,3);cl.addWidget(caption('Search for an Icon','search'))
        self.search=QLineEdit();self.search.setMinimumHeight(32)
        self.search.setPlaceholderText('Search built-in and online icons…')
        self.search.setClearButtonEnabled(True);cl.addWidget(self.search);r.addWidget(col,1)
        self.search.returnPressed.connect(self.search_online)
        r=row();l.addLayout(r)
        self.online_toggle=Toggle('Include Online Results');r.addWidget(self.online_toggle)
        r.addWidget(Help('online'));r.addStretch()
        self.count=QLabel('');self.count.setFixedWidth(165);self.count.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter);r.addWidget(self.count);self.page_count=QLabel('');self.page_count.setFixedWidth(100);self.page_count.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter);r.addWidget(self.page_count)
        self.prev=action('‹ Previous',lambda:self.turn(-1));self.next=action('Next ›',lambda:self.turn(1))
        r.addWidget(self.prev);r.addWidget(self.next)
        
        grid_host=QWidget();grid=QGridLayout(grid_host);grid.setContentsMargins(0,0,0,0);grid.setSpacing(5);grid.setAlignment(Qt.AlignmentFlag.AlignTop)
        l.addWidget(grid_host)
        for i in range(PAGE_SIZE):
            b=GlowButton('',kind='tile');b.setFixedHeight(40)
            policy=QSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Fixed);policy.setRetainSizeWhenHidden(True);b.setSizePolicy(policy)
            b.setIconSize(QSize(30,30));b.clicked.connect(lambda checked=False,k=i:self.select_tile(k))
            grid.addWidget(b,i//5,i%5);self.tiles.append(b)
        for c in range(5):grid.setColumnStretch(c,1);grid.setColumnMinimumWidth(c,1)
        for n in range(5):grid.setRowMinimumHeight(n,40)
        grid_host.setFixedHeight(5*40+4*5)
        l.addStretch(1)
        self.tabs.addTab(w,icon('search'),'Search for an Icon')
    def build_import(self):
        w=QWidget();l=layout_col(w,12,8)
        r=row();l.addLayout(r)
        self.palette_import=PaletteSelector();self.palette_import.setMaximumWidth(190);r.addWidget(self.palette_import,1)
        self.palette_import.changed.connect(self.refresh_preview)
        file=QWidget();fl=layout_col(file,0,3);fl.addWidget(caption('Import Image','import'))
        self.ipath=QLineEdit();self.ipath.setReadOnly(True);fl.addWidget(self.ipath);r.addWidget(file,2)
        controls=QWidget();cr=row();cr.setContentsMargins(0,0,0,0);controls.setLayout(cr)
        browse=action('Browse…',self.browse,'folder');browse.setMinimumWidth(105);cr.addWidget(browse)
        for name,fn in [('Import',self.import_file),('Delete',self.delete_import),('Trace Image',self.trace_import)]:
            cr.addWidget(action(name,fn))
        r.addWidget(controls,0,Qt.AlignmentFlag.AlignBottom)
        r=row();l.addLayout(r);self.keep=QCheckBox('Keep Imported Colours');r.addWidget(self.keep);r.addWidget(Help('colours'));r.addStretch()
        r=row();l.addLayout(r)
        self.original=self.image_box(r,'Original');self.processed=self.image_box(r,'Processed')
        l.addWidget(QLabel('Import tips  ·  Use a simple silhouette with strong contrast and a transparent background. Fine details may disappear.'))
        l.addStretch()
        self.tabs.addTab(w,icon('image'),'Import an Icon')
    def image_box(self,r,title):
        w=QWidget();l=layout_col(w,0,3);l.addWidget(QLabel(title));a=ImageTile('No image',title in ('Original / Colour','Traced / Silhouette'))
        l.addWidget(a,1);r.addWidget(w,1);return a
    def build_draw(self):
        w=QWidget();l=layout_col(w,8,5)
        self.palette_draw=PaletteSelector();l.addWidget(self.palette_draw)
        self.draw_workspace=DrawingWorkspace();l.addWidget(self.draw_workspace,1)
        self.tabs.addTab(w,icon('pen'),'Draw an Icon')
    def build_generate(self):
        w=QWidget();l=layout_col(w,12,7)
        self.palette_generate=PaletteSelector();l.addWidget(self.palette_generate)
        l.addWidget(caption('Generation Prompt','prompt'))
        self.prompt=QLineEdit();self.prompt.setPlaceholderText('Describe one recognizable icon');self.prompt.setMaxLength(300);l.addWidget(self.prompt)
        r=row();l.addLayout(r);self.generate_button=action('Generate',self.generate_icon,'sparkle');self.generate_button.setMinimumWidth(170)
        self.cancel_generate=action('Cancel',self.cancel_generation);self.cancel_generate.hide()
        self.clear_candidates=action('Clear',self.clear_generated)
        r.addWidget(self.generate_button);r.addWidget(self.cancel_generate);r.addWidget(self.clear_candidates);r.addStretch()
        r=row();l.addLayout(r)
        self.gen_original=self.image_box(r,'Original / Colour');self.gen_trace=self.image_box(r,'Traced / Silhouette')
        self.gen_original.setText('No image');self.gen_trace.setText('No trace')
        self.gen_original.clicked.connect(lambda:self.select_generated_mode(True))
        self.gen_trace.clicked.connect(lambda:self.select_generated_mode(False))
        self.gen_keep=QCheckBox('Keep Generated Colours');self.gen_keep.setEnabled(False);self.gen_original.setEnabled(False);self.gen_trace.setEnabled(False);self.gen_keep.toggled.connect(self.select_generated_mode);l.addWidget(self.gen_keep)
        l.addWidget(QLabel('Prompt tips  ·  Use a few clear keywords, a simple object, and no text or landmarks.'));l.addStretch()
        self.tabs.addTab(w,icon('sparkle'),'Generate an Icon')
    def build_preview(self):
        panel=QWidget();l=layout_col(panel,0,0)
        r=row();l.addLayout(r)
        self.preview=FourPreview();self.game=GamePreview()
        r.addWidget(self.preview,1)
        gamebox=GameFrame();gl=layout_col(gamebox,7,3);gl.addWidget(caption('In-Game Preview','game'));gl.addWidget(self.game,1);r.addWidget(gamebox)
        actions=QWidget();al=layout_col(actions,0,5);actions.setMinimumWidth(195);actions.setMaximumWidth(220)
        self.refresh_button=action('Refresh preview',self.refresh_preview,'refresh')
        self.save_button=action('Save PNG',self.save_png,'save')
        for b in (self.refresh_button,self.save_button,action('Open Output Folder',self.open_output,'folder')):al.addWidget(b)
        r.addWidget(actions,0,Qt.AlignmentFlag.AlignVCenter);self.preview_panel=panel
    def switch(self,n):
        self.page=n
        if hasattr(self,'settings'):self.log.info('Tab changed tab=%s',n);self.refresh_preview()
    def search_palette_changed(self):
        if hasattr(self,'settings'):
            v=self.palette_search.value()
            self.settings.selected_menu=CATEGORIES[v[0]].name if v else ''
            self.settings.selected_sub=''
            try:self.settings.save()
            except OSError:self.log.warning('Palette preference could not be saved')
        self.refresh(True)
    def available(self):
        # The selected menu controls the palette. Search covers the full library.
        return range(len(CATALOG['names']))
    def builtin_results(self):
        words=self.search.text().casefold().split()
        return [i for i in self.available() if all(w in CATALOG['names'][i].casefold() for w in words)]
    def refresh(self,reset=False):
        if not hasattr(self,'tiles') or not self.tiles:return
        if reset:self.page_index=0
        words=self.search.text().casefold().split()
        ids=[i for i in self.available() if all(w in CATALOG['names'][i].casefold() for w in words)]
        self.results=ids+(self.verified_online() if hasattr(self,'artwork_states') else [])
        
        pages=max(1,(len(self.results)+PAGE_SIZE-1)//PAGE_SIZE);self.page_index=min(self.page_index,pages-1)
        remaining=self.unverified_count()
        self.count.setText(f'{len(self.results)} usable' + (f' · {remaining} unverified' if remaining else ''))
        self.page_count.setText(f'Page {self.page_index+1} / {pages}' + ('+' if remaining else ''))
        self.prev.setEnabled(self.page_index>0);self.next.setEnabled(self.page_index+1<pages)
        pal=self.palette_search.palette() or (0,0)
        for k,b in enumerate(self.tiles):
            pos=self.page_index*PAGE_SIZE+k
            if pos>=len(self.results):b.hide();continue
            item=self.results[pos];b.show()
            if isinstance(item,int):
                name=CATALOG['names'][item];b.setText(name);b.setToolTip(name+' · Built-in')
                b.setIcon(QIcon(pil_pixmap(thumbnail(*pal,item,getattr(getattr(self,'settings',None),'icon_template','circle')))))
                b.set_selected(item==self.icon and self.online_selected is None)
            else:
                meta=self.online_meta.get(item) or self.iconify.metadata(item)
                lic=meta.get('license') or 'License information unavailable'
                b.setText(item.split(':')[1]+' · Iconify')
                b.setToolTip(f"{item}\n{meta.get('collection') or item.split(':')[0]}\n{lic}\n{meta.get('license_url','')}")
                sprite=self.online_images.get(item)
                if sprite:
                    from .engine import render_sprite
                    key=(item,pal,self.template)
                    if key not in self.thumbnail_icons:
                        if len(self.thumbnail_icons)>500:self.thumbnail_icons.clear()
                        self.thumbnail_icons[key]=QIcon(pil_pixmap(render_sprite(*pal,self.artwork_variant(sprite),template=self.template).crop((44,0,88,44))))
                    b.setIcon(self.thumbnail_icons[key])
                else:
                    b.setIcon(QIcon());b.set_selected(False)
                b.set_selected(item==self.online_selected)
        if hasattr(self,'settings') and self.page==0:self.refresh_preview()
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0,self.queue_thumbnails) if hasattr(self,'pending') else None
    def select_tile(self,k):
        pos=self.page_index*PAGE_SIZE+k
        if pos>=len(self.results):return
        item=self.results[pos]
        if isinstance(item,int):self.icon=item;self.online_selected=None
        else:self.online_selected=item;self.icon=None
        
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
