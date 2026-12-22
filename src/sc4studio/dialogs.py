"""Metropolitan dialogs and reporting wizard."""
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
        banner=art('banner-blended.png');p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        w=min(self.width()*.72,560);h=w*banner.height()/banner.width()
        p.save();p.setClipRect(self.rect())
        p.drawPixmap(QRectF(self.width()-w,self.height()-h,w,h),banner,QRectF(banner.rect()));p.restore()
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
        self.setStyleSheet(STYLE+'''
            QDialog, QScrollArea, QScrollArea > QWidget,
            QWidget#metroDialogBody, QWidget#metroDialogFooter { background: #06152B; }
        ''')
        self.outer=QVBoxLayout(self);self.outer.setContentsMargins(0,0,0,0);self.outer.setSpacing(0)
        self.outer.addWidget(DialogBanner(title,subtitle))
        self.body=QWidget();self.body.setObjectName('metroDialogBody');self.content=QVBoxLayout(self.body)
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
    import copy,sys
    from PySide6.QtWidgets import QFileDialog,QMessageBox,QSpinBox
    from .credentials import Credentials
    from .services import log_directory
    from .online import validate_endpoint
    d=MetroDialog(parent,'Settings','Configure SC4 Icon Studio')
    d.resize(680,620);c=d.content;draft=copy.copy(parent.settings)
    d.outer.removeWidget(d.body)
    scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setWidget(d.body);d.outer.addWidget(scroll,1)
    c.addWidget(label('Icon Template'))
    template=QComboBox()
    template.addItem('Circle — Panda/astf189 Circle Button','circle')
    template.addItem('Square — Standard SC4 Menu Icon','square')
    template.setCurrentIndex(max(0,template.findData(draft.icon_template)))
    c.addWidget(template)
    description=label('Choose the icon background and shape used for previews and exported four-state icons.',True)
    description.setWordWrap(True);c.addWidget(description)
    c.addWidget(label('PNG output folder'))
    row=QHBoxLayout();output=QLineEdit(draft.output);row.addWidget(output,1)
    def browse():
        folder=QFileDialog.getExistingDirectory(d,'Output folder',output.text())
        if folder:output.setText(folder)
    row.addWidget(button('Browse…',browse,'folder'));c.addLayout(row)
    c.addWidget(label('Online AI'))
    provider=QComboBox();provider.addItem('Pollinations','pollinations');provider.addItem('Custom API','custom')
    provider.setCurrentIndex(max(0,provider.findData(draft.provider)));c.addWidget(provider)
    mode=QComboBox();mode.addItem('Classic · no key · 45s/IP','classic');mode.addItem('Authenticated API','key')
    mode.setCurrentIndex(max(0,mode.findData(draft.pollinations_mode)));c.addWidget(mode)
    endpoint=QLineEdit(draft.endpoint);endpoint.setPlaceholderText('https://your-service.example/generate');c.addWidget(endpoint)
    key=QLineEdit();key.setEchoMode(QLineEdit.EchoMode.Password);key.setPlaceholderText('Optional API key · stored in Windows Credential Manager')
    def vault():
        return Credentials(provider.currentData(),endpoint.text().strip())
    def load_key():
        key.clear()
        try:key.setText(vault().read())
        except OSError as e:QMessageBox.warning(d,'Credentials',str(e))
    provider.currentIndexChanged.connect(load_key)
    endpoint.textChanged.connect(lambda _:key.clear())
    endpoint.editingFinished.connect(load_key)
    load_key()
    c.addWidget(key)
    timeout=QSpinBox();timeout.setObjectName('generationTimeout')
    timeout.setRange(15,300);timeout.setSuffix(' seconds');timeout.setValue(draft.timeout)
    plus=(ASSETS/'theme/spin-plus.svg').as_posix()
    minus=(ASSETS/'theme/spin-minus.svg').as_posix()
    timeout.setStyleSheet(f'''
        QSpinBox#generationTimeout {{ padding-right: 34px; min-height: 30px; }}
        QSpinBox#generationTimeout::up-button, QSpinBox#generationTimeout::down-button {{
            subcontrol-origin: border; width: 27px; background: #214968;
            border-left: 1px solid #5686B5;
        }}
        QSpinBox#generationTimeout::up-button {{
            subcontrol-position: top right; border-top-right-radius: 5px;
            border-bottom: 1px solid #5686B5;
        }}
        QSpinBox#generationTimeout::down-button {{
            subcontrol-position: bottom right; border-bottom-right-radius: 5px;
        }}
        QSpinBox#generationTimeout::up-button:hover, QSpinBox#generationTimeout::down-button:hover {{
            background: #006DB8;
        }}
        QSpinBox#generationTimeout::up-button:pressed, QSpinBox#generationTimeout::down-button:pressed {{
            background: #008CFF;
        }}
        QSpinBox#generationTimeout::up-arrow {{ image: url("{plus}"); width: 14px; height: 14px; }}
        QSpinBox#generationTimeout::down-arrow {{ image: url("{minus}"); width: 14px; height: 14px; }}
    ''')
    row=QHBoxLayout();row.addWidget(label('Generation timeout'));row.addWidget(timeout);c.addLayout(row)
    status=label(parent.ai_state,True);c.addWidget(status)
    def read_draft():
        draft.provider=provider.currentData();draft.pollinations_mode=mode.currentData()
        draft.endpoint=endpoint.text().strip();draft.timeout=timeout.value()
        if draft.provider=='custom':validate_endpoint(draft.endpoint)
        return draft
    def sync():
        mode.setVisible(provider.currentData()=='pollinations')
        endpoint.setVisible(provider.currentData()=='custom')
    provider.currentIndexChanged.connect(sync);sync()
    def check():
        try:cfg=copy.copy(read_draft())
        except ValueError as e:status.setText(str(e));return
        secret=key.text()
        status.setText('Checking service…')
        parent.task(lambda t:parent.generator.test(cfg,t,secret),lambda _:status.setText('Service reachable'),
                    on_error=lambda msg:status.setText(msg))
    c.addWidget(button('Test connection',check,'refresh'))
    log=QCheckBox('Enable Log');log.setChecked(draft.logging);c.addWidget(log)
    logs=QHBoxLayout();folder=log_directory();logs.addWidget(label('Log location: '+str(folder or 'Unavailable'),True),1)
    def open_logs():
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices
        if folder:QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder.resolve())))
    logs.addWidget(button('Open Logs',open_logs,'folder'));c.addLayout(logs)
    c.addStretch();row=QHBoxLayout();row.addStretch()
    def save():
        try:
            read_draft()
            if not output.text().strip():raise ValueError('Enter an output folder.')
            vault().save(key.text())
        except (ValueError,OSError) as e:QMessageBox.warning(d,'Settings',str(e));return
        draft.icon_template=template.currentData();draft.output=output.text().strip();draft.logging=log.isChecked()
        if parent.apply_settings(draft):d.accept()
    row.addWidget(button('Save',save));row.addWidget(button('Cancel',d.reject))
    footer=QWidget();footer.setObjectName('metroDialogFooter')
    footer.setLayout(row);row.setContentsMargins(24,10,24,14);d.outer.addWidget(footer)
    return d

