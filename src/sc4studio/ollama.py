"""Local-only Ollama API. Own only processes started by this application."""
import http.client,json,os,shutil,subprocess,socket,threading,time
from pathlib import Path
from .services import Cancelled

class Ollama:
    def __init__(self):self.process=None
    @staticmethod
    def executable():
        found=shutil.which('ollama')
        if found:return found
        for p in (Path(os.environ.get('LOCALAPPDATA',''))/'Programs/Ollama/ollama.exe',
                  Path(os.environ.get('ProgramFiles',''))/'Ollama/ollama.exe'):
            if p.is_file():return str(p)
        return None
    def request(self,path,body=None,task=None,stream=False,timeout=180):
        conn=http.client.HTTPConnection('127.0.0.1',11434,timeout=timeout)
        if task:
            def abort():
                if conn.sock:
                    try:conn.sock.shutdown(socket.SHUT_RDWR)
                    except OSError:pass
                conn.close()
            task.abort=abort;task.check()
        try:
            payload=json.dumps(body).encode() if body is not None else None
            conn.request('POST' if body is not None else 'GET',path,payload,{'Content-Type':'application/json'})
            r=conn.getresponse()
            if not 200<=r.status<300:raise RuntimeError(f'Ollama returned HTTP {r.status}. Check the model in Settings.')
            if stream:
                result=[]
                for line in r:
                    if task:task.check()
                    if not line.strip():continue
                    item=json.loads(line)
                    if item.get('error'):raise RuntimeError('Ollama could not complete the request.')
                    result.append(item.get('response',''))
                    if task:task.progress.emit('Generating · '+str(sum(map(len,result)))+' characters')
                return ''.join(result)
            return json.loads(r.read())
        except (OSError,http.client.HTTPException,ValueError) as e:
            if task and task.stop.is_set():raise Cancelled()
            raise RuntimeError('Ollama could not be reached or timed out. Check Settings and retry.') from e
        finally:
            conn.close()
            if task:task.abort=None
    def ensure(self,model,task,start=True):
        task.check()
        try:version=self.request('/api/version',timeout=2)['version']
        except RuntimeError:
            exe=self.executable()
            if not start or not exe:raise RuntimeError('Ollama is unavailable. Install or start it in Settings.')
            if not self.process or self.process.poll() is not None:
                self.process=subprocess.Popen([exe,'serve'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for _ in range(40):
                task.check();time.sleep(.5)
                try:version=self.request('/api/version',timeout=2)['version'];break
                except RuntimeError:continue
            else:raise RuntimeError('Ollama did not start. Check its installation.')
        tags=self.request('/api/tags',task=task,timeout=10)
        names={m.get('name') for m in tags.get('models',[])}
        if model not in names:raise RuntimeError(f'Model {model} is missing. Pull it with Ollama, then retry.')
        self.request('/api/generate',{'model':model,'stream':False,'keep_alive':'5m'},task,timeout=180)
        return version
    def generate(self,model,prompt,menu,sub,task):
        self.ensure(model,task)
        schema={'type':'object','properties':{'drawing':{'type':'string'}},'required':['drawing'],'additionalProperties':False}
        system=('Create a recognizable flat white city-building menu pictogram. Return JSON with drawing, '
          'a string of 3–12 semicolon-separated commands on a 100x100 canvas, inside circle centre 50,50 radius 40. '
          'Commands: R x y width height; C x y radius; E x y rx ry; P x1 y1 x2 y2 x3 y3 [more pairs]; '
          'L x1 y1 x2 y2 width; B x1 y1 controlX controlY x2 y2 width; H x y radius (erase circle); '
          'Q x y width height (erase rectangle); O x y rx ry (erase ellipse). '
          'Use simple silhouettes, no text, frame or background. Example: P 22 73 22 45 50 24 78 45 78 73; Q 46 54 9 19. '
          'Represent the requested subject specifically. Pool hall means billiards in Civic, swimming in Water. '
          'Vary the composition when asked.')
        from .drawing import drawing_sprite
        error=''
        for attempt in range(2):
            task.check()
            body={'model':model,'stream':True,'format':schema,'system':system,
                  'prompt':f'Subject: {prompt}. Menu: {menu}. Submenu: {sub}. {error}',
                  'options':{'temperature':.5+attempt*.15,'num_predict':360},'keep_alive':'5m'}
            raw=self.request('/api/generate',body,task,True)
            try:return drawing_sprite(json.loads(raw)['drawing'])
            except (ValueError,KeyError,TypeError):error='Previous drawing was invalid. Use valid commands and integer coordinates.'
        raise RuntimeError('Ollama returned an invalid drawing twice. Try a simpler description.')
    def close(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:self.process.wait(timeout=2)
            except subprocess.TimeoutExpired:self.process.kill()
        self.process=None
