"""VISION LAB local native entry point; no browser server."""
import os,sys
from pathlib import Path
cache=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'VisionLab'/'matplotlib'
os.environ.setdefault('MPLCONFIGDIR',str(cache));os.environ.setdefault('QT_API','pyside6')
from PySide6.QtCore import QLibraryInfo,QTranslator
from PySide6.QtGui import QFont,QPalette,QColor
from PySide6.QtWidgets import QApplication,QMessageBox
from desktop.main_window import MainWindow
def create_app():
 app=QApplication.instance() or QApplication(sys.argv);app.setApplicationName('VISION LAB');app.setOrganizationName('VisionLab');app.setFont(QFont('Segoe UI',10));app.setStyle('Fusion')
 palette=QPalette()
 for role,color in [(QPalette.Window,'#F4F7FB'),(QPalette.WindowText,'#172438'),(QPalette.Base,'#FFFFFF'),(QPalette.AlternateBase,'#EFF5F9'),(QPalette.Text,'#172438'),(QPalette.Button,'#F9FBFE'),(QPalette.ButtonText,'#172438'),(QPalette.Highlight,'#008C95'),(QPalette.HighlightedText,'#FFFFFF')]:palette.setColor(role,QColor(color))
 app.setPalette(palette)
 translator=QTranslator(app);translator.load('qtbase_tr',QLibraryInfo.path(QLibraryInfo.TranslationsPath));app.installTranslator(translator);app._translator=translator
 return app
def main():
 app=create_app()
 if '--self-check' in sys.argv:
  from desktop.diagnostics import self_check
  return self_check(app,sys.argv[sys.argv.index('--self-check')+1])
 if '--layout-check' in sys.argv:
  from desktop.diagnostics import layout_check
  return layout_check(app,sys.argv[sys.argv.index('--layout-check')+1])
 try:window=MainWindow()
 except (OSError,ValueError,KeyError):
  QMessageBox.critical(None,'VISION LAB','Uygulama dosyaları eksik veya değiştirilmiş. Paket bütünlüğünü doğrulayın ve tam klasörü yeniden açın.');return 2
 window.show();return app.exec()
if __name__=='__main__':raise SystemExit(main())
