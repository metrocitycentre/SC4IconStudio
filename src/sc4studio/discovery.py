"""Debounced online discovery, isolated from the built-in catalogue."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from PySide6.QtCore import QTimer
from .online import Iconify

class Discovery:
    def init_discovery(self):
        self.iconify=Iconify();self.online_results=[];self.online_meta={}
        self.online_images={};self.online_selected=None;self.pending=set()
        self.search_revision=0;self.iconify_state='Not checked'
        self.search_timer=QTimer(self);self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(400);self.search_timer.timeout.connect(self.search_online)
        self.search.textChanged.connect(self.queue_search)
        import os
        if not os.environ.get("SC4_OFFLINE_TEST"):QTimer.singleShot(0,self.check_iconify)
    def check_iconify(self):
        def ok(_):self.iconify_state='Available';self.log.info('Iconify connectivity available')
        def fail(_):self.iconify_state='Unavailable';self.log.warning('Iconify connectivity unavailable')
        self.task(lambda t:self.iconify.cached('/version',300,t),ok,on_error=fail)
    def queue_search(self,*_):
        self.search_revision+=1;self.online_results=[];self.online_meta={};self.online_selected=None
        self.search_timer.stop()
        self.refresh(True)
        if self.search.text().strip():self.search_timer.start()
    def search_online(self):
        query=self.search.text().strip();revision=self.search_revision
        if not query:return
        def done(items):
            if revision!=self.search_revision or self.closing:return
            self.online_results=[i for i,_ in items];self.online_meta=dict(items)
            self.iconify_state='Available';self.refresh(True);self.load_visible()
        def failed(_):
            if revision==self.search_revision:self.iconify_state='Unavailable'
        self.task(lambda t:self.iconify.search(query,t),done,on_error=failed)
    def load_visible(self):
        if not hasattr(self,'online_results'):return
        visible=[i for i in self.results[self.page_index*15:(self.page_index+1)*15] if isinstance(i,str)]
        self.load_batch(visible)
    def load_online(self,ident):
        self.load_batch([ident])
        self.refresh_preview()
    def load_batch(self,ids):
        ids=[i for i in ids if i not in self.online_images and i not in self.pending]
        if not ids:return
        self.pending.update(ids)
        def fetch(t):
            result={}
            # Individual failed or unsupported icons are excluded from the results.
            pool=ThreadPoolExecutor(max_workers=4)
            try:
                futures={pool.submit(self.iconify.icon,i):i for i in ids}
                for f in as_completed(futures):
                    t.check()
                    try:result[futures[f]]=f.result()
                    except (ValueError,RuntimeError):result[futures[f]]=None
                return result
            finally:
                pool.shutdown(wait=False,cancel_futures=True)
        def done(result):
            self.pending.difference_update(ids)
            for i,sprite in result.items():
                if sprite:self.online_images[i]=sprite
                else:
                    if i in self.online_results:self.online_results.remove(i)
                    if self.online_selected==i:self.online_selected=None
            if not self.closing:
                self.refresh();self.refresh_preview()
        def fail(_):self.pending.difference_update(ids)
        self.task(fetch,done,on_error=fail)