def about(parent):
    d=MetroDialog(parent,'About SC4 Icon Studio','')
    d.resize(570,380);c=d.content
    c.addWidget(label('SC4 Icon Studio  ·  v0.4.0  ·  20 Dec 2026'))
    c.addWidget(label('Create Maxis-inspired four-state menu icons',True))
    credits=QLabel('Based on the Circle Button templates created by <a href="https://community.simtropolis.com/profile/804702-atsf189/">astf189</a> and <a href="https://community.simtropolis.com/profile/789206-panda">Panda</a>')
    credits.setWordWrap(True);credits.setOpenExternalLinks(True);c.addWidget(credits)
    links=QLabel('<a style="color:#19C8FF" href="https://metrocitycentre.github.io/">License</a>  ·  <a style="color:#19C8FF" href="https://metrocitycentre.github.io/">Support</a>')
    links.setOpenExternalLinks(True);c.addWidget(links)
    info=QLabel('<a href="https://iconify.design/">Iconify</a> provides optional SVG icons. Collections have individual licenses and may require attribution. See <a href="https://iconify.design/docs/license/">Iconify licensing</a>.')
    info.setWordWrap(True);info.setOpenExternalLinks(True);c.addWidget(info)
    c.addWidget(label('Developed by The Regional Municipality of Metropolitan City Centre',True))
    word=QLabel();pix=QPixmap(str(ASSETS/'theme/wordmark-white.webp'))
    word.setPixmap(pix.scaledToWidth(300,Qt.TransformationMode.SmoothTransformation))
    word.setFixedSize(310,max(45,round(300*pix.height()/pix.width())+4))
    c.addWidget(word)
    # Intentionally invisible region beneath the chain-link portion of the wordmark.
    target=QWidget();target.setFixedSize(290,14)
    trigger=HiddenTrigger(target);trigger.setGeometry(5,0,35,13);d.egg_trigger=trigger
    c.addWidget(target)
    row=QHBoxLayout();row.addStretch();row.addWidget(button('Close',d.accept));c.addLayout(row);d.adjustSize()
    return d

