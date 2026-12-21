"""Bounded HTTP, Iconify cache, SVG validation and image generation providers."""
import io,json,logging,os,re,sqlite3,threading,time,urllib.error,urllib.parse,urllib.request
from contextlib import closing
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
from .services import data_dir

log=logging.getLogger('sc4studio')
MAX_BYTES=12*1024*1024

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None

def request(url,*,data=None,headers=None,timeout=20,task=None,limit=MAX_BYTES,method=None):
    # Never follow redirects with credentials or accept provider URLs supplied by responses.
    h={'User-Agent':'SC4IconStudio/0.4.0','Accept':'*/*'};h.update(headers or {})
    req=urllib.request.Request(url,data=data,headers=h,method=method)
    try:
        with urllib.request.build_opener(NoRedirect).open(req,timeout=timeout) as r:
            if task:task.abort=r.close;task.check()
            chunks=[];size=0
            while True:
                if task:task.check()
                chunk=r.read(65536)
                if not chunk:break
                size+=len(chunk)
                if size>limit:raise ValueError('Service response exceeds the size limit.')
                chunks.append(chunk)
            log.info('HTTP response status=%s bytes=%s',r.status,size)
            return b''.join(chunks),r.headers
    except urllib.error.HTTPError as e:
        e.close()
        log.warning('HTTP failure status=%s',e.code)
        if e.code==429:raise RuntimeError('Service rate limit reached. Wait before retrying.') from None
        if e.code in (401,403):raise RuntimeError('Service denied access. Check credentials or availability.') from None
        if e.code==402:raise RuntimeError('Provider balance or budget exhausted.') from None
        raise RuntimeError(f'Service returned HTTP {e.code}.') from None
    except (OSError,urllib.error.URLError,TimeoutError):
        if task:task.check()
        raise RuntimeError('Service unavailable or request timed out.') from None
    finally:
        if task:task.abort=None

