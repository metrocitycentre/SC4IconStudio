"""Debounced, cancellable online discovery with a separate user preference."""
import os
from collections import OrderedDict
from PySide6.QtCore import QTimer,QSignalBlocker
from .online import Iconify

PAGE_SIZE=20
class Discovery:
    def init_discovery(self):
        self.iconify=Iconify();self.online_results=[];self.online_meta={}
        self.online_images=OrderedDict();self.online_selected=None;self.pending=set()
        self.thumbnail_errors={};self.thumbnail_icons={};self.thumbnail_generation=0
        self.search_revision=0;self.iconify_state='Checking';self.search_task=None
        self.search_timer=QTimer(self);self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(400);self.search_timer.timeout.connect(self.search_online)
        self.search.textChanged.connect(self.queue_search)
        self.retry_timer=QTimer(self);self.retry_timer.setInterval(60000)
        self.retry_timer.timeout.connect(self.check_iconify);self.retry_timer.start()
        self.online_toggle.setChecked(self.settings.include_online)
        self.online_toggle.toggled.connect(self.online_preference)
        if not os.environ.get('SC4_OFFLINE_TEST'):QTimer.singleShot(0,self.check_iconify)
        else:self.iconify_state='Unavailable';self.update_online_indicator()
    def update_online_indicator(self):
        self.online_state.setText('Service unavailable · retrying' if self.iconify_state=='Unavailable'
            else 'Checking service…' if self.iconify_state=='Checking'
            else 'Iconify connected' if self.settings.include_online else 'Online search disabled')
        available=self.iconify_state=='Available'
        with QSignalBlocker(self.online_toggle):self.online_toggle.setChecked(available and self.settings.include_online)
        self.online_toggle.setEnabled(available)
    def check_iconify(self):
        if self.closing or getattr(self,'checking_iconify',False):return
        self.checking_iconify=True
        def ok(_):
            self.checking_iconify=False;was=self.iconify_state;self.iconify_state='Available'
            self.log.info('Iconify connectivity available');self.update_online_indicator()
            if was!='Available' and self.settings.include_online:self.queue_search()
        def fail(_):
            self.checking_iconify=False;self.iconify_state='Unavailable'
            self.log.warning('Iconify connectivity unavailable');self.update_online_indicator()
            self.queue_search()
        self.task(lambda t:self.iconify.cached('/version',0,t),ok,on_error=fail)
    def online_preference(self,value):
        self.settings.include_online=value
        try:self.settings.save()
        except OSError:self.log.warning('Could not save online preference')
        self.update_online_indicator();self.queue_search()
    def queue_search(self,*_):
        self.search_revision+=1;self.online_results=[];self.online_meta={}
        self.thumbnail_generation+=1
        if self.search_task:self.search_task.cancel();self.search_task=None
        self.search_timer.stop();self.refresh(True)
        if self.search.text().strip() and self.settings.include_online and self.iconify_state=='Available':
            self.search_timer.start()
    def search_online(self):
        self.search_timer.stop()
        query=self.search.text().strip();revision=self.search_revision
        if not query or not self.settings.include_online or self.iconify_state!='Available':return
        self.log.info('Iconify search requested')
        def done(items):
            if revision!=self.search_revision or self.closing:return
            self.online_results=list(dict.fromkeys(i for i,_ in items));self.online_meta=dict(items)
            self.log.info('Iconify search results=%d',len(self.online_results))
            self.refresh(True);self.status_message('Search completed')
        def failed(msg):
            if revision!=self.search_revision:return
            self.iconify_state='Unavailable';self.update_online_indicator()
            self.status_message('Iconify search unavailable','error')
        self.search_task=self.task(lambda t:self.iconify.search(query,t),done,on_error=failed,label='Searching Iconify…')
    def queue_thumbnails(self):
        """Fetch only visible results, with at most four concurrent downloads."""
        if self.closing:return
        start=self.page_index*PAGE_SIZE
        for ident in self.results[start:start+PAGE_SIZE]:
            if isinstance(ident,int) or ident in self.online_images or ident in self.pending or ident in self.thumbnail_errors:continue
            if len(self.pending)>=4:break
            self.load_online(ident)
    def load_online(self,ident):
        if ident in self.online_images or ident in self.pending:return
        self.pending.add(ident)
        def done(sprite):
            self.online_images[ident]=sprite;self.online_images.move_to_end(ident)
            while len(self.online_images)>300:
                old=next((k for k in self.online_images if k!=self.online_selected),None)
                if old is None:break
                del self.online_images[old]
        def fail(msg):
            self.thumbnail_errors[ident]=msg
            self.log.warning('Iconify thumbnail failed id=%s reason=%s',ident,msg)
        def end():
            self.pending.discard(ident)
            if not self.closing:
                self.refresh()
                if self.online_selected==ident:self.refresh_preview()
                self.queue_thumbnails()
        self.task(lambda t:self.iconify.icon(ident,t),done,on_error=fail,on_end=end,quiet=True)
