"""Configuration, diagnostics and cancellable background operations."""
import json, logging, logging.handlers, os, socket, threading, time, sys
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
    ai_enabled:bool=True
    model:str='llama3.2:3b'
    report_endpoint:str=''
    def __post_init__(self):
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
def configure_logging(enabled):
    log=logging.getLogger('sc4studio');log.setLevel(logging.INFO)
    for h in list(log.handlers):log.removeHandler(h);h.close()
    if enabled:
        folder=data_dir()/'logs';folder.mkdir(parents=True,exist_ok=True)
        for p in folder.glob('studio.log*'):
            if p.is_file() and time.time()-p.stat().st_mtime>30*86400:p.unlink(missing_ok=True)
        h=logging.handlers.TimedRotatingFileHandler(folder/'studio.log',when='midnight',backupCount=30,encoding='utf-8')
        h.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'));log.addHandler(h)
    else:log.addHandler(logging.NullHandler())
    return log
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
                    logging.getLogger('sc4studio').warning('Operation failed: %s',type(e).__name__)
                    self.failed.emit(str(e) or type(e).__name__)
            finally:self.ended.emit()
        self.thread=threading.Thread(target=run,daemon=True);self.thread.start()
    def check(self):
        if self.stop.is_set():raise Cancelled()
    def cancel(self):
        self.stop.set()
        if self.abort:
            try:self.abort()
            except OSError:pass
    def join(self):
        if self.thread:self.thread.join(timeout=2)
