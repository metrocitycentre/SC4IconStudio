from pathlib import Path
import sys,os,traceback
# Nuitka extracts one-file resources beside the entry module. The launcher
# path in sys.argv[0] can instead point at the original executable.
sys._sc4_studio_bundle_root = str(Path(__file__).resolve().parent)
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
    import json,tempfile,time
    callback_errors=[]
    sys.excepthook=lambda kind,value,tb:callback_errors.append(''.join(traceback.format_exception(kind,value,tb)))
    from sc4studio.engine import CATALOG
    from sc4studio.online import svg_sprite,process_candidate
    from sc4studio.categories import CATEGORIES
    from sc4studio.tracing import trace_image
    from PIL import Image,ImageDraw
    image=Image.new('RGBA',(100,100));ImageDraw.Draw(image).rectangle((20,20,80,80),fill='white')
    assert len(svg_sprite(b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M4 4h16v16H4z"/></svg>'))==3872
    assert len(trace_image(image)[0])==3872 and len(process_candidate(image))==3872
    win.show();app.processEvents()
    assert len(win.tiles)==25 and len(win.results)>0
    win.palette_search.restore('Zoning')
    win.search.setText('Office');win.select_tile(0);app.processEvents()
    assert win.current_image and win.current_image.size==(176,44)
    from PySide6.QtCore import QEvent,QPointF,Qt
    from PySide6.QtGui import QMouseEvent
    point=win.game.icon_rect().center()
    def mouse_event(kind,button,buttons):
        event=QMouseEvent(kind,point,QPointF(win.game.mapToGlobal(point.toPoint())),button,buttons,Qt.KeyboardModifier.NoModifier)
        QApplication.sendEvent(win.game,event)
    # Send Qt events directly: offscreen platforms cannot reliably move the OS cursor.
    mouse_event(QEvent.Type.MouseMove,Qt.MouseButton.NoButton,Qt.MouseButton.NoButton)
    assert win.game.state()==3
    mouse_event(QEvent.Type.MouseButtonPress,Qt.MouseButton.LeftButton,Qt.MouseButton.LeftButton)
    assert win.game.state()==2
    mouse_event(QEvent.Type.MouseButtonRelease,Qt.MouseButton.LeftButton,Qt.MouseButton.NoButton)
    assert win.game.state()==3
    app.processEvents();assert not win.game.grab().isNull()
    with tempfile.TemporaryDirectory() as folder:
        win.settings.output=folder;win.save_png()
        assert list(Path(folder).glob('*.png'))
    win.tabs.setCurrentIndex(1);win.palette_import.restore('Zoning')
    win.tabs.setCurrentIndex(2);assert win.draw_workspace.document.scene is not None
    from PySide6.QtGui import QPainterPath
    from PySide6.QtCore import QRectF
    from sc4studio.draw_model import record
    from sc4studio.draw_adapter import render_drawing
    workspace=win.draw_workspace
    from sc4studio.draw_workspace import TOOLS
    for tool in TOOLS:
        workspace.tool_buttons[tool].click()
        assert workspace.view.tool==tool and workspace.tool_buttons[tool].isChecked()
    workspace.tool_buttons['Select'].click()
    assert workspace.splitter.count()==3
    workspace.commands['Zoom In'].click()
    workspace.commands['Fit Canvas'].click()
    doc=workspace.document
    shape=QPainterPath();shape.addEllipse(QRectF(72,72,112,112))
    doc.add(record(shape,'Smoke circle'));doc.history.undo();doc.history.redo()
    sprite,colours=render_drawing(doc);assert len(sprite)==3872
    import copy
    before=copy.deepcopy(doc.data)
    start_ai=win.start_ai;win.start_ai=lambda:None
    cfg=copy.copy(win.settings);cfg.icon_template='square'
    assert win.apply_settings(cfg) and win.draw_workspace.view.square
    assert doc.data==before
    square_image=win.current_image
    cfg=copy.copy(win.settings);cfg.icon_template='circle'
    assert win.apply_settings(cfg) and not win.draw_workspace.view.square
    win.start_ai=start_ai
    assert doc.data==before and square_image.tobytes()!=win.current_image.tobytes()
    with tempfile.TemporaryDirectory() as folder:
        drawing=Path(folder)/'smoke.sc4draw';doc.save(drawing);doc.reset(doc.empty());doc.open(drawing)
        win.draw_changed();assert win.current_image is not None
        win.settings.output=folder;win.save_png();assert list(Path(folder).glob('*.png'))
    doc.reset(doc.empty())
    win.tabs.setCurrentIndex(3);win.palette_generate.restore('Civic')
    win.generator.generate_raw=lambda *args:[image]
    win.provider_ready=True;win.prompt.setText('house');win.generate_icon()
    deadline=time.monotonic()+10
    while win.generated is None and time.monotonic()<deadline:app.processEvents();time.sleep(.01)
    assert win.generated and win.current_image
    win.select_generated_mode(True);assert win.generated_colour_mode
    win.select_generated_mode(False);assert not win.generated_colour_mode
    win.tabs.setCurrentIndex(0)
    for name in ('Settings','About','Report a Problem'):
        d=win.make_dialog(name);assert d
        if name=='About':assert d.egg_trigger
        if name=='Report a Problem':assert not d.verify.isEnabled() and d.cards[0].check.isChecked()
        d.close()
    assert not callback_errors, '\n'.join(callback_errors)
    Path(sys.argv[sys.argv.index('--smoke-test')+1]).write_text(json.dumps({'status':'passed','python':sys.version,'icons':len(CATALOG['names']),'page_size':25,'checks':['render','trace','export','preview','single-generation','draw-toolbar-splitter','circle-square-switch','draw-edit-save-open-export','dialogs']}),encoding='utf-8')
    win.close();sys.exit(0)
if '--capture' in sys.argv:
    out=Path(sys.argv[sys.argv.index('--capture')+1]);out.mkdir(parents=True,exist_ok=True)
    win.resize(1440,820);win.show();app.processEvents()
    win.grab().save(str(out/'01-search.png'))
    win.palette_search.restore('Zoning');win.select_tile(0);app.processEvents()
    app.processEvents();win.grab().save(str(out/'02-in-game.png'))
    win.tabs.setCurrentIndex(1);app.processEvents();win.grab().save(str(out/'03-import.png'))
    win.tabs.setCurrentIndex(2);app.processEvents();win.grab().save(str(out/'04-draw.png'))
    win.tabs.setCurrentIndex(3);app.processEvents();win.grab().save(str(out/'05-generate.png'))
    for name,file in [('Settings','05-settings.png'),('About','06-about.png'),('Report a Problem','07-report.png')]:
        d=win.make_dialog(name);d.show();app.processEvents();d.grab().save(str(out/file));d.close()
    win.close();sys.exit(0)
win.show()
sys.exit(app.exec())