class DiagnosticCard(QFrame):
    def __init__(self,title,description,glyph):
        super().__init__();self.setStyleSheet('QFrame {background:#102D50; border:1px solid #32618E; border-radius:8px;} QCheckBox {background:transparent; border:none;} QLabel {background:transparent; border:none;}')
        row=QHBoxLayout(self);row.setContentsMargins(12,10,12,10)
        icon=QLabel();icon.setPixmap(QIcon(str(ASSETS/'theme'/(glyph+'.svg'))).pixmap(28,28));row.addWidget(icon)
        col=QVBoxLayout();col.setSpacing(3);col.addWidget(label(title));col.addWidget(label(description,True));row.addLayout(col,1)
        self.check=QCheckBox();self.check.setAccessibleName(title);row.addWidget(self.check)

class ReportPreview(MetroDialog):
    """Three-stage wizard with a gated central reporting client."""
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
        city=QLabel();city.setPixmap(art('mcc-chainlink.webp').scaledToWidth(75,Qt.TransformationMode.SmoothTransformation));city.setAlignment(Qt.AlignmentFlag.AlignCenter)
        nav.addWidget(city);support=label('MCC Support',True);support.setAlignment(Qt.AlignmentFlag.AlignCenter);nav.addWidget(support)
        self.stack.addWidget(self.details());self.stack.addWidget(self.diagnostic());self.stack.addWidget(self.review())
        footer=QHBoxLayout();footer.addStretch()
        self.back=button('Back',lambda:self.stage(max(0,self.stack.currentIndex()-1)))
        self.next=button('Next: System & Logs',lambda:self.stage(min(2,self.stack.currentIndex()+1)))
        footer.addWidget(self.back);footer.addWidget(self.next);footer.addWidget(button('Cancel',self.reject))
        self.content.addLayout(footer)
        self.files={};self.challenge=None;self.verified=False;self.busy=False
        self.submitted=False;self.closed=False
        self.finished.connect(lambda _:setattr(self,'closed',True))
        self.stage(0)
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
        from PySide6.QtWidgets import QFileDialog
        w,l=self.page('System & Logs')
        l.addWidget(label('Choose what to include. Review each item before sharing.',True))
        self.cards=[]
        for title,desc,glyph in [
          ('System details','Application, operating system and Qt versions. Included automatically.','info'),
          ('Application logs','Recent log messages, with common secrets redacted.','save'),
          ('Application screenshot','Capture this application window.','image'),
          ('Supporting attachments','Choose files to include with the report.','folder')]:
            card=DiagnosticCard(title,desc,glyph);self.cards.append(card);l.addWidget(card)
        self.cards[0].check.setChecked(True);self.cards[0].check.setEnabled(False)
        row=QHBoxLayout()
        row.addWidget(button('Preview diagnostics',self.preview_diagnostics))
        row.addWidget(button('Add files',self.add_files))
        row.addWidget(button('Remove selected',self.remove_files))
        l.addLayout(row)
        from PySide6.QtWidgets import QListWidget
        self.file_list=QListWidget();self.file_list.setMaximumHeight(95);l.addWidget(self.file_list)
        self.file_list.itemDoubleClicked.connect(lambda _:self.preview_file())
        row.addWidget(button('Preview selected',self.preview_file))
        self.cards[2].check.toggled.connect(self.capture)
        self.cards[3].check.toggled.connect(lambda checked:self.add_files() if checked and not any(k!='Application screenshot.png' for k in self.files) else None)
        l.addStretch();return w
    def capture(self,checked):
        from PySide6.QtCore import QBuffer,QIODevice
        from .reporting import attachment
        if not checked:
            self.files.pop('Application screenshot.png',None);self.update_files();return
        buf=QBuffer();buf.open(QIODevice.OpenModeFlag.WriteOnly)
        self.parent().grab().save(buf,'PNG')
        try:self.files['Application screenshot.png']=attachment('Application screenshot.png',bytes(buf.data()))
        except ValueError as e:
            self.cards[2].check.setChecked(False);self.warn(str(e))
        self.update_files()
    def warn(self,message):
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.warning(self,'Report a Problem',message)
    def update_files(self):
        self.file_list.clear();self.file_list.addItems(list(self.files))
    def add_files(self):
        from PySide6.QtWidgets import QFileDialog
        from pathlib import Path
        from .reporting import attachment,MAX_FILE,MAX_TOTAL
        paths,_=QFileDialog.getOpenFileNames(self,'Supporting files','','Images and logs (*.png *.jpg *.jpeg *.gif *.txt *.log)')
        for path in paths:
            try:
                p=Path(path)
                if p.stat().st_size>MAX_FILE:raise ValueError('File exceeds 5 MB.')
                item=attachment(p.name,p.read_bytes())
                total=sum(x['size'] for k,x in self.files.items() if k!=p.name)+item['size']
                if total>MAX_TOTAL:raise ValueError('Attachments exceed 12 MB.')
                self.files[p.name]=item
            except (OSError,ValueError) as e:self.warn(str(e))
        self.cards[3].check.blockSignals(True)
        self.cards[3].check.setChecked(any(k!='Application screenshot.png' for k in self.files))
        self.cards[3].check.blockSignals(False);self.update_files()
    def remove_files(self):
        item=self.file_list.currentItem()
        if item:
            name=item.text();self.files.pop(name,None)
            if name=='Application screenshot.png':self.cards[2].check.setChecked(False)
            self.update_files()
    def preview_file(self):
        import base64
        from PySide6.QtWidgets import QMessageBox
        item=self.file_list.currentItem()
        if not item:return
        entry=self.files[item.text()];data=base64.b64decode(entry['data'])
        if entry['type'].startswith('image/'):
            d=QDialog(self);d.setWindowTitle(entry['name']);l=QVBoxLayout(d)
            pic=QPixmap();pic.loadFromData(data);w=QLabel();w.setPixmap(pic.scaled(620,420,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
            l.addWidget(w);l.addWidget(button('Close',d.accept));d.exec()
        else:QMessageBox.information(self,entry['name'],data.decode('utf-8',errors='replace')[:4000])
    def preview_diagnostics(self):
        from PySide6.QtWidgets import QMessageBox
        from .reporting import diagnostics,recent_logs
        QMessageBox.information(self,'Diagnostic preview','\n'.join(k+': '+v for k,v in diagnostics().items())+'\n\nRecent log\n'+recent_logs()[:4000])
    def review(self):
        from .reporting import DESKTOP_REPORTING_ENABLED
        w,l=self.page('Review & Submit')
        l.addWidget(label('Report summary'))
        self.summary=QTextEdit();self.summary.setReadOnly(True);self.summary.setMinimumHeight(110);l.addWidget(self.summary)
        l.addWidget(label('Included diagnostics & attachments'))
        self.attachments=label('No attachments selected.',True);self.attachments.setWordWrap(True);l.addWidget(self.attachments)
        self.privacy=QCheckBox('I have reviewed the report and acknowledge the privacy notice.')
        l.addWidget(self.privacy)
        self.notice=label('Verify in your browser, then confirm your email before an issue is created.',True)
        self.notice.setWordWrap(True);l.addWidget(self.notice)
        self.verify=button('Verify in browser',self.verify_service,'mail');l.addWidget(self.verify)
        if not DESKTOP_REPORTING_ENABLED:
            self.notice.setText('Desktop reporting is not enabled by the service yet. No report will be sent.')
            self.verify.setEnabled(False)
        self.privacy.toggled.connect(lambda _:self.update_submit())
        l.addStretch();return w
    def values(self):
        return {key:(field.currentText() if isinstance(field,QComboBox) else field.toPlainText() if isinstance(field,QTextEdit) else field.text()).strip()
                for key,field in self.fields.items()}
    def valid(self):
        from .reporting import valid_email
        v=self.values()
        return bool(v['Title *'] and v['Description *'] and valid_email(v['Email *']))
    def report(self):
        from .reporting import diagnostics,recent_logs
        return {'type':self.issue_type,'fields':self.values(),
                'system':diagnostics(),
                'logs':recent_logs() if self.cards[1].check.isChecked() else '',
                'attachments':[v for k,v in self.files.items() if
                    (self.cards[2].check.isChecked() if k=='Application screenshot.png' else self.cards[3].check.isChecked())]}
    def client(self):
        from .reporting import desktop_client
        return desktop_client()
    def verify_service(self):
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtCore import QUrl
        from .reporting import DESKTOP_REPORTING_ENABLED
        if not DESKTOP_REPORTING_ENABLED or self.busy or self.submitted:return
        client=self.client()
        self.busy=True
        self.verify.setEnabled(False)
        if self.challenge:
            session=self.challenge
            def check(t):return client.session_verified(session,t)
            def checked(result):
                if self.closed:return
                self.busy=False;self.verify.setEnabled(True);self.verified=result is True
                self.notice.setText('Human verification complete.' if self.verified else 'Verification pending. Complete it in your browser, then check again.')
                self.update_submit()
            self.parent().task(check,checked,on_error=self.service_error)
        else:
            def opened(session):
                if self.closed:return
                self.busy=False;self.verify.setEnabled(True);self.challenge=session
                if not QDesktopServices.openUrl(QUrl(session.url)):
                    self.notice.setText('Could not open your browser. Retry verification.');self.challenge=None;return
                self.verify.setText('Check verification')
                self.notice.setText('Complete verification in your browser, then check here.')
            self.parent().task(lambda t:client.start_session(t),opened,on_error=self.service_error)
    def service_error(self,message):
        if self.closed:return
        self.busy=False;self.verified=False;self.challenge=None
        self.verify.setText('Verify in browser');self.verify.setEnabled(True)
        self.notice.setText(message);self.update_submit()
    def update_submit(self):
        from .reporting import DESKTOP_REPORTING_ENABLED
        if hasattr(self,'next') and hasattr(self,'privacy'):
            self.next.setEnabled(self.stack.currentIndex()<2 or
                (DESKTOP_REPORTING_ENABLED and not self.busy and not self.submitted and
                 self.valid() and self.privacy.isChecked() and self.verified and bool(self.challenge)))
    def submit(self):
        from .reporting import DESKTOP_REPORTING_ENABLED,desktop_report
        if (not DESKTOP_REPORTING_ENABLED or self.busy or self.submitted or not self.valid()
                or not self.privacy.isChecked() or not self.verified or not self.challenge):return
        client=self.client();session=self.challenge;r=self.report()
        payload=desktop_report(r['type'],r['fields'],r['system'],r['logs'],r['attachments'])
        self.busy=True;self.update_submit()
        def sent(tracking):
            if self.closed:return
            self.busy=False;self.submitted=True;self.verified=False;self.challenge=None
            self.verify.setEnabled(False)
            self.notice.setText('Tracking ID: '+tracking+'\nCheck your email to confirm before an issue is created.')
            self.update_submit()
        self.parent().task(lambda t:client.submit(session,payload,t),sent,on_error=self.service_error)
    def stage(self,i):
        current=self.stack.currentIndex()
        if i>current+1:return
        if i>current:
            if i>=1 and not self.valid():
                self.warn('Enter a title, description and valid email address.');return
        self.stack.setCurrentIndex(i)
        for n,b in enumerate(self.nav):b.set_selected(n==i)
        if self.isVisible():self.nav[i].setFocus()
        self.back.setVisible(i>0)
        title=('Next: System & Logs','Next: Review & Submit','Send Report')[i]
        self.next.setText(title);self.next.setMinimumWidth(self.next.fontMetrics().horizontalAdvance(title)+32)
        try:self.next.clicked.disconnect()
        except RuntimeError:pass
        self.next.clicked.connect(self.submit if i==2 else lambda:self.stage(i+1))
        self.next.setEnabled(True)
        if i==2:
            values=self.values()
            self.summary.setPlainText(self.issue_type+'\n'+'\n'.join(k+': '+(v or '—') for k,v in values.items()))
            report=self.report()
            items=list(report['system']) if report['system'] else []
            if report['logs']:items.append('Application logs')
            items.extend(a['name'] for a in report['attachments'])
            self.attachments.setText(', '.join(items) or 'No diagnostics selected.')
            self.update_submit()
