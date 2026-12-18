from pathlib import Path
import sys
root=Path(__file__).resolve().parent.parent
source=(root/'app/src/custom.c').read_text()
part=source[source.index('static int number('):source.index('static int findstring(')].replace('memset(hiMask','clearbuf(hiMask').replace('#include "intent.h"\nstatic int mirrorDrawing;\n','')
expected='/* Generated from custom.c by tests/sync-render-fixture.py. */\n'+part
path=root/'tests/render-fixture.h'
if '--check' in sys.argv:
    assert path.read_text()==expected, 'Refresh render-fixture.h'
else:
    path.write_text(expected)
