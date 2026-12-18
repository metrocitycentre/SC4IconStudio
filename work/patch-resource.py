import struct,sys
from pathlib import Path
p=Path(sys.argv[1]);b=bytearray(p.read_bytes())
u=lambda o:struct.unpack_from('<H',b,o)[0]
I=lambda o:struct.unpack_from('<I',b,o)[0]
pe=I(0x3c);n=u(pe+6);opt=u(pe+20);sect=pe+24+opt
for i in range(n):
 h=sect+40*i
 if bytes(b[h:h+8]).rstrip(b'\0')==b'.rsrc':
  va=I(h+12);raw=I(h+20);break
else:raise Exception('missing resource section')
for x in Path('work/resource-patches.txt').read_text().splitlines():
 pos=raw+int(x);struct.pack_into('<I',b,pos,I(pos)+va)
# Ensure resource directory points at .rsrc.
dd=pe+24+112+2*8
struct.pack_into('<II',b,dd,va,I(h+8))
struct.pack_into('<I',b,pe+24+64,0)
p.write_bytes(b)
