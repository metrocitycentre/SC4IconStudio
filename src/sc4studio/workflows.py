"""Connect the existing Metropolitan widgets to the application services."""
import logging,sys,os,re,subprocess
from pathlib import Path
from PySide6.QtCore import Qt,QTimer
from PySide6.QtWidgets import QFileDialog,QMessageBox,QProgressDialog,QApplication
from .services import Settings,Task,configure_logging
from .ollama import Ollama
from .engine import render,render_sprite,CATALOG
from .tracing import load_image,trace_image,sprite_preview
from .theme import pil_pixmap

class Workflows:
    def init_workflows(self):
        self.settings=Settings.load();self.log=configure_logging(self.settings.logging)
        self.log.info('Application started')
        self.ollama=Ollama();self.tasks=set();self.ai_state='Not checked'
        self.imported_image=None;self.traced=None;self.colours=None;self.generated=None
        self.generated_key=None;self.current_image=None;self.closing=False
        self.keep.toggled.connect(lambda _:self.refresh_preview())
        for box in (self.imain,self.isub,self.gmain,self.gsub):
            box.currentIndexChanged.connect(lambda _:self.refresh_preview())
        self.prompt.textChanged.connect(self.invalidate_generated)
        self.refresh_preview()
        QTimer.singleShot(0,self.start_ai)
    def status_message(self,text):
        self.status.setText(text)
    def task(self,fn,success=None,modal=None,on_error=None):
        t=Task(fn,self);self.tasks.add(t)
        dlg=None
        if modal:
            dlg=QProgressDialog(modal,'Cancel',0,0,self)
            dlg.setWindowTitle('SC4 Icon Studio');dlg.setWindowModality(Qt.WindowModality.WindowModal)
            dlg.setMinimumDuration(0);dlg.setAutoClose(False);dlg.show()
            dlg.canceled.connect(lambda:(t.cancel(),self.status_message('Cancelled')))
        def done(value):
            if dlg:dlg.close()
            if not self.closing and success:success(value)
        def fail(message):
            if dlg:dlg.close()
            if not self.closing:
                if on_error:on_error(message)
                self.status_message(message)
                if modal:QMessageBox.warning(self,'SC4 Icon Studio',message)
        def cleanup():
            self.tasks.discard(t)
            if dlg:dlg.deleteLater()
            t.deleteLater()
        t.finished.connect(done,Qt.ConnectionType.QueuedConnection)
        t.failed.connect(fail,Qt.ConnectionType.QueuedConnection)
        if dlg:t.progress.connect(dlg.setLabelText,Qt.ConnectionType.QueuedConnection)
        t.ended.connect(cleanup,Qt.ConnectionType.QueuedConnection)
        t.start()
        return t
    def start_ai(self):
        if self.closing or not self.settings.ai_enabled:return
        self.ai_state='Checking Ollama';self.status_message(self.ai_state)
        def ok(version):
            self.ai_state='Ollama '+version+' · model ready'
            self.status_message('READY  |  '+self.ai_state);self.log.info('Ollama model ready')
        def unavailable(message):
            self.ai_state='Local AI unavailable';self.status_message('Local AI unavailable  |  '+message)
            self.log.warning('Ollama unavailable')
        self.task(lambda t:self.ollama.ensure(self.settings.model,t),ok,on_error=unavailable)
    def invalidate_generated(self,*_):
        self.generated=None;self.generated_key=None
        if self.page==2:self.refresh_preview()
    def refresh_preview(self,*_):
        im=None
        try:
            if self.page==0 and self.icon>=0:im=render(self.menu,self.sub,self.icon)
            elif self.page==1 and self.traced:
                im=render_sprite(self.imain.currentIndex(),self.isub.currentIndex(),self.traced,
                                  self.colours if self.keep.isChecked() else None)
            elif self.page==2 and self.generated:
                im=render_sprite(self.gmain.currentIndex(),self.gsub.currentIndex(),self.generated)
        except (ValueError,IndexError):self.log.exception('Preview rendering failed')
        self.current_image=im;self.preview.set_image(im)
        self.save_button.setEnabled(im is not None);self.refresh_button.setEnabled(im is not None)
        self.status_message('READY  |  Preview ready' if im else 'READY  |  Select or create an icon')
    def import_file(self):
        path=self.ipath.text().strip()
        if not path:return
        def loaded(im):
            self.imported_image=im;self.traced=self.colours=None
            self.original.setPixmap(pil_pixmap(im).scaled(self.original.size(),Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
            self.processed.setText('No trace');self.refresh_preview();self.log.info('Image imported')
        self.task(lambda t:load_image(path),loaded,'Importing image…')
    def delete_import(self):
        self.imported_image=self.traced=self.colours=None
        self.ipath.clear();self.original.setText('No image');self.processed.setText('No trace')
        self.refresh_preview();self.log.info('Import cleared')
    def trace_import(self):
        if self.imported_image is None:return
        image=self.imported_image.copy()
        def done(result):
            self.traced,self.colours=result
            self.processed.setPixmap(pil_pixmap(sprite_preview(self.traced)).scaled(self.processed.size(),Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.FastTransformation))
            self.refresh_preview();self.log.info('Image traced')
        self.task(lambda t:trace_image(image),done,'Tracing image…')
    def generate_icon(self):
        prompt=self.prompt.text().strip()
        if not prompt:QMessageBox.information(self,'Generate','Enter a description of the icon.');return
        if not self.settings.ai_enabled:QMessageBox.warning(self,'Generate','Enable local AI in Settings first.');return
        m,s=self.gmain.currentText(),self.gsub.currentText()
        def done(sprite):
            self.generated=sprite;self.refresh_preview();self.log.info('Icon generated')
        self.task(lambda t:self.ollama.generate(self.settings.model,prompt,m,s,t),done,'Generating… please wait')
    def save_png(self):
        if self.current_image is None:return
        if self.page==0:parts=[self.main.currentText(),self.subbox.currentText(),CATALOG['names'][self.icon]]
        elif self.page==1:parts=[self.imain.currentText(),self.isub.currentText(),'Imported',Path(self.ipath.text()).stem]
        else:parts=[self.gmain.currentText(),self.gsub.currentText(),'Generated',self.prompt.text()]
        slug=lambda s:re.sub(r'[^A-Za-z0-9]+','-',s).strip('-') or 'Icon'
        name='-'.join(map(slug,parts))[:180]
        try:
            folder=Path(self.settings.output);folder.mkdir(parents=True,exist_ok=True)
            for i in range(1,10000):
                target=folder/(name+('' if i==1 else '-'+str(i))+'.png')
                try:
                    with target.open('xb') as f:self.current_image.save(f,format='PNG')
                    break
                except FileExistsError:continue
            else:raise OSError('Too many files with this name.')
            self.status_message('READY  |  PNG saved');self.log.info('PNG exported')
        except OSError as e:QMessageBox.warning(self,'Save failed',str(e))
    def open_output(self):
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices
        try:
            path=Path(self.settings.output);path.mkdir(parents=True,exist_ok=True)
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.resolve()))):raise OSError('Could not open the output folder.')
        except OSError as e:QMessageBox.warning(self,'Output folder',str(e))
    def apply_settings(self,settings):
        try:settings.save();configure_logging(settings.logging)
        except OSError as e:QMessageBox.warning(self,'Settings',str(e));return False
        self.settings=settings
        if settings.ai_enabled:self.start_ai()
        else:self.ollama.close();self.ai_state='Local AI disabled'
        self.log.info('Settings saved');return True
    def shutdown(self):
        self.closing=True
        for t in list(self.tasks):t.cancel()
        for t in list(self.tasks):t.join()
        self.ollama.close();self.log.info('Application closed')
    def closeEvent(self,event):
        self.shutdown();super().closeEvent(event)
