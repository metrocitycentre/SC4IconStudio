"""Write a minimal AMD64 COFF object from the freestanding ELF object.

Avoid BFD's ELF-to-COFF relocation conversion, which differs between
binutils releases. Only the relocation types emitted by this build are
accepted.
"""
import struct
import sys
from pathlib import Path

src, dst = map(Path, sys.argv[1:])
elf = src.read_bytes()
assert elf[:6] == b'\x7fELF\x02\x01'
u16 = lambda b, o: struct.unpack_from('<H', b, o)[0]
u32 = lambda b, o: struct.unpack_from('<I', b, o)[0]
u64 = lambda b, o: struct.unpack_from('<Q', b, o)[0]
def string(table, pos):
    return table[pos:table.index(0, pos)].decode('utf-8')
off, stride, count, names_index = u64(elf, 40), u16(elf, 58), u16(elf, 60), u16(elf, 62)
sections = [struct.unpack_from('<IIQQQQIIQQ', elf, off+i*stride) for i in range(count)]
def contents(s):
    return elf[s[4]:s[4]+s[5]]
names = contents(sections[names_index])
section_names = [string(names, s[0]) for s in sections]
selected = [i for i,s in enumerate(sections) if s[2] & 2 and s[1] in (1, 8) and s[5]]
section_number = {old: new+1 for new, old in enumerate(selected)}
symtab = next(s for s in sections if s[1] == 2)
strings = contents(sections[symtab[6]])
symbols = [struct.unpack_from('<IBBHQQ', elf, symtab[4]+i)
           for i in range(0, symtab[5], symtab[9])]
strtab = bytearray(b'\0\0\0\0')
string_offsets = {}
def longname(name):
    if name not in string_offsets:
        string_offsets[name] = len(strtab)
        strtab.extend(name.encode()+b'\0')
    return string_offsets[name]
def symbol_name(name):
    b = name.encode()
    return b.ljust(8,b'\0') if len(b)<=8 else struct.pack('<II',0,longname(name))
def section_name(name):
    b=name.encode()
    return b.ljust(8,b'\0') if len(b)<=8 else ('/'+str(longname(name))).encode().ljust(8,b'\0')
coff_symbols = bytearray()
def add_symbol(name, value, section, storage):
    idx=len(coff_symbols)//18
    coff_symbols.extend(struct.pack('<8sIhHBB',symbol_name(name),value,section,0,storage,0))
    return idx
section_symbols={}
for old in selected:
    section_symbols[old]=add_symbol(section_names[old],0,section_number[old],3)
symbol_indices={}
for i,(name,info,other,sec,value,size) in enumerate(symbols):
    if i==0: continue
    kind,bind=info&15,info>>4
    if kind==3 and sec in section_symbols:
        symbol_indices[i]=section_symbols[sec]
    elif kind!=4 and (sec in section_number or sec in (0,0xfff1)):
        symbol_indices[i]=add_symbol(string(strings,name),value,section_number.get(sec,-1 if sec==0xfff1 else 0),2 if bind else 3)
data={i:bytearray(contents(sections[i])) if sections[i][1]!=8 else bytearray() for i in selected}
relocs={i:bytearray() for i in selected}
for s in sections:
    if s[1]!=4 or s[7] not in data: continue
    target=s[7]
    for pos in range(s[4],s[4]+s[5],s[9]):
        address,info,addend=struct.unpack_from('<QQq',elf,pos)
        typ,si=info&0xffffffff,info>>32
        if si not in symbol_indices: raise ValueError(('unmapped symbol',si))
        if typ in (2,4):
            coff_type=4
            struct.pack_into('<i',data[target],address,addend+4)
        elif typ in (10,11):
            coff_type=2
            struct.pack_into('<I',data[target],address,addend&0xffffffff)
        elif typ==1:
            coff_type=1
            struct.pack_into('<Q',data[target],address,addend&0xffffffffffffffff)
        else: raise ValueError(('unsupported relocation',typ))
        relocs[target].extend(struct.pack('<IIH',address,symbol_indices[si],coff_type))
out=bytearray(20+40*len(selected))
for n,old in enumerate(selected):
    s=sections[old]
    raw=len(out) if data[old] else 0
    out.extend(data[old])
    rel=len(out) if relocs[old] else 0
    out.extend(relocs[old])
    nr=len(relocs[old])//10
    if nr>65535: raise ValueError('too many relocations')
    align=max(0,min(13,(s[8] or 1).bit_length()-1))+1
    flags=(0x20|0x20000000|0x40000000 if s[2]&4 else
           0x80|0x40000000|0x80000000 if s[1]==8 else
           0x40|0x40000000|(0x80000000 if s[2]&1 else 0))
    flags|=align<<20
    struct.pack_into('<8sIIIIIIHHI',out,20+40*n,section_name(section_names[old]),
                     0,0,s[5],raw,rel,0,nr,0,flags)
symptr=len(out)
out.extend(coff_symbols)
struct.pack_into('<I',strtab,0,len(strtab))
out.extend(strtab)
struct.pack_into('<HHIIIHH',out,0,0x8664,len(selected),0,symptr,len(coff_symbols)//18,0,0)
dst.write_bytes(out)
