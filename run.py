from pathlib import Path
import sys,os,traceback
def startup_error(kind,value,tb):
    message=''.join(traceback.format_exception(kind,value,tb))
    if '--smoke-test' in sys.argv:
        target=Path(sys.argv[sys.argv.index('--smoke-test')+1]+'.error.txt')
    else:
        target=Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'.config')))/'SC4 Icon Studio'/'startup-error.txt'
    try:
        target.parent.mkdir(parents=True,exist_ok=True);target.write_text(message,encoding='utf-8')
    except OSError:pass
    sys.__excepthook__(kind,value,tb)
sys.excepthook=startup_error
if '--capture' in sys.argv or '--smoke-test' in sys.argv:os.environ.setdefault('SC4_OFFLINE_TEST','1')
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont, QIcon
from sc4studio.window import StudioWindow
if sys.platform == "win32":
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("MetroCityCentre.SC4IconStudio")
app=QApplication(sys.argv)
app.setFont(QFont("Segoe UI",10))
app.setApplicationName("SC4 Icon Studio")
app.setWindowIcon(QIcon(str(Path(__file__).resolve().parent/'assets/theme/mcc-studio.ico')))
win=StudioWindow()
if '--smoke-test' in sys.argv:
    import json
    from sc4studio.engine import CATALOG,render
    from sc4studio.tracing import trace_image
    from PIL import Image,ImageDraw
    image=Image.new('RGBA',(100,100));ImageDraw.Draw(image).rectangle((20,20,80,80),fill='white')
    from sc4studio.online import svg_sprite,validate_endpoint
    assert len(svg_sprite(b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M4 4h16v16H4z"/></svg>'))==3872
    sprite,_=trace_image(image)
    assert len(sprite)==3872 and render(1,1,0).size==(176,44)
    assert len(CATALOG['names'])>=15 and win.current_image is not None
    Path(sys.argv[sys.argv.index('--smoke-test')+1]).write_text(json.dumps({'status':'passed','python':sys.version,'icons':len(CATALOG['names'])}),encoding='utf-8')
    sys.exit(0)
if '--capture' in sys.argv:
    out=Path(sys.argv[sys.argv.index('--capture')+1]);out.mkdir(parents=True,exist_ok=True)
    win.resize(1536,1024);win.show();app.processEvents()
    win.grab().save(str(out/'01-choose.png'))
    win.all.setChecked(True);win.select_tile(0);app.processEvents();win.grab().save(str(out/'02-library-15.png'))
    win.switch(1);app.processEvents();win.grab().save(str(out/'03-import.png'))
    win.switch(2);app.processEvents();win.grab().save(str(out/'04-generate.png'))
    for name,file in [('Settings','06-settings.png'),('About','07-about.png'),('Report a Problem','08-report.png')]:
        d=win.make_dialog(name);d.show();app.processEvents()
        d.grab().save(str(out/file));d.close();app.processEvents()
    from sc4studio.engine import CATALOG
    win.switch(0);win.main.setCurrentIndex(1)
    win.all.setChecked(True)
    icon=CATALOG['names'].index('Apartment tower')
    win.icon=icon;win.page_index=0;win.refresh();app.processEvents()
    win.grab().save(str(out/'10-reference-layout.png'))
    d=win.make_dialog('Report a Problem');d.show();app.processEvents()
    d.fields["Title *"].setText("Example issue")
    d.fields["Description *"].setPlainText("Example description for visual review.")
    d.fields["Email *"].setText("example@example.com")
    for stage in range(3):
        d.stage(stage);app.processEvents();d.grab().save(str(out/f'09-report-stage-{stage+1}.png'))
    d.close()
    sys.exit(0)
win.show()
sys.exit(app.exec())
