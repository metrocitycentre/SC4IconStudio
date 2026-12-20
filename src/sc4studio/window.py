"""Interactive Metropolitan Theme visual prototype.

Coordinates describe the approved 1536-wide composition. The design canvas
scales controls together on resize; Qt handles device pixel ratios.
"""
from PySide6.QtCore import Qt, QRectF, QSize, QSignalBlocker
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QIcon, QImage, QPixmap
from PySide6.QtWidgets import (QMainWindow,QWidget,QLabel,QLineEdit,QCheckBox,
    QStackedWidget,QDialog,QVBoxLayout,QHBoxLayout,QTextEdit,QDialogButtonBox,
    QFileDialog,QToolTip,QApplication)
from .theme import Backdrop,GlowButton,MetroCombo,STYLE,ASSETS, TEXT,MUTED,CYAN,EDGE,PANEL,pil_pixmap
from .engine import CATALOG,render,thumbnail,render_sprite
from .workflows import Workflows
from .discovery import Discovery

class Preview(QWidget):
    def __init__(self,parent):
        super().__init__(parent);self.image=None
    def set_image(self,im):
        self.image=pil_pixmap(im) if im else None;self.update()
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r=QRectF(self.rect()).adjusted(1,1,-1,-1)
        p.setPen(QPen(QColor(EDGE),1.5));p.setBrush(QColor(PANEL));p.drawRoundedRect(r,9,9)
        inner=r.adjusted(7,7,-7,-30)
        p.save();p.setClipRect(inner)
        tile=max(5,int(inner.width()/110))
        for y in range(int(inner.top()),int(inner.bottom())+tile,tile):
            for x in range(int(inner.left()),int(inner.right())+tile,tile):
                col="#213645" if ((x-int(inner.left()))//tile+(y-int(inner.top()))//tile)%2 else "#172836"
                p.fillRect(x,y,tile,tile,QColor(col))
        if self.image:
            w=min(inner.width(),inner.height()*4);h=w/4
            target=QRectF(inner.center().x()-w/2,inner.center().y()-h/2,w,h)
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,False)
            p.drawPixmap(target,self.image,QRectF(self.image.rect()))
        p.restore()
        p.setPen(QColor(TEXT))
        for i,t in enumerate(("Disabled","Normal","Active","Highlighted")):
            p.drawText(QRectF(r.left()+i*r.width()/4,r.bottom()-29,r.width()/4,27),Qt.AlignmentFlag.AlignCenter,t)

class Canvas(Backdrop):
    def __init__(self, parent=None):
        super().__init__(parent);self.items=[]
    def put(self,w,x,y,ww,hh,font=17,weight=400):
        w.setParent(self);self.items.append((w,x,y,ww,hh,font,weight));self.position(w,x,y,ww,hh,font,weight)
        return w
    def position(self,w,x,y,ww,hh,font,weight):
        sx=self.width()/1536;sy=self.height()/954
        w.setGeometry(round(x*sx),round(y*sy),max(1,round(ww*sx)),max(1,round(hh*sy)))
        f=QFont("Segoe UI");f.setPixelSize(max(11,round(font*min(sx,sy))));f.setWeight(QFont.Weight(weight));w.setFont(f)
    def resizeEvent(self,event):
        super().resizeEvent(event)
        for item in getattr(self,"items",[]):self.position(*item)

