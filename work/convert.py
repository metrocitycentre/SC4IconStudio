"""Convert a freestanding x86-64 ELF object to COFF, preserving ELF relocations."""
import struct,sys,subprocess
src,dst=sys.argv[1:]
subprocess.run(['objcopy','-O','pe-x86-64','-R','.comment','-R','.note.GNU-stack',src,dst],check=True)
e=open(src,'rb').read(); c=bytearray(open(dst,'rb').read())
u=lambda b,o:struct.unpack_from('<H',b,o)[0]
I=lambda b,o:struct.unpack_from('<I',b,o)[0]
Q=lambda b,o:struct.unpack_from('<Q',b,o)[0]
def string(b,o):return bytes(b[o:b.index(0,o)]).decode()
shoff=Q(e,40); ents=u(e,58); count=u(e,60); si=u(e,62)
sh=[struct.unpack_from('<IIQQQQIIQQ',e,shoff+i*ents) for i in range(count)]
st=sh[si]; names=e[st[4]:st[4]+st[5]]
sn=[string(names,s[0]) for s in sh]
cn=u(c,2); opt=u(c,16); symptr=I(c,8); nsy=I(c,12); strstart=symptr+18*nsy
def coffname(raw):
 raw=bytes(raw)
 if raw[:4]==b'\0'*4:return string(c,strstart+I(raw,4))
 return raw.split(b'\0')[0].decode()
def secname(o):
 raw=bytes(c[o:o+8]).split(b'\0')[0]
 return string(c,strstart+int(raw[1:])) if raw.startswith(b'/') else raw.decode()
sections={secname(20+opt+i*40):20+opt+i*40 for i in range(cn)}
cs={}; idx=0
while idx<nsy:
 o=symptr+18*idx; name=coffname(c[o:o+8]); value=I(c,o+8); sec=struct.unpack_from('<h',c,o+12)[0]; aux=c[o+17]
 cs.setdefault(name,[]).append((idx,value,sec));idx+=1+aux
symsh=next(s for s in sh if s[1]==2)
strsh=sh[symsh[6]]; estr=e[strsh[4]:strsh[4]+strsh[5]]
syms=[struct.unpack_from('<IBBHQQ',e,symsh[4]+i) for i in range(0,symsh[5],symsh[9])]
for s in sh:
 if s[1]!=4:continue
 target=sn[s[7]]
 if target not in sections:continue
 h=sections[target]; raw=I(c,h+20); rp=I(c,h+24); nr=u(c,h+32)
 rel=[struct.unpack_from('<QQq',e,s[4]+j) for j in range(0,s[5],s[9])]
 if len(rel)!=nr:raise Exception((target,len(rel),nr))
 for j,(off,info,add) in enumerate(rel):
  r=rp+10*j
  if I(c,r)!=off:raise Exception('offset')
  typ=info&0xffffffff; sym=syms[info>>32]; name=string(estr,sym[0]); stype=sym[1]&15
  if stype==3:
   # objcopy does not reliably preserve ELF section symbols. Resolve to a
   # real COFF symbol in that section and compensate for its offset.
   sect=sn[sym[3]]; hdr=sections.get(sect)
   if hdr is None:raise Exception(('missing section',sect))
   secnum=(hdr-20-opt)//40+1
   candidates=[(v[1],v[0]) for values in cs.values() for v in values if v[2]==secnum]
   if not candidates:raise Exception(('no symbol',sect))
   val,ci=min(candidates);add+=sym[4]-val
  else:
   candidates=cs.get(name,[])
   if len(candidates)!=1:raise Exception(('symbol',name,candidates))
   ci=candidates[0][0]
  struct.pack_into('<I',c,r+4,ci)
  if typ in (2,4):
   struct.pack_into('<H',c,r+8,4);struct.pack_into('<i',c,raw+off,add+4)
  elif typ in (10,11):
   struct.pack_into('<H',c,r+8,2);struct.pack_into('<I',c,raw+off,add&0xffffffff)
  elif typ==1:
   struct.pack_into('<H',c,r+8,1);struct.pack_into('<Q',c,raw+off,add&0xffffffffffffffff)
  else:raise Exception((target,typ))
open(dst,'wb').write(c)
