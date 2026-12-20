"""Application operations, asynchronous work, and export."""
import os,re,platform
from pathlib import Path
from PySide6.QtCore import Qt,QTimer
from PySide6.QtWidgets import QFileDialog,QMessageBox
from .services import Settings,Task,configure_logging
from .online import Generator,process_candidate
from .credentials import Credentials
from .categories import palette_for,CATEGORIES
from .engine import render,render_sprite,CATALOG
from .tracing import load_image,trace_image,sprite_preview
from .theme import pil_pixmap

class Workflows:
    def init_workflows(self):
        self.settings=Settings.load();self.log=configure_logging(self.settings.logging)
        self.log.info('Startup version=0.4.0 RC platform=%s python=%s',platform.system(),platform.python_version())
        self.generator=Generator();self.tasks=set();self.ai_state='Not checked'
        self.provider_ready=False;self.generating=False;self.generation_task=None;self._cooldown_notice=False;self.ai_check_revision=0
        self.imported_image=self.traced=self.colours=None
        self.candidates=[];self.processed_candidates={};self.processing_candidates=set();self.selected_candidate=None
        self.generated=None;self.current_image=None;self.closing=False;self.generation_revision=0;self.import_revision=0
        self.keep.toggled.connect(lambda _:self.refresh_preview())
        self.palette_import.changed.connect(self.refresh_preview)
        self.palette_generate.changed.connect(self.refresh_preview)
        self.prompt.textChanged.connect(self.clear_generated)
        self.cooldown_timer=QTimer(self);self.cooldown_timer.setInterval(1000)
        self.cooldown_timer.timeout.connect(self.update_generate_state);self.cooldown_timer.start()
        self.refresh_preview()
        if not os.environ.get('SC4_OFFLINE_TEST'):QTimer.singleShot(0,self.start_ai)
    def status_message(self,text,level='success'):
        self.status.message(text,level)
    def task(self,fn,success=None,modal=None,on_error=None,label=None,on_end=None,quiet=False):
        t=Task(fn,self);self.tasks.add(t)
        message=label or modal
        if message:self.status.begin(id(t),message)
        def done(value):
            if not self.closing and success:success(value)
        def fail(message):
            if not self.closing:
                if not quiet:self.status_message(message,'error')
                if on_error:on_error(message)
                if modal:QMessageBox.warning(self,'SC4 Icon Studio',message)
        def cleanup():
            self.tasks.discard(t);self.status.end(id(t));t.deleteLater()
            if on_end and not self.closing:on_end()
        t.finished.connect(done,Qt.ConnectionType.QueuedConnection)
        t.failed.connect(fail,Qt.ConnectionType.QueuedConnection)
        t.ended.connect(cleanup,Qt.ConnectionType.QueuedConnection)
        t.start();return t
    def start_ai(self):
        if self.closing:return
        self.ai_check_revision+=1;revision=self.ai_check_revision
        self.provider_ready=False;self.update_generate_state()
        cfg=Settings(**vars(self.settings))
        def ok(_):
            if revision!=self.ai_check_revision:return
            if cfg.provider!=self.settings.provider or cfg.endpoint!=self.settings.endpoint or cfg.pollinations_mode!=self.settings.pollinations_mode:return
            self.provider_ready=True;self.ai_state='Provider reachable';self.update_generate_state()
            self.status_message('Online AI ready')
        def fail(msg):
            if revision!=self.ai_check_revision:return
            self.ai_state=msg;self.provider_ready=False;self.update_generate_state()
            self.status_message('Online AI unavailable · '+msg,'error')
        try:secret=Credentials(cfg.provider,cfg.endpoint).read() if cfg.provider=='custom' or cfg.pollinations_mode=='key' else ''
        except OSError:fail('Credential Manager unavailable');return
        self.task(lambda t:self.generator.test(cfg,t,secret),ok,on_error=fail,label='Checking online AI…')
    def check_connection(self):
        self.start_ai();self.check_iconify()
    def update_generate_state(self):
        if not hasattr(self,'generate_button'):return
        wait=self.generator.cooldown(self.settings)
        valid=self.palette_generate.value() is not None
        self.generate_button.setEnabled(self.provider_ready and not self.generating and valid and len(self.candidates)<3 and wait<=0)
        self.generate_button.setText('Generate · 1 request' if not wait else 'Please wait')
        self.cancel_generate.setVisible(self.generating)
        self.clear_candidates.setEnabled(bool(self.candidates) and not self.generating)
        if wait and not self.generating and self._cooldown_notice!=True:
            self._cooldown_notice=True;self.status.condition('cooldown','Please wait before generating a new image.')
        if not wait and self._cooldown_notice:
            self._cooldown_notice=False;self.status.condition('cooldown')
    def refresh_preview(self,*_):
        im=None
        try:
            if self.page==0:
                pal=self.palette_search.palette()
                if pal and self.online_selected:
                    sprite=self.online_images.get(self.online_selected)
                    if sprite:im=render_sprite(*pal,sprite)
                elif pal and self.icon is not None:im=render(*pal,self.icon)
            elif self.page==1:
                pal=self.palette_import.palette()
                if pal and self.traced:im=render_sprite(*pal,self.traced,self.colours if self.keep.isChecked() else None)
            elif self.page==2:
                pal=self.palette_generate.palette()
                if pal and self.generated:im=render_sprite(*pal,self.generated)
        except (ValueError,IndexError) as e:
            self.log.warning('Preview failed type=%s',type(e).__name__);self.status_message('Preview failed','error')
        self.current_image=im;self.preview.set_image(im);self.game.set_image(im)
        selector=(self.palette_search,self.palette_import,self.palette_generate)[self.page]
        pal=selector.palette()
        if pal!=getattr(self,'_game_palette',None):
            self._game_palette=pal;self.game.set_context(pal)
        self.save_button.setEnabled(im is not None);self.refresh_button.setEnabled(im is not None)
        self.log.info('Preview rendered tab=%s ready=%s',self.page,im is not None)
        self.update_generate_state()
    def import_file(self):
        path=self.ipath.text().strip()
        if not path:return
        self.import_revision+=1;rev=self.import_revision
        def loaded(im):
            if rev!=self.import_revision:return
            self.imported_image=im;self.traced=self.colours=None
            self.original.setPixmap(pil_pixmap(im).scaled(self.original.size(),Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
            self.processed.setText('No trace');self.refresh_preview();self.log.info('Image imported');self.status_message('Image imported')
        self.task(lambda t:load_image(path),loaded,'Importing image…')
    def delete_import(self):
        self.import_revision+=1;self.imported_image=self.traced=self.colours=None
        self.ipath.clear();self.original.setText('No image');self.processed.setText('No trace')
        self.refresh_preview();self.log.info('Import cleared')
    def trace_import(self):
        if self.imported_image is None:return
        image=self.imported_image.copy();rev=self.import_revision
        def done(result):
            if rev!=self.import_revision:return
            self.traced,self.colours=result
            self.processed.setPixmap(pil_pixmap(sprite_preview(self.traced)).scaled(self.processed.size(),Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.FastTransformation))
            self.refresh_preview();self.log.info('Image traced');self.status_message('Image processed')
        self.task(lambda t:trace_image(image),done,'Tracing image…')
    def clear_generated(self,*_):
        self.generation_revision+=1
        if self.generation_task:self.generation_task.cancel()
        self.candidates=[];self.processed_candidates={};self.processing_candidates=set();self.selected_candidate=None;self.generated=None
        self.candidate_box.set_candidates([],None)
        if self.page==2:self.refresh_preview()
    def cancel_generation(self):
        if self.generation_task:self.generation_task.cancel()
        self.status_message('Generation cancelled')
    def generate_icon(self):
        if self.generating or not self.provider_ready or not self.palette_generate.value() or len(self.candidates)>=3:return
        prompt=self.prompt.text().strip()
        if not prompt:QMessageBox.information(self,'Generate','Enter a description of the icon.');return
        cfg=Settings(**vars(self.settings));m,s=self.palette_generate.value()
        menu=CATEGORIES[m].name
        try:secret=Credentials(cfg.provider,cfg.endpoint).read() if cfg.provider=='custom' or cfg.pollinations_mode=='key' else ''
        except OSError: self.status_message('Credential Manager unavailable','error');return
        self.generating=True;rev=self.generation_revision;self.update_generate_state()
        def done(images):
            if rev!=self.generation_revision:return
            # A provider may return several candidates in one explicitly requested response.
            room=3-len(self.candidates);self.candidates.extend(images[:room])
            self.candidate_box.set_candidates(self.candidates,self.selected_candidate)
            self.log.info('Generation returned candidates=%d',len(images))
            if self.selected_candidate is None and self.candidates:self.select_candidate(0)
            self.status_message('Candidate images ready')
        def end():
            self.generating=False;self.generation_task=None;self.update_generate_state()
        self.generation_task=self.task(lambda t:self.generator.generate_raw(cfg,prompt,menu,secret,t),done,
            on_error=lambda msg:self.status_message('Generation failed · '+msg,'error'),
            label='Generating image · one request…',on_end=end)
    def select_candidate(self,index):
        if not 0<=index<len(self.candidates):return
        self.selected_candidate=index;self.candidate_box.set_candidates(self.candidates,index)
        self.generated=self.processed_candidates.get(index);self.refresh_preview()
        if self.generated or index in self.processing_candidates:return
        self.processing_candidates.add(index)
        rev=self.generation_revision;image=self.candidates[index].copy()
        def done(sprite):
            if rev!=self.generation_revision:return
            self.processed_candidates[index]=sprite
            if self.selected_candidate==index:
                self.generated=sprite;self.refresh_preview();self.status_message('Generated icon ready')
        def end():
            if rev==self.generation_revision:self.processing_candidates.discard(index)
        self.task(lambda t:process_candidate(image),done,label='Processing candidate…',on_end=end)
    def save_png(self):
        if self.current_image is None:return
        if self.page==0:
            pal=self.palette_search.value();name=self.online_selected or CATALOG['names'][self.icon]
        elif self.page==1:pal=self.palette_import.value();name='Imported'
        else:pal=self.palette_generate.value();name='Generated'
        if not pal:return
        m,s=pal;parts=[CATEGORIES[m].name,CATEGORIES[m].submenus[s][0],name]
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
            if self.page==0 and self.online_selected:
                meta=self.online_meta.get(self.online_selected) or self.iconify.metadata(self.online_selected)
                credit='\n'.join([self.online_selected,'Collection: '+(meta.get('collection') or 'Unavailable'),
                    'Author: '+(meta.get('author') or 'Unavailable'),'License: '+(meta.get('license') or 'License information unavailable'),
                    meta.get('license_url',''),meta.get('author_url',''),meta.get('source',''),
                    'Modified: monochrome silhouette, scaled and placed in SC4 template.'])
                target.with_suffix('.attribution.txt').write_text(credit,encoding='utf-8')
            self.log.info('PNG exported');self.status_message('PNG saved')
        except OSError as e:self.status_message('Save failed','error');QMessageBox.warning(self,'Save failed',str(e))
    def open_output(self):
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices
        try:
            path=Path(self.settings.output);path.mkdir(parents=True,exist_ok=True)
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.resolve()))):raise OSError('Could not open the output folder.')
        except OSError as e:self.status_message('Output folder unavailable','error');QMessageBox.warning(self,'Output folder',str(e))
    def apply_settings(self,settings):
        try:settings.save();configure_logging(settings.logging)
        except OSError as e:QMessageBox.warning(self,'Settings',str(e));return False
        self.settings=settings;self.start_ai();self.log.info('Settings saved');return True
    def shutdown(self):
        self.closing=True
        for t in list(self.tasks):t.cancel()
        for t in list(self.tasks):t.join()
        self.log.info('Application closed')
        configure_logging(False)
    def closeEvent(self,event):
        self.shutdown();super().closeEvent(event)
