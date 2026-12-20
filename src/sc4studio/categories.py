"""UI categories mapped to the original PSD palette indices."""
from dataclasses import dataclass
from .engine import CATALOG

@dataclass(frozen=True)
class Category:
    name:str
    legacy:int
    palette_sub:int
    submenus:tuple
    def palette(self,sub):
        # Zoning wealth affects context only. The PSD ring is fixed by category.
        return self.legacy, self.palette_sub if self.legacy==1 else max(0,sub)

def categories():
    out=[]
    for i,m in enumerate(CATALOG['menus']):
        if i==1:
            for j,name in enumerate(('Residential','Commercial','Industrial')):
                icons=tuple(m['submenus'][j]['icons'])
                out.append(Category('Zoning '+name,i,j,tuple((w,icons) for w in ('Low Wealth','Medium Wealth','High Wealth'))))
        else:
            out.append(Category(m['name'],i,0,tuple((s['name'],tuple(s['icons'])) for s in m['submenus'])))
    return tuple(out)

CATEGORIES=categories()
def palette_for(main,sub):
    if not 0<=main<len(CATEGORIES) or not 0<=sub<len(CATEGORIES[main].submenus):
        raise ValueError('Select a main menu and an icon type first.')
    return CATEGORIES[main].palette(sub)
