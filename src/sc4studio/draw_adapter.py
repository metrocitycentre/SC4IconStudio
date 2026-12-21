"""Convert editable scene objects to the existing SC4 sprite compositor."""
import base64,io,math,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
from PySide6.QtCore import Qt,QRectF,QPointF
from PySide6.QtGui import QImage,QPainter,QPainterPath,QTransform,QColor
from .draw_model import record,MAX_FILE,LIMIT
from .online import alpha_sprite

def artwork_bounds(doc):
    rect=QRectF()
    for r in doc.data['objects']:
        if r['visible'] and 'png' not in r:
            b=doc.items[r['id']].sceneBoundingRect()
            rect=rect.united(b) if not rect.isNull() else b
    return rect

def render_drawing(doc,square=False):
    image=QImage(112,112,QImage.Format.Format_RGBA8888);image.fill(Qt.GlobalColor.transparent)
    p=QPainter(image);p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(112/256,112/256)
    for r in doc.data['objects']:
        if not r['visible'] or 'png' in r:continue
        item=doc.items[r['id']];p.save();p.setTransform(item.sceneTransform(),True)
        p.setOpacity(r['opacity']);p.setPen(item.pen());p.setBrush(item.brush());p.drawPath(item.path());p.restore()
    p.end()
    im=Image.frombytes('RGBA',(112,112),bytes(image.constBits()))
    sprite=alpha_sprite(im.getchannel('A'),square)
    small=im.resize((28,28),Image.Resampling.LANCZOS);col=bytearray(44*44*4)
    for y in range(28):
        for x in range(28):
            if square or (x-14)**2+(y-14)**2<=196:
                k=((y+8)*44+x+8)*4;col[k:k+4]=bytes(small.getpixel((x,y)))
    return sprite,bytes(col)

def fit_icon(doc,square=False):
    bounds=artwork_bounds(doc)
    if bounds.isEmpty():return
    # The bounding rectangle's corners fit inside the circular template guide.
    scale=min(1e3,250/(max(bounds.width(),bounds.height()) if square else math.hypot(bounds.width(),bounds.height())))
    center=bounds.center()
    def apply(data):
        for r in data['objects']:
            if r['locked'] or 'png' in r:continue
            r['x']=128+(r['x']-center.x())*scale;r['y']=128+(r['y']-center.y())*scale
            r['sx']*=scale;r['sy']*=scale
    doc.edit('Fit to icon',apply)

