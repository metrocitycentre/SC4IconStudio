"""Configuration, diagnostics and cancellable background operations."""
import json, logging, logging.handlers, os, socket, threading, time, sys, traceback, platform
from pathlib import Path
from dataclasses import dataclass,asdict
from PySide6.QtCore import QObject,Signal,QStandardPaths

def data_dir():
    return Path(os.environ.get('SC4_STUDIO_HOME') or QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppConfigLocation))
def default_output():
    return str(Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DocumentsLocation))/'SC4 Icon Studio'/'Icons')
@dataclass
class Settings:
    output:str=''
    logging:bool=True
    provider:str='pollinations'
    pollinations_mode:str='classic'
    endpoint:str=''
    timeout:int=90
    report_endpoint:str=''
    include_online:bool=True
    icon_template:str='circle'
    selected_menu:str=''
    selected_sub:str=''
    def __post_init__(self):
        if self.icon_template not in ("circle","square"):self.icon_template="circle"
        if not self.output:self.output=default_output()
    @classmethod
    def load(cls):
        try:
            data=json.loads((data_dir()/'settings.json').read_text(encoding='utf-8'))
            return cls(**{k:v for k,v in data.items() if k in cls.__dataclass_fields__})
        except FileNotFoundError:return cls()
        except (ValueError,TypeError,OSError):logging.warning('Settings could not be read');return cls()
    def save(self):
        folder=data_dir();folder.mkdir(parents=True,exist_ok=True)
        tmp=folder/'settings.tmp';tmp.write_text(json.dumps(asdict(self),indent=2),encoding='utf-8')
        tmp.replace(folder/'settings.json')
def log_directory():
    """Use the writable application-data directory for diagnostics."""
    if os.environ.get('SC4_STUDIO_HOME'):
        candidates=[data_dir()/'Logs']
    else:
        candidates=[data_dir()/'Logs']
    for folder in candidates:
        try:
            folder.mkdir(parents=True,exist_ok=True)
            with (folder/'studio.log').open('a',encoding='utf-8'):pass
            return folder
        except OSError:continue
    return None

def configure_logging(enabled):
    log=logging.getLogger('sc4studio');log.setLevel(logging.INFO);log.propagate=False
    for h in list(log.handlers):log.removeHandler(h);h.close()
    if enabled:
        folder=log_directory()
        if folder:
            for p in folder.glob('studio.log*'):
                try:
                    if p.is_file() and time.time()-p.stat().st_mtime>30*86400:p.unlink()
                except OSError:pass
            h=logging.handlers.TimedRotatingFileHandler(folder/'studio.log',when='midnight',backupCount=30,encoding='utf-8')
            h.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'));log.addHandler(h)
        else:log.addHandler(logging.NullHandler())
    else:log.addHandler(logging.NullHandler())
    return log

def log_exception(log,exc):
    # Trace locations only, never exception messages that may contain URLs or secrets.
    frames=' > '.join(f'{Path(f.filename).name}:{f.lineno}:{f.name}' for f in traceback.extract_tb(exc.__traceback__))
    log.warning('Operation failed type=%s stack=%s',type(exc).__name__,frames)
class Cancelled(Exception):pass
class Task(QObject):
    progress=Signal(str)
    finished=Signal(object)
    failed=Signal(str)
    ended=Signal()
    def __init__(self,fn,parent=None):
        super().__init__(parent);self.fn=fn;self.stop=threading.Event();self.abort=None;self.thread=None
    def start(self):
        def run():
            try:
                result=self.fn(self)
                if not self.stop.is_set():self.finished.emit(result)
            except Cancelled:pass
            except Exception as e:
                if not self.stop.is_set():
                    log_exception(logging.getLogger('sc4studio'),e)
                    self.failed.emit(str(e) or type(e).__name__)
            finally:self.ended.emit()
        self.thread=threading.Thread(target=run,daemon=True);self.thread.start()
    def check(self):
        if self.stop.is_set():raise Cancelled()
    def cancel(self):
        self.stop.set()
        if self.abort:
            abort=self.abort
            def close():
                try:abort()
                except OSError:pass
            threading.Thread(target=close,daemon=True).start()
    def join(self):
        if self.thread:self.thread.join(timeout=2)
