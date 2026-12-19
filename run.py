from pathlib import Path
import sys,os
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
    for stage in range(3):
        d.stage(stage);app.processEvents();d.grab().save(str(out/f'09-report-stage-{stage+1}.png'))
    d.close()
    sys.exit(0)
win.show()
sys.exit(app.exec())