class StudioWindow(Discovery,Workflows,QMainWindow):
    def __init__(self):
        super().__init__();self.setWindowTitle("SC4 Icon Studio")
        self.setWindowIcon(QIcon(str(ASSETS/"theme/mcc-studio.ico")))
        self.setMinimumSize(1100,740);self.resize(1440,920);self.setStyleSheet(STYLE)
        self.canvas=Canvas();self.setCentralWidget(self.canvas)
        self.groups=[[],[],[]];self.page=0;self.menu=0;self.sub=0;self.icon=CATALOG["menus"][0]["submenus"][0]["icons"][0]
        self.page_index=0;self.results=[];self.tiles=[];self.syncing=False;self.online_selected=None
        self.build_menu();self.build_header();self.build_choose();self.build_import();self.build_generate();self.build_preview()
        self.switch(0);self.fill_menus();self.tabs[0].setFocus();self.init_workflows();self.init_discovery()
    def put(self,w,*a):return self.canvas.put(w,*a)
    def label(self,t,x,y,w,h,font=17,weight=400,align=None):
        a=QLabel(t);a.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        if align:a.setAlignment(align)
        return self.put(a,x,y,w,h,font,weight)
    def button(self,t,x,y,w,h,fn=None,glyph=None,group=None):
        b=GlowButton(t);b.glyph=glyph
        self.put(b,x,y,w,h,17,600)
        if fn:b.clicked.connect(fn)
        if group is not None:self.groups[group].append(b)
        return b
    def field(self,w,x,y,ww,hh,group):
        self.put(w,x,y,ww,hh);self.groups[group].append(w);return w
    def plabel(self,t,x,y,w,h,g,weight=400):
        a=self.label(t,x,y,w,h,17,weight);self.groups[g].append(a);return a
    def build_menu(self):
        bar=self.menuBar();bar.setNativeMenuBar(False)
        f=bar.addMenu("File");f.addAction("Settings",lambda:self.dialog("Settings"));f.addSeparator();f.addAction("Exit",self.close)
        h=bar.addMenu("Help");h.addAction("Support",lambda:self.dialog("Report a Problem"))
        h.addAction("Report a Problem",lambda:self.dialog("Report a Problem"));h.addSeparator()
        h.addAction("About",lambda:self.dialog("About"));h.addAction("Recheck online services",self.check_connection)
    def build_header(self):
        self.label("SC4 Icon Studio",174,1,480,42,37,700)
        self.label("Create Maxis-inspired four-state menu icons using Panda's Circle Template.",175,46,650,30,16,500)
        for text,g,y in [("Settings","settings",170),("Report a Problem","mail",229),("About","info",288),("Exit","exit",353)]:
            self.button(text,18,y,238,48,lambda checked=False,t=text:self.close() if t=="Exit" else self.dialog(t),g)
        self.label("SC4 Icon Studio",12,824,250,34,24,700,Qt.AlignmentFlag.AlignCenter)
        self.label("v0.4.0",12,860,250,28,16,400,Qt.AlignmentFlag.AlignCenter)
        self.tabs=[]
        for i,(name,g) in enumerate([("Choose an Icon","choose"),("Import an Icon","image"),("Generate an Icon","sparkle")]):
            b=self.button(name,277+i*414,124,414,58,lambda checked=False,n=i:self.switch(n),g)
            self.tabs.append(b)
    def build_choose(self):
        g=0
        self.plabel("Main menu",312,195,530,25,g)
        self.main= self.field(MetroCombo(),312,224,568,42,g)
        self.plabel("Submenu",918,195,576,25,g)
        self.subbox=self.field(MetroCombo(),918,224,576,42,g)
        self.plabel("Icon Types",312,275,500,25,g)
        self.types=self.field(MetroCombo(),312,304,1182,42,g)
        self.plabel("Search icon types",312,354,500,24,g)
        self.search=self.field(QLineEdit(),312,382,465,39,g)
        self.clear=self.button("×",778,382,50,39,self.search_clear,group=g)
        self.all=self.field(QCheckBox("Show All Icon Types"),1250,353,244,28,g);self.all.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.count=self.plabel("",990,382,235,39,g)
        self.prev=self.button("‹ Previous",1240,382,125,39,lambda:self.turn(-1),group=g)
        self.next=self.button("Next ›",1378,382,116,39,lambda:self.turn(1),group=g)
        for n in range(15):
            b=GlowButton("",kind="tile");self.put(b,312+(n%5)*238,434+(n//5)*53,230,47,16,500)
            self.groups[g].append(b);b.clicked.connect(lambda checked=False,k=n:self.select_tile(k));self.tiles.append(b)
        self.main.currentIndexChanged.connect(self.main_changed)
        self.subbox.currentIndexChanged.connect(self.sub_changed)
        self.types.currentIndexChanged.connect(self.type_changed)
        self.search.textChanged.connect(lambda:self.refresh(True))
        self.all.toggled.connect(lambda:self.refresh(True))
    def build_import(self):
        g=1
        self.plabel("Select the Main Menu template",312,195,560,25,g)
        self.imain=self.field(MetroCombo(),312,224,568,42,g)
        self.plabel("Submenu",918,195,570,25,g)
        self.isub=self.field(MetroCombo(),918,224,576,42,g)
        self.plabel("Image file (JPG, GIF or PNG)",312,277,760,26,g)
        self.ipath=self.field(QLineEdit(),312,307,945,42,g);self.ipath.setReadOnly(True)
        self.button("Browse…",1270,307,224,42,self.browse,group=g)
        self.button("Import",312,362,145,42,self.import_file,group=g)
        self.button("Delete",468,362,145,42,self.delete_import,group=g)
        self.button("Trace Image",624,362,180,42,self.trace_import,group=g)
        self.keep=self.field(QCheckBox("Keep Imported Colours"),312,416,340,35,g)
        self.plabel("Import tips",312,464,350,30,g,600)
        self.plabel("• Use a simple silhouette.\n• Prefer transparency and strong contrast.\n• Fine details may disappear in a trace.",312,495,540,94,g)
        self.plabel("Original",1106,366,175,30,g)
        self.original=QLabel("No image");self.field(self.original,1106,401,175,175,g);self.original.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.plabel("Processed",1319,366,175,30,g)
        self.processed=QLabel("No trace");self.field(self.processed,1319,401,175,175,g);self.processed.setAlignment(Qt.AlignmentFlag.AlignCenter)
        for c in (self.original,self.processed):c.setStyleSheet("background:#102D50;border:1px solid #32618E;border-radius:12px;")
    def build_generate(self):
        g=2
        self.plabel("Select the Main Menu template",312,195,560,25,g)
        self.gmain=self.field(MetroCombo(),312,224,568,42,g)
        self.plabel("Submenu",918,195,576,25,g)
        self.gsub=self.field(MetroCombo(),918,224,576,42,g)
        self.plabel("Generative Text",312,278,900,26,g)
        self.prompt=self.field(QLineEdit(),312,310,1182,48,g)
        self.prompt.setPlaceholderText("Describe a recognizable icon, for example pool hall")
        self.generate_button=self.button("Generate",312,373,250,46,self.generate_icon,"sparkle",g)
        self.plabel("Prompt tips",312,442,400,30,g,600)
        self.plabel("• Use 3–4 clear keywords and choose the matching menu.\n• Describe a simple object with a recognizable silhouette.\n• Avoid specific landmarks and tiny details.",312,477,1020,100,g)
    def build_preview(self):
        self.preview=self.put(Preview(self.canvas),292,626,899,243)
        self.refresh_button=self.button("Refresh preview",1210,633,284,50,self.refresh_preview,"refresh")
        self.save_button=self.button("Save PNG",1210,698,284,50,self.save_png,"save")
        self.button("Open Output Folder",1210,763,284,50,self.open_output,"folder")
        self.status=self.label("READY  |  Preview ready",43,925,810,27,17,600)
        
        self.label("SC4 Icon Studio  |  v0.4.0",1090,925,418,27,16,400,Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)
    def switch(self,n):
        self.page=n;self.canvas.active_page=n;self.canvas.update()
        if hasattr(self,"log"):self.log.info("Tab changed tab=%s",n)
        for i,group in enumerate(self.groups):
            for w in group:w.setVisible(i==n)
        for i,b in enumerate(self.tabs):b.set_selected(i==n)
        self.tabs[n].setFocus()
        if n==0:self.refresh()
        elif hasattr(self,"settings"):self.refresh_preview()
        else:self.preview.set_image(None)
    def fill_menus(self):
        names=[m["name"] for m in CATALOG["menus"]]
        for box in (self.main,self.imain,self.gmain):box.addItems(names)
        self.fill_subs(self.main,self.subbox,choose=True)
        self.fill_subs(self.imain,self.isub);self.fill_subs(self.gmain,self.gsub)
        for a,b in ((self.imain,self.isub),(self.gmain,self.gsub)):
            a.currentIndexChanged.connect(lambda n,a=a,b=b:self.fill_subs(a,b))
        self.refresh(True)
    def fill_subs(self,main,sub,choose=False):
        with QSignalBlocker(sub):
            sub.clear()
            if choose:sub.addItem("Show All Icon Types")
            sub.addItems([s["name"] for s in CATALOG["menus"][main.currentIndex()]["submenus"]])
            if choose:sub.setCurrentIndex(1)
    def main_changed(self,n):
        if n<0:return
        self.menu=n;self.sub=0;self.online_selected=None;self.fill_subs(self.main,self.subbox,choose=True);self.refresh(True)
    def sub_changed(self,n):
        if n<0:return
        self.sub=n-1;self.online_selected=None;self.refresh(True)
    def type_changed(self,n):
        if self.syncing or n<0:return
        self.icon=self.types.itemData(n);self.online_selected=None;self.refresh()
    def available(self):
        m=CATALOG["menus"][self.menu]
        if self.all.isChecked():return list(range(len(CATALOG["names"])))
        if self.sub<0:return list(dict.fromkeys(i for s in m["submenus"] for i in s["icons"]))
        return m["submenus"][self.sub]["icons"]
    def refresh(self,reset=False):
        if not hasattr(self,"tiles"):return
        if reset:self.page_index=0
        ids=self.available()
        self.syncing=True
        with QSignalBlocker(self.types):
            self.types.clear()
            for i in ids:self.types.addItem(CATALOG["names"][i],i)
            if self.icon not in ids:self.icon=ids[0] if ids else -1
            self.types.setCurrentIndex(ids.index(self.icon) if self.icon in ids else -1)
        self.syncing=False
        q=self.search.text().casefold().strip()
        self.results=[i for i in ids if q in CATALOG["names"][i].casefold()]
        self.results+=list(getattr(self,"online_results",[])) if q else []
        pages=max(1,(len(self.results)+14)//15);self.page_index=min(self.page_index,pages-1)
        self.count.setText(f"{len(self.results)} results  |  Page {self.page_index+1} of {pages}")
        self.prev.setEnabled(self.page_index>0);self.next.setEnabled(self.page_index+1<pages)
        for k,b in enumerate(self.tiles):
            pos=self.page_index*15+k
            if pos>=len(self.results):b.hide();continue
            i=self.results[pos]
            if isinstance(i,int):
                name=CATALOG["names"][i];b.setText(name);b.setToolTip(name+" · Built-in")
                b.setIcon(QIcon(pil_pixmap(thumbnail(self.menu,max(0,self.sub),i))))
                b.set_selected(self.online_selected is None and i==self.icon)
            else:
                b.setText(i.split(":")[1]+" · Online")
                b.setToolTip("Iconify · "+i+" · "+self.online_meta[i].get("license",""))
                item=self.online_images.get(i)
                b.setIcon(QIcon(pil_pixmap(render_sprite(self.menu,max(0,self.sub),item).crop((44,0,88,44)))) if item else QIcon())
                b.set_selected(i==self.online_selected)
            b.setIconSize(QSize(38,38))
            b.show()
        if self.page==0:self.update_preview()
    def select_tile(self,k):
        pos=self.page_index*15+k
        if pos>=len(self.results):return
        item=self.results[pos]
        if isinstance(item,int):self.icon=item;self.online_selected=None
        else:self.online_selected=item;self.load_online(item)
        self.log.info("Icon selected source=%s","builtin" if isinstance(item,int) else "iconify")
        self.refresh()
    def turn(self,n):
        self.page_index+=n;self.refresh()
        if hasattr(self,"pending"):self.load_visible()
    def search_clear(self):self.search.clear();self.search.setFocus()
    def update_preview(self):
        if hasattr(self,"settings"):self.refresh_preview()
        elif self.page==0 and self.icon>=0:self.preview.set_image(render(self.menu,max(0,self.sub),self.icon))
    def browse(self):
        path,_=QFileDialog.getOpenFileName(self,"Select an image","","Images (*.png *.jpg *.jpeg *.gif)")
        if path:self.ipath.setText(path)
    def make_dialog(self,name):
        from . import dialogs
        if name=="About":return dialogs.about(self)
        if name=="Settings":return dialogs.settings(self)
        return dialogs.ReportPreview(self)
    def dialog(self,name):
        self.make_dialog(name).exec()
