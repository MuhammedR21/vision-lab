# Native Qt Widgets one-directory application; no browser/server assets.
from pathlib import Path
root=Path(SPECPATH).parent
datas=[]
for directory in ['data','scientific','licenses','desktop/resources']:
 datas.append((str(root/directory),directory))
for name in ['locked_candidate.json','model_assets.json','approved_artifacts.json','pixel_goldens.json']:
 datas.append((str(root/'configs'/name),'configs'))
datas += [(str(root/'lowlight/policy.json'),'lowlight'),(str(root/'lowlight/metrics/models'),'lowlight/metrics/models')]
# Supply inspectable application source/build recipe; Qt remains dynamically replaceable.
for folder in ['desktop','lowlight','packaging_desktop']:
 for p in (root/folder).rglob('*.py'):
  if '__pycache__' not in p.parts:datas.append((str(p),'SOURCE/'+p.parent.relative_to(root).as_posix()))
for name in ['run_desktop.py','methods.py','evaluation.py','requirements-desktop.txt','requirements-desktop.lock','build_desktop.py']:
 datas.append((str(root/name),'SOURCE'))
datas.append((str(root/'packaging_desktop/visionlab.spec'),'SOURCE/packaging_desktop'))
a=Analysis([str(root/'run_desktop.py')],pathex=[str(root)],binaries=[],datas=datas,hiddenimports=['matplotlib.backends.backend_qtagg'],hookspath=[],hooksconfig={'matplotlib':{'backends':['QtAgg']}},runtime_hooks=[],excludes=['tkinter','PyQt5','PyQt6','PySide2','streamlit','IPython','notebook','PySide6.QtQml','PySide6.QtQuick','PySide6.QtWebEngineCore','PySide6.QtPdf','PySide6.QtPdfWidgets'],noarchive=False)
# JPG/PNG/ICO only. Exclude unused PDF/SVG/QML/Web plugin payloads and their DLLs.
filtered=[]
for entry in a.binaries:
 low=entry[0].replace(chr(92),'/').lower();name=Path(low).name
 if '/plugins/imageformats/' in low and name not in ['qjpeg.dll','qico.dll']:continue
 if '/plugins/iconengines/' in low:continue
 if name in ['qt6pdf.dll','qt6svg.dll','qt6svgwidgets.dll']:continue
 filtered.append(entry)
a.binaries=filtered
# Unused library demonstration datasets are not application assets.
a.datas=[entry for entry in a.datas if '/mpl-data/sample_data/' not in entry[0].replace(chr(92),'/').lower() and not entry[0].replace(chr(92),'/').lower().startswith('skimage/data/')]
pyz=PYZ(a.pure)
exe=EXE(pyz,a.scripts,[],exclude_binaries=True,name='VISION LAB',debug=False,bootloader_ignore_signals=False,strip=False,upx=False,console=False,icon=str(root/'desktop/resources/visionlab.ico'))
coll=COLLECT(exe,a.binaries,a.datas,strip=False,upx=False,name='VISION LAB')
