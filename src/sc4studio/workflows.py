"""Application operations, asynchronous work, and export."""
import os,re,platform
from pathlib import Path
from PySide6.QtCore import Qt,QTimer
from PySide6.QtWidgets import QFileDialog,QMessageBox
from .services import Settings,Task,configure_logging
from .online import Generator,processed_artwork
from .credentials import Credentials
from .categories import palette_for,CATEGORIES
from .engine import render,render_sprite,CATALOG
from .tracing import load_image,trace_image,trace_variants,sprite_preview
from .theme import pil_pixmap

class Workflows:
    def init_workflows(self):
        self.settings=Settings.load();self.log=configure_logging(self.settings.logging)
        self.log.info('Startup version=0.4.0 RC platform=%s python=%s',platform.system(),platform.python_version())
        self.generator=Generator();self.tasks=set();self.ai_state='Not checked'
        self.provider_ready=False;self.generating=False;self.generation_task=None;self._cooldown_notice=False;self.ai_check_revision=0
        self.imported_image=self.traced=self.colours=None
        self.draw_cache=None;self.import_square=None;self.generated_square=None
        self.draw_workspace.set_template(self.settings.icon_template)
        self.generated_original=None;self.generated=None;self.generated_colours=None;self.generated_colour_mode=False;self.current_image=None;self.closing=False;self.generation_revision=0;self.import_revision=0
        self.keep.toggled.connect(lambda _:self.refresh_preview())
        self.palette_import.changed.connect(self.refresh_preview)
        self.palette_generate.changed.connect(self.refresh_preview)
        self.palette_draw.changed.connect(self.draw_palette_changed)
        self.draw_workspace.document.changed.connect(self.invalidate_draw_cache)
        self.draw_workspace.previewChanged.connect(self.draw_changed)
        self.draw_workspace.menuChanged.connect(lambda name:self.palette_draw.restore(name))
        self.prompt.textChanged.connect(self.clear_generated)
        self.cooldown_timer=QTimer(self);self.cooldown_timer.setInterval(1000)
        self.cooldown_timer.timeout.connect(self.update_generate_state);self.cooldown_timer.start()
        self.refresh_preview()
        if not os.environ.get('SC4_OFFLINE_TEST'):QTimer.singleShot(0,self.start_ai)
    def draw_palette_changed(self):
        name=CATEGORIES[self.palette_draw.value()[0]].name
        if self.draw_workspace.document.data['menu']!=name:
            self.draw_workspace.document.edit('Change menu',lambda d:d.update(menu=name))
        if self.page==2:self.refresh_preview()
    def invalidate_draw_cache(self):
        self.draw_cache=None
    def draw_changed(self):
        self.draw_cache=None
        if self.page==2:self.refresh_preview()
    @property
    def template(self):return self.settings.icon_template
    def artwork_variant(self,sprite):
        return getattr(sprite,'square',sprite) if self.template=='square' else sprite
    def draw_render(self):
        if self.draw_cache is None:
            try:self.draw_cache=self.draw_workspace.render()
            except ValueError:return None
        return self.draw_cache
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
        self.generate_button.setEnabled(self.provider_ready and not self.generating and valid and wait<=0)
        self.generate_button.setText('Generate' if not wait else 'Please wait')
        self.cancel_generate.setVisible(self.generating)
        self.clear_candidates.setEnabled(self.generated_original is not None and not self.generating)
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
                    if sprite:im=render_sprite(*pal,self.artwork_variant(sprite),template=self.template)
                elif pal and self.icon is not None:im=render(*pal,self.icon,template=self.template)
            elif self.page==1:
                pal=self.palette_import.palette()
                if pal and self.traced:
                    sprite,colours=self.import_square if self.template=='square' and self.import_square else (self.traced,self.colours)
                    im=render_sprite(*pal,sprite,colours if self.keep.isChecked() else None,template=self.template)
            elif self.page==2:
                result=self.draw_render()
                if result:
                    sprite,colours=result
                    im=render_sprite(*self.palette_draw.palette(),sprite,colours if self.draw_workspace.colour.isChecked() else None,template=self.template)
                    from .engine import render_sprite as compose
                    from .theme import pil_pixmap
                    self.draw_workspace.actual_image.setPixmap(pil_pixmap(im.crop((44,0,88,44))))
            elif self.page==3:
                pal=self.palette_generate.palette()
                if pal and self.generated:
                    sprite,colours=self.generated_square if self.template=='square' and self.generated_square else (self.generated,self.generated_colours)
                    im=render_sprite(*pal,sprite,colours if self.generated_colour_mode else None,template=self.template)
        except (ValueError,IndexError) as e:
            self.log.warning('Preview failed type=%s',type(e).__name__);self.status_message('Preview failed','error')
        self.current_image=im;self.preview.set_image(im);self.game.set_image(im)
        selector=(self.palette_search,self.palette_import,self.palette_draw,self.palette_generate)[self.page]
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
            self.imported_image=im;self.traced=self.colours=None;self.import_square=None
            self.original.setPixmap(pil_pixmap(im).scaled(self.original.size(),Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
            self.processed.setText('No trace');self.refresh_preview();self.log.info('Image imported');self.status_message('Image imported')
        self.task(lambda t:load_image(path),loaded,'Importing image…')
    def delete_import(self):
        self.import_revision+=1;self.imported_image=self.traced=self.colours=None;self.import_square=None
        self.draw_cache=None
        self.ipath.clear();self.original.setText('No image');self.processed.setText('No trace')
        self.refresh_preview();self.log.info('Import cleared')
    def trace_import(self):
        if self.imported_image is None:return
        image=self.imported_image.copy();rev=self.import_revision
        def done(result):
            if rev!=self.import_revision:return
            (self.traced,self.colours),self.import_square=result
            self.processed.setPixmap(pil_pixmap(sprite_preview(self.traced)).scaled(self.processed.size(),Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.FastTransformation))
            self.refresh_preview();self.log.info('Image traced');self.status_message('Image processed')
        self.task(lambda t:trace_variants(image),done,'Tracing image…')
    def clear_generated(self,*_):
        self.generation_revision+=1
        if self.generation_task:self.generation_task.cancel()
        self.generated_original=self.generated=self.generated_colours=None;self.generated_square=None
        self.gen_original.setText('No image');self.gen_trace.setText('No trace')
        self.gen_original.setChecked(False);self.gen_trace.setChecked(False)
        self.gen_original.setEnabled(False);self.gen_trace.setEnabled(False);self.gen_keep.setEnabled(False)
        if self.page==3:self.refresh_preview()
        self.update_generate_state()
    def select_generated_mode(self,keep):
        if self.generated is None:return
        self.generated_colour_mode=bool(keep)
        from PySide6.QtCore import QSignalBlocker
        with QSignalBlocker(self.gen_keep):self.gen_keep.setChecked(bool(keep))
        self.gen_original.setChecked(bool(keep));self.gen_trace.setChecked(not keep)
        if self.page==3:self.refresh_preview()
    def cancel_generation(self):
        if self.generation_task:self.generation_task.cancel()
        self.status_message('Generation cancelled')
    def generate_icon(self):
        if self.generating or not self.provider_ready or self.generator.cooldown(self.settings)>0:return
        prompt=self.prompt.text().strip()
        if not prompt:QMessageBox.information(self,'Generate','Enter a description of the icon.');return
        cfg=Settings(**vars(self.settings));m,s=self.palette_generate.value()
        menu=CATEGORIES[m].name
        try:secret=Credentials(cfg.provider,cfg.endpoint).read() if cfg.provider=='custom' or cfg.pollinations_mode=='key' else ''
        except OSError:self.status_message('Credential Manager unavailable','error');return
        self.generating=True;rev=self.generation_revision;self.update_generate_state()
        def work(t):
            image=self.generator.generate_raw(cfg,prompt,menu,secret,t)[0]
            t.check();sprite,colours=processed_artwork(image)
            square=processed_artwork(image,square=True)
            return image,sprite,colours,square
        def done(result):
            if rev!=self.generation_revision:return
            image,self.generated,self.generated_colours,self.generated_square=result;self.generated_original=image
            self.gen_original.setEnabled(True);self.gen_trace.setEnabled(True);self.gen_keep.setEnabled(True)
            self.gen_original.setPixmap(pil_pixmap(image))
            self.gen_trace.setPixmap(pil_pixmap(sprite_preview(self.generated)))
            self.select_generated_mode(self.gen_keep.isChecked())
            self.status_message('Generated icon ready')
        def end():
            self.generating=False;self.generation_task=None;self.update_generate_state()
        self.generation_task=self.task(work,done,on_error=lambda msg:self.status_message('Generation failed · '+msg,'error'),
            label='Generating image…',on_end=end)
    def save_png(self):
        if self.page==2:self.refresh_preview()
        if self.current_image is None:return
        if self.page==0:
            pal=self.palette_search.value();name=self.online_selected or CATALOG['names'][self.icon]
        elif self.page==1:pal=self.palette_import.value();name='Imported'
        elif self.page==2:pal=self.palette_draw.value();name='Drawing'
        elif self.page==3:pal=self.palette_generate.value();name='Generated'
        else:return
        if not pal:return
        m,s=pal;parts=[CATEGORIES[m].name,name]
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
        previous=self.template
        self.settings=settings
        if previous!=self.template:
            self.draw_workspace.set_template(self.template);self.invalidate_draw_cache()
            self.thumbnail_icons.clear();self.refresh();self.refresh_preview()
        self.start_ai();self.log.info('Settings saved');return True
    def shutdown(self):
        self.closing=True
        for t in list(self.tasks):t.cancel()
        for t in list(self.tasks):t.join()
        self.log.info('Application closed')
        configure_logging(False)
    def closeEvent(self,event):
        if hasattr(self,'draw_workspace') and not self.draw_workspace.discard():
            event.ignore();return
        self.shutdown();super().closeEvent(event)
