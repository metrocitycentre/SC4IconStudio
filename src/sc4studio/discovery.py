"""Debounced discovery with bounded, ordered artwork verification."""
import os
from enum import Enum
from collections import OrderedDict
from PySide6.QtCore import QTimer,QSignalBlocker
from .online import Iconify

PAGE_SIZE=25
class ArtworkState(Enum):
    PENDING='pending'
    LOADING='loading'
    READY='ready'
    UNSUPPORTED='unsupported'
    FAILED='failed'

class Discovery:
    def init_discovery(self):
        self.iconify=Iconify();self.online_results=[];self.online_meta={}
        self.online_images=OrderedDict();self.online_selected=None
        self.artwork_states={};self.pending={};self.thumbnail_icons={}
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
        msg=('Online search disabled' if not self.settings.include_online else
             'Iconify connected' if self.iconify_state=='Available' else
             'Checking Iconify' if self.iconify_state=='Checking' else 'Iconify unavailable')
        self.status.set_service(msg)
        with QSignalBlocker(self.online_toggle):self.online_toggle.setChecked(self.settings.include_online)
        # A user may turn search off even during an outage.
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
        self.task(lambda t:self.iconify.cached('/version',0,t),ok,on_error=fail,quiet=True)
    def online_preference(self,value):
        self.settings.include_online=value
        try:self.settings.save()
        except OSError:self.log.warning('Could not save online preference')
        self.update_online_indicator();self.queue_search()
    def queue_search(self,*_):
        self.search_revision+=1;self.online_results=[];self.online_meta={};self.artwork_states={}
        if self.search_task:self.search_task.cancel();self.search_task=None
        for task in list(self.pending.values()):task.cancel()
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
            self.artwork_states={i:ArtworkState.READY if i in self.online_images else ArtworkState.PENDING
                                 for i in self.online_results}
            self.log.info('Iconify provisional results=%d',len(self.online_results))
            self.refresh(True);self.status_message('Search completed')
        def failed(msg):
            if revision!=self.search_revision:return
            self.iconify_state='Unavailable';self.update_online_indicator()
            self.status_message('Iconify search unavailable','error')
        self.search_task=self.task(lambda t:self.iconify.search(query,t),done,on_error=failed,label='Searching Iconify…')
    def verified_online(self):
        # Only expose a completed prefix, so asynchronous responses cannot reorder pages.
        ready=[]
        for ident in self.online_results:
            state=self.artwork_states.get(ident,ArtworkState.PENDING)
            if state in (ArtworkState.PENDING,ArtworkState.LOADING):break
            if state==ArtworkState.READY:ready.append(ident)
        return ready
    def unverified_count(self):
        return sum(s in (ArtworkState.PENDING,ArtworkState.LOADING) for s in self.artwork_states.values())
    def queue_thumbnails(self):
        if self.closing:return
        # Verify enough for this page and one look-ahead result, at most 60 per search.
        target=(self.page_index+1)*PAGE_SIZE+1
        builtin=len(self.builtin_results())
        if builtin+len(self.verified_online())>=target:return
        for ident in self.online_results:
            if len(self.pending)>=4:break
            if self.artwork_states.get(ident)!=ArtworkState.PENDING or ident in self.pending:continue
            self.load_online(ident)
    def load_online(self,ident):
        rev=self.search_revision;self.artwork_states[ident]=ArtworkState.LOADING
        def work(t):
            try:return ArtworkState.READY,self.iconify.icon(ident,t),''
            except ValueError as exc:return ArtworkState.UNSUPPORTED,None,str(exc)
            except RuntimeError as exc:return ArtworkState.FAILED,None,str(exc)
        def done(result):
            if rev!=self.search_revision:return
            state,sprite,reason=result;self.artwork_states[ident]=state
            if state==ArtworkState.READY:
                self.online_images[ident]=sprite;self.online_images.move_to_end(ident)
                while len(self.online_images)>300:self.online_images.popitem(last=False)
            else:self.log.warning('Iconify excluded id=%s state=%s reason=%s',ident,state.value,reason)
        def fail(msg):
            if rev==self.search_revision:
                self.artwork_states[ident]=ArtworkState.FAILED
                self.log.warning('Iconify verification failed id=%s reason=%s',ident,msg)
        def end():
            self.pending.pop(ident,None)
            if not self.closing:self.refresh();self.queue_thumbnails()
        self.pending[ident]=self.task(work,done,on_error=fail,on_end=end,quiet=True)