def import_png(path):
    p=Path(path)
    if p.stat().st_size>4*1024*1024:raise ValueError('PNG exceeds 4 MB')
    raw=p.read_bytes()
    import struct
    if len(raw)<24 or raw[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('Invalid PNG')
    w,h=struct.unpack('>II',raw[16:24])
    if not w or not h or w*h>4_000_000:raise ValueError('Oversized PNG')
    im=QImage.fromData(raw,'PNG')
    if im.isNull() or im.width()*im.height()>4_000_000:raise ValueError('Invalid or oversized PNG')
    r=record(QPainterPath(),p.stem[:120],png=base64.b64encode(raw).decode(),locked=True)
    scale=200/max(im.width(),im.height());r.update(sx=scale,sy=scale,x=(256-im.width()*scale)/2,y=(256-im.height()*scale)/2)
    return [r]

def import_svg(path):
    from svgelements import SVG,Shape,Path as SvgPath,Move,Line,CubicBezier,QuadraticBezier,Arc,Close
    p=Path(path)
    if p.stat().st_size>1024*1024:raise ValueError('SVG exceeds 1 MB limit')
    raw=p.read_bytes()
    if b'<!' in raw or b'<?' in raw.replace(b'<?xml version="1.0" encoding="UTF-8"?>',b''):
        # Permit a normal XML declaration, but no DTD or processing instructions.
        import re
        raw=re.sub(br'^\s*<\?xml[^?]*\?>',b'',raw,count=1)
        if b'<!' in raw or b'<?' in raw:raise ValueError('Unsafe SVG declaration')
    root=ET.fromstring(raw)
    allowed={'svg','g','path','rect','circle','ellipse','line','polyline','polygon'}
    for el in root.iter():
        if el.tag.split('}')[-1] not in allowed:raise ValueError('Unsupported SVG element: '+el.tag.split('}')[-1])
        for key,value in el.attrib.items():
            key=key.split('}')[-1].lower()
            allowed_attrs={'width','height','viewbox','preserveaspectratio','version','x','y','x1','x2','y1','y2','cx','cy','r','rx','ry','d','points','transform','fill','stroke','stroke-width','stroke-linecap','stroke-linejoin','fill-rule','opacity','fill-opacity','stroke-opacity','style','id'}
            if key not in allowed_attrs or 'url(' in value.lower():
                raise ValueError('Unsupported SVG attribute: '+key)
            if key in ('fill-opacity','stroke-opacity') and value not in ('1','1.0'):
                raise ValueError('Separate fill and stroke opacity are unsupported')
            if key=='style':
                for declaration in value.split(';'):
                    if declaration.strip() and declaration.split(':',1)[0].strip() not in {'fill','stroke','stroke-width','stroke-linecap','stroke-linejoin','fill-rule','opacity','fill-opacity','stroke-opacity'}:
                        raise ValueError('Unsupported SVG style')
    svg=SVG.parse(io.BytesIO(raw));objects=[]
    for element in svg.elements():
        if not isinstance(element,Shape):continue
        path=QPainterPath()
        def pt(p):return QPointF(float(p.x),float(p.y))
        def segment(seg):
            if isinstance(seg,Move):path.moveTo(pt(seg.end))
            elif isinstance(seg,Close):path.closeSubpath()
            elif isinstance(seg,Line):path.lineTo(pt(seg.end))
            elif isinstance(seg,CubicBezier):path.cubicTo(pt(seg.control1),pt(seg.control2),pt(seg.end))
            elif isinstance(seg,QuadraticBezier):path.quadTo(pt(seg.control),pt(seg.end))
            elif isinstance(seg,Arc):
                for cubic in seg.as_cubic_curves():segment(cubic)
            else:raise ValueError('Unsupported SVG path segment')
        shape=SvgPath(element);shape.reify()
        for seg in shape:segment(seg)
        if path.isEmpty():continue
        def colour(c):
            return '#ffffff' if c is None or c.value is None else c.hex[:7]
        r=record(path,'SVG shape',fill=colour(element.fill),stroke=colour(element.stroke),
                 filled=element.fill is not None and element.fill.value is not None,
                 stroked=element.stroke is not None and element.stroke.value is not None,
                 stroke_width=min(256,float(element.stroke_width or 1)),
                 opacity=max(0,min(1,float(element.values.get('opacity',1)))),
                 cap={'round':'Round','butt':'Flat','square':'Square'}.get(element.values.get('stroke-linecap','butt'),'Flat'),
                 join={'round':'Round','miter':'Miter','bevel':'Bevel'}.get(element.values.get('stroke-linejoin','miter'),'Miter'),
                 fill_rule='EvenOdd' if element.values.get('fill-rule')=='evenodd' else 'NonZero')
        objects.append(r)
        if len(objects)>LIMIT:raise ValueError('Too many SVG objects')
    if not objects:raise ValueError('No supported SVG shapes')
    from .draw_model import make_path
    bounds=QRectF()
    for r in objects:bounds=bounds.united(make_path(r['path']).boundingRect())
    if bounds.isEmpty():raise ValueError('Empty SVG bounds')
    scale=180/max(bounds.width(),bounds.height())
    for r in objects:r.update(sx=scale,sy=scale,x=128-bounds.center().x()*scale,y=128-bounds.center().y()*scale)
    return objects