class Cache:
    """SQLite cache with TTL and bounded payload size, shared safely across workers."""
    def __init__(self,path=None):
        self.path=Path(path) if path else data_dir()/'cache'/'online.sqlite'
        self.lock=threading.Lock()
    def _open(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        db=sqlite3.connect(self.path,timeout=5)
        db.execute('CREATE TABLE IF NOT EXISTS entries (key TEXT PRIMARY KEY, value BLOB NOT NULL, expires REAL, used REAL)')
        return db
    def get(self,key):
        try:
            with self.lock,closing(self._open()) as db,db:
                row=db.execute('SELECT value,expires FROM entries WHERE key=?',(key,)).fetchone()
                if not row or row[1]<time.time():return None
                db.execute('UPDATE entries SET used=? WHERE key=?',(time.time(),key));return bytes(row[0])
        except (OSError,sqlite3.Error):
            log.warning('Cache read unavailable');return None
    def put(self,key,value,ttl):
        if len(value)>4*1024*1024:return
        try:
            with self.lock,closing(self._open()) as db,db:
                now=time.time()
                db.execute('DELETE FROM entries WHERE expires<?',(now,))
                db.execute('INSERT OR REPLACE INTO entries VALUES (?,?,?,?)',(key,value,now+ttl,now))
                size=db.execute('SELECT COALESCE(SUM(length(value)),0) FROM entries').fetchone()[0]
                while size>32*1024*1024:
                    row=db.execute('SELECT key,length(value) FROM entries ORDER BY used LIMIT 1').fetchone()
                    if not row:break
                    db.execute('DELETE FROM entries WHERE key=?',(row[0],));size-=row[1]
                count=db.execute('SELECT COUNT(*) FROM entries').fetchone()[0]
                if count>1500:db.execute('DELETE FROM entries WHERE key IN (SELECT key FROM entries ORDER BY used LIMIT ?)',(count-1500,))
        except (OSError,sqlite3.Error):log.warning('Cache write unavailable')

ID=re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*:[a-z0-9]+(?:-[a-z0-9]+)*$')
LICENSES={'MIT','Apache-2.0','ISC','CC0-1.0','BSD-2-Clause','BSD-3-Clause','CC-BY-4.0'}

class Artwork(bytes):
    """Legacy circle sprite with a separately rendered square variant."""
    def __new__(cls,circle,square):
        obj=super().__new__(cls,circle);obj.square=square;return obj

class Iconify:
    base='https://api.iconify.design'
    def __init__(self,cache=None):self.cache=cache or Cache()
    def cached(self,path,ttl,task=None):
        key=self.base+path;data=self.cache.get(key)
        if data is None:
            data,_=request(key,task=task,timeout=10,limit=8*1024*1024)
            self.cache.put(key,data,ttl)
        return data
    def search(self,query,task=None):
        if not query.strip():return []
        path='/search?'+urllib.parse.urlencode({'query':query[:100],'limit':60})
        raw=json.loads(self.cached(path,86400,task))
        ids=list(dict.fromkeys(x for x in raw.get('icons',[]) if isinstance(x,str) and ID.fullmatch(x)))[:60]
        if not ids:return []
        info=json.loads(self.cached('/collections',7*86400,task))
        result=[]
        for ident in ids:
            meta=info.get(ident.split(':')[0],{})
            lic=meta.get('license',{});author=meta.get('author',{})
            record={'id':ident,'name':ident.split(':')[1],'prefix':ident.split(':')[0],
                'collection':meta.get('name',''),'license':lic.get('spdx') or lic.get('title') or '',
                'license_url':lic.get('url',''),'author':author.get('name',''),
                'author_url':author.get('url',''),
                'source':'https://icon-sets.iconify.design/'+ident.replace(':','/')+'/'}
            self.cache.put('meta:'+ident,json.dumps(record).encode(),90*86400)
            result.append((ident,record))
        log.info('Iconify search completed results=%d',len(result))
        return result
    def metadata(self,ident):
        data=self.cache.get('meta:'+ident)
        return json.loads(data) if data else {}
    def icon(self,ident,task=None):
        if not ID.fullmatch(ident):raise ValueError('Invalid icon identifier.')
        prefix,name=ident.split(':')
        svg=self.cached('/'+prefix+'/'+name+'.svg',14*86400,task)
        try:sprite=Artwork(svg_sprite(svg),svg_sprite(svg,square=True))
        except ValueError as exc:
            log.warning('Iconify artwork failed id=%s collection=%s reason=%s',ident,prefix,exc);raise
        log.info('Iconify artwork processed id=%s',ident)
        return sprite

def svg_sprite(data,square=False):
    """Normalize a safe monochrome Iconify document or fragment for Qt SVG."""
    if isinstance(data,str):data=data.encode()
    data=re.sub(br'^\s*<\?xml\s+version=[^?]*\?>',b'',data,count=1,flags=re.I)
    if len(data)>512*1024 or re.search(br'<!|<\?',data):
        raise ValueError('SVG declarations are unsupported.')
    data=data.strip()
    try:root=ET.fromstring(data)
    except ET.ParseError:
        try:root=ET.fromstring(b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'+data+b'</svg>')
        except ET.ParseError:raise ValueError('Invalid SVG XML.') from None
    ns='{http://www.w3.org/2000/svg}'
    if root.tag not in ('svg',ns+'svg'):
        wrapper=ET.Element(ns+'svg',{'viewBox':'0 0 24 24'});wrapper.append(root);root=wrapper
    tags={'svg','g','path','rect','circle','ellipse','line','polyline','polygon','defs','clipPath','mask','use'}
    attrs={'viewBox','width','height','x','y','x1','x2','y1','y2','cx','cy','r','rx','ry',
           'd','points','fill','stroke','stroke-width','stroke-linecap','stroke-linejoin',
           'fill-rule','clip-rule','transform','opacity','fill-opacity','stroke-opacity',
           'stroke-dasharray','stroke-dashoffset','stroke-miterlimit','class',
           'preserveAspectRatio','aria-hidden','role','id','clip-path','mask','href'}
    # Inline a small, safe subset of class rules before passing XML to Qt.
    # Arbitrary CSS, imports and external URLs are never passed to the renderer.
    properties={'fill','stroke','opacity','fill-opacity','stroke-opacity','stroke-width',
                'stroke-linecap','stroke-linejoin','stroke-dasharray','stroke-dashoffset',
                'stroke-miterlimit','fill-rule','clip-rule'}
    rules={}
    for style in list(root.iter(ns+'style'))+list(root.iter('style')):
        css=style.text or ''
        if len(css)>8192 or re.search(r'[@<>\\]|url\s*\(',css,re.I):
            raise ValueError('Unsupported SVG stylesheet.')
        matches=list(re.finditer(r'\.([A-Za-z_][\w-]*)\s*\{([^{}]*)\}',css))
        if re.sub(r'\.([A-Za-z_][\w-]*)\s*\{([^{}]*)\}','',css).strip():
            raise ValueError('Unsupported SVG CSS selector.')
        for match in matches:
            declarations={}
            for declaration in match[2].split(';'):
                if not declaration.strip():continue
                key,sep,val=declaration.partition(':');key=key.strip();val=val.strip()
                if not sep or key not in properties:raise ValueError('Unsupported SVG style.')
                declarations[key]=val
            rules.setdefault(match[1],{}).update(declarations)
        for parent in root.iter():
            if style in list(parent):parent.remove(style);break
    colours=set();count=0;ids=set();refs=[]
    mask_elements={id(el) for mask in root.iter(ns+'mask') for el in mask.iter()}
    for el in root.iter():
        count+=1;tag=el.tag.removeprefix(ns)
        if count>1000 or tag not in tags:raise ValueError('Unsupported SVG element: '+tag[:30])
        if el.text and el.text.strip():raise ValueError('SVG text is unsupported.')
        el.tag=ns+tag
        classes=el.attrib.pop('class','').split()
        if any(not re.fullmatch(r'[A-Za-z_][\w-]*',c) for c in classes):
            raise ValueError('Invalid SVG class.')
        for c in classes:
            for key,val in rules.get(c,{}).items():el.set(key,val)
        if 'style' in el.attrib:
            style=el.attrib.pop('style')
            for decl in style.split(';'):
                if not decl.strip():continue
                key,sep,val=decl.partition(':');key=key.strip();val=val.strip()
                if not sep or key not in properties:
                    raise ValueError('Unsupported SVG style.')
                el.set(key,val)
        for raw,v in list(el.attrib.items()):
            k='href' if raw=='{http://www.w3.org/1999/xlink}href' else raw
            if k not in attrs or len(v)>100000 or re.search(r'[<>;&]',v):
                raise ValueError('Unsupported SVG attribute: '+k[:30])
            if raw!=k:del el.attrib[raw];el.set(k,v)
            if k=='id':
                if not re.fullmatch(r'[A-Za-z_][\w.-]*',v):raise ValueError('Invalid SVG id.')
                ids.add(v)
            if k in ('clip-path','mask','href'):
                match=re.fullmatch(r'(?:url\(#([\w.-]+)\)|#([\w.-]+))',v)
                if not match:raise ValueError('External SVG reference rejected.')
                refs.append(match.group(1) or match.group(2))
            elif re.search(r'url\s*\(',v,re.I):raise ValueError('SVG URL rejected.')
            if k in ('fill','stroke'):
                colour=v.lower().strip()
                if colour=='none':continue
                if colour in ('currentcolor','black','#000','#000000'):colour='#000000'
                elif colour in ('white','#fff','#ffffff'):colour='#ffffff'
                elif re.fullmatch(r'#[0-9a-f]{3}',colour):colour='#'+''.join(c*2 for c in colour[1:])
                elif not re.fullmatch(r'#[0-9a-f]{6}',colour):raise ValueError('Unsupported SVG paint.')
                # White within a mask is a mask channel, not a second foreground.
                if id(el) not in mask_elements:
                    colours.add(colour)
                el.set(k,colour)
    if any(ref not in ids for ref in refs):raise ValueError('Unresolved SVG reference.')
    if len(colours)>1:raise ValueError('Multicolour SVG is unsupported.')
    if 'viewBox' not in root.attrib:
        try:
            w=float(root.get('width','24').removesuffix('px'));h=float(root.get('height','24').removesuffix('px'))
            if not (0<w<=100000 and 0<h<=100000):raise ValueError()
            root.set('viewBox',f'0 0 {w} {h}')
        except ValueError:raise ValueError('Invalid SVG dimensions.') from None
    root.attrib.pop('width',None);root.attrib.pop('height',None)
    ET.register_namespace('', 'http://www.w3.org/2000/svg')
    normalized=ET.tostring(root,encoding='utf-8')
    from PySide6.QtCore import QByteArray,Qt,QRectF
    from PySide6.QtGui import QImage,QPainter
    from PySide6.QtSvg import QSvgRenderer
    renderer=QSvgRenderer(QByteArray(normalized))
    if not renderer.isValid():raise ValueError('Qt could not render SVG.')
    box=renderer.viewBoxF();w,h=box.width(),box.height()
    if not (0<w<=100000 and 0<h<=100000) or max(w/h,h/w)>30:raise ValueError('Invalid SVG dimensions.')
    scale=112/max(w,h);ww,hh=w*scale,h*scale
    image=QImage(112,112,QImage.Format.Format_ARGB32_Premultiplied);image.fill(Qt.GlobalColor.transparent)
    p=QPainter(image);renderer.render(p,QRectF((112-ww)/2,(112-hh)/2,ww,hh));p.end()
    image=image.convertToFormat(QImage.Format.Format_RGBA8888)
    alpha=Image.frombytes('RGBA',(112,112),bytes(image.constBits())).getchannel('A')
    return alpha_sprite(alpha,square)

def alpha_sprite(alpha,square=False):
    # Match the existing 28-pixel foreground area without stretching the source.
    alpha=alpha.resize((28,28),Image.Resampling.LANCZOS)
    sp=bytearray(3872)
    for y in range(28):
        for x in range(28):
            if square or (x-14)**2+(y-14)**2<=196:sp[((y+8)*44+x+8)*2]=alpha.getpixel((x,y))
    if sum(sp[::2])<1000:raise ValueError('No usable silhouette.')
    for y in range(44):
        for x in range(44):
            if not square and (x-22)**2+(y-22)**2>196:continue
            a=sum(sp[((y-2+j)*44+x-1+i)*2] for j in (-1,0,1) for i in (-1,0,1) if 0<=x-1+i<44 and 0<=y-2+j<44)
            sp[(y*44+x)*2+1]=a*72//900
    return bytes(sp)

def validate_endpoint(url):
    u=urllib.parse.urlsplit(url)
    if not u.hostname or u.username or u.password or u.query or u.fragment or not (
        u.scheme=='https' or (u.scheme=='http' and u.hostname in ('localhost','127.0.0.1','::1'))):
        raise ValueError('Use HTTPS, or HTTP on loopback for local testing.')
    return url

class Generator:
    def __init__(self):self.last_classic=None;self.last_request=None;self.lock=threading.Lock()
    def test(self,settings,task=None,secret=''):
        headers={}
        if settings.provider=='custom':
            url=validate_endpoint(settings.endpoint)
            if secret:headers['Authorization']='Bearer '+secret
            request(url,headers=headers,method='HEAD',timeout=10,task=task,limit=1024)
        elif settings.pollinations_mode=='key':
            if not secret:raise ValueError('Enter a Pollinations API key in Settings.')
            request('https://gen.pollinations.ai/account/profile',headers={'Authorization':'Bearer '+secret},
                    timeout=10,task=task,limit=65536)
        else:
            request('https://gen.pollinations.ai/image/models',timeout=10,task=task,limit=1024*1024)
        return True
    def cooldown(self,settings):
        last=self.last_request if self.last_request is not None else self.last_classic
        return max(0,45-(time.monotonic()-last)) if last is not None else 0
    def generate(self,settings,prompt,menu,secret,task):
        # Backwards-compatible single-image API.
        return process_candidate(self.generate_raw(settings,prompt,menu,secret,task)[0])
    def generate_raw(self,settings,prompt,menu,secret,task):
        import random
        controlled=('Single simple flat black pictogram silhouette on a pure white background, centered, '
            'bold clean shapes, no text, no gradients, no shadows, no border. Subject: '+prompt[:300]+
            '. City menu context: '+menu[:80]+'.')
        headers={};data=None
        with self.lock:
            if self.cooldown(settings)>0:raise RuntimeError('Please wait before generating a new image.')
            self.last_request=time.monotonic()
            if settings.provider=='pollinations' and settings.pollinations_mode=='classic':
                self.last_classic=self.last_request
        if settings.provider=='pollinations' and settings.pollinations_mode=='classic':
            url='https://image.pollinations.ai/prompt/'+urllib.parse.quote(controlled,safe='')+'?'+urllib.parse.urlencode({'width':512,'height':512,'seed':random.randrange(2**31)})
        elif settings.provider=='pollinations':
            if not secret:raise ValueError('Enter your Pollinations API key in Settings.')
            headers['Authorization']='Bearer '+secret
            url='https://gen.pollinations.ai/image/'+urllib.parse.quote(controlled,safe='')+'?'+urllib.parse.urlencode({'width':512,'height':512,'seed':random.randrange(2**31)})
        else:
            url=validate_endpoint(settings.endpoint)
            if secret:headers['Authorization']='Bearer '+secret
            headers['Content-Type']='application/json'
            data=json.dumps({'prompt':controlled,'width':512,'height':512}).encode()
        log.info('Generation requested provider=%s',settings.provider)
        raw,_=request(url,data=data,headers=headers,timeout=settings.timeout,task=task)
        # Custom providers may return a single image or a JSON object containing
        # up to three base64-encoded images from this one explicit request.
        import base64
        if settings.provider=='custom' and raw.lstrip().startswith(b'{'):
            try:
                items=json.loads(raw)['images']
                if not isinstance(items,list) or not 1<=len(items)<=3:raise ValueError()
                bodies=[base64.b64decode(items[0],validate=True)]
            except (ValueError,KeyError,TypeError):
                raise ValueError('Invalid candidate response.') from None
        else:bodies=[raw]
        images=[]
        for body in bodies:
            try:
                with Image.open(io.BytesIO(body)) as im:
                    if im.width*im.height>16_000_000:raise ValueError()
                    im.load();images.append(im.convert('RGBA'))
            except (OSError,ValueError,Image.DecompressionBombError):
                raise ValueError('Provider did not return a supported image.') from None
        return images[:1]

def processed_artwork(image,square=False):
    """Fit the foreground and its original colours with identical geometry."""
    from PIL import ImageChops
    rgba=image.convert('RGBA');rgba.thumbnail((256,256))
    alpha=rgba.getchannel('A')
    if alpha.getextrema()[0]<240:mask=alpha
    else:
        gray=rgba.convert('L');w,h=gray.size
        corners=[gray.getpixel(p) for p in ((0,0),(w-1,0),(0,h-1),(w-1,h-1))]
        dark_bg=sum(corners)/4<128
        mask=gray.point(lambda x:255 if (x>160 if dark_bg else x<95) else 0)
    bounds=mask.getbbox()
    if not bounds:raise ValueError('Generated image has no recognizable foreground.')
    mask=mask.crop(bounds);rgba=rgba.crop(bounds)
    scale=112/max(mask.size);size=(max(1,round(mask.width*scale)),max(1,round(mask.height*scale)))
    mask=mask.resize(size,Image.Resampling.LANCZOS);rgba=rgba.resize(size,Image.Resampling.LANCZOS)
    rgba.putalpha(mask);pos=((112-size[0])//2,(112-size[1])//2)
    canvas=Image.new('L',(112,112));canvas.paste(mask,pos)
    colour=Image.new('RGBA',(112,112));colour.paste(rgba,pos)
    colour=colour.resize((28,28),Image.Resampling.LANCZOS)
    out=bytearray(44*44*4)
    for y in range(28):
        for x in range(28):
            if square or (x-14)**2+(y-14)**2<=196:
                k=((y+8)*44+x+8)*4;out[k:k+4]=bytes(colour.getpixel((x,y)))
    return alpha_sprite(canvas,square),bytes(out)

def process_candidate(image):
    return processed_artwork(image)[0]
