"""Desktop tests use procedural fixtures; no dataset selection or research modification."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import unittest,time,tempfile,csv,io
from pathlib import Path
from unittest.mock import patch
import numpy as np
from PySide6.QtCore import Qt,QPoint,QTimer
from PySide6.QtTest import QTest
from PySide6.QtGui import QPaintDevice
from PySide6.QtWidgets import QDialog
from run_desktop import create_app
from desktop.main_window import MainWindow
from desktop.workers import Worker
from desktop.widgets.controls import UI_METHODS
from desktop.pages.information import InformationPage
from desktop.pages.results import SECTIONS
from lowlight.results import GROUPS,artifact
from lowlight.algorithms import METHODS
from lowlight.interactive import apply
from lowlight.image_io import png,decode,histogram
ROOT=Path(__file__).resolve().parents[1]
APPROVED_METHODS={
 'he':'Histogram Eşitleme','clahe':'CLAHE','gamma':'Gamma Düzeltme',
 'log':'Logaritmik Dönüşüm','ssr':'Tek Ölçekli Retinex (SSR)',
 'msr':'Çok Ölçekli Retinex (MSR)','lime':'LIME Esinli Yöntem',
 'dcp':'Ters Karanlık Kanal (DCP)','selected':'Önerilen Hibrit Yöntem'}
class DesktopTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.app=create_app()
 def setUp(self):
  self.window=MainWindow(auto_run=False);self.window.message=lambda text:setattr(self.window,'last_message',text)
 def tearDown(self):
  self.drain();self.window.close();self.app.processEvents()
 def drain(self):
  deadline=time.monotonic()+30
  while self.window.jobs and time.monotonic()<deadline:self.app.processEvents();time.sleep(.005)
  self.assertFalse(self.window.jobs);self.app.processEvents();self.assertFalse(self.window.last_error)
 def image(self):return np.random.default_rng(42).integers(0,80,(192,256,3),dtype=np.uint8)
 def test_startup_default_and_three_pages(self):
  self.assertEqual(self.window.stack.count(),3);self.assertEqual(len(self.window.nav.buttons),3)
  self.assertEqual([b.text() for b in self.window.nav.buttons],['Görüntü İyileştirme','Yöntem Karşılaştırması','Deney Sonuçları'])
  c=self.window.enhancement.controls
  self.assertEqual({c.method.itemData(i):c.method.itemText(i) for i in range(c.method.count())},APPROVED_METHODS)
  self.assertEqual(UI_METHODS,APPROVED_METHODS);self.assertEqual(c.method.currentData(),'selected')
  self.assertFalse(c.bilateral.isChecked());self.assertTrue(c.gamma.isHidden());self.assertFalse(c.bilateral.isHidden())
 def test_navigation(self):
  for i,b in enumerate(self.window.nav.buttons):b.click();self.assertEqual(self.window.stack.currentIndex(),i);self.assertTrue(b.isChecked())
 def test_thirteen_method_worker_pixel_equivalence(self):
  im=self.image()
  for method in METHODS:
   rows=[];w=Worker(1,im,[method],{});w.signals.done.connect(lambda token,result,error:rows.append((result,error)));w.run();self.assertFalse(rows[0][1]);np.testing.assert_array_equal(rows[0][0][0]['image'],apply(im,method)[0])
 def test_parameter_controls_disable_incompatible_combinations(self):
  self.window.show();self.app.processEvents();c=self.window.enhancement.controls
  for method in APPROVED_METHODS:
   c.method.setCurrentIndex(c.method.findData(method));self.app.processEvents()
   fields={'he':{'space'},'gamma':{'space','gamma'},'clahe':{'space','clip','tiles'}}.get(method,set())
   for name in ('space','gamma','clip','tiles'):
    self.assertEqual(getattr(c,name).isVisible(),name in fields,(method,name))
    self.assertEqual(c.field_labels[name].isVisible(),name in fields,(method,name,'label'))
   self.assertEqual(c.bilateral.isVisible(),method=='selected')
   self.assertEqual(self.window.enhancement.auto_card.isVisible(),method=='selected')
   self.assertEqual(c.space.count(),4 if method in ('gamma','clahe','he') else 1)
  c.method.setCurrentIndex(c.method.findData('gamma'))
  for exponent in ['0.4','0.5','0.7']:c.gamma.setCurrentText(exponent);self.assertEqual(c.options()['gamma'],float(exponent))
  c.method.setCurrentIndex(c.method.findData('clahe'))
  for clip in ['2','3','4']:
   for tiles in range(2):
    c.clip.setCurrentText(clip);c.tiles.setCurrentIndex(tiles);self.assertEqual(c.options()['clip'],int(clip));self.assertEqual(c.options()['tiles'],(8,16)[tiles])
  c.method.setCurrentIndex(c.method.findData('selected'));c.bilateral.setChecked(True)
  self.assertEqual(c.options(),{'space':'lab','bilateral':True,'strength':'light'})
 def test_unicode_image_loading_and_invalid_input(self):
  with tempfile.TemporaryDirectory(prefix='visionlab-desktop-test-') as directory:
   path=Path(directory)/'düşük_ışık_örneği.png';path.write_bytes(png(self.image()));self.assertTrue(self.window.load_image(path));np.testing.assert_array_equal(self.window.image,self.image());path.write_bytes(b'invalid');self.assertFalse(self.window.load_image(path));self.assertIn('Görüntü açılamadı',self.window.last_message)
 def test_background_processing_keeps_event_loop_alive(self):
  ticks=[];timer=QTimer();timer.setInterval(5);timer.timeout.connect(lambda:ticks.append(1));timer.start()
  original=apply
  def slow(*args,**kwargs):time.sleep(.12);return original(*args,**kwargs)
  with patch('desktop.workers.apply',side_effect=slow):
   self.window.run_workspace(self.window.enhancement);self.assertTrue(self.window.busy);self.assertFalse(self.window.enhancement.controls.run.isEnabled());self.drain()
  timer.stop();self.assertEqual(self.window.last_delivery_thread,self.window.thread());self.assertGreater(len(ticks),5);self.assertIsNotNone(self.window.enhancement.row)
 def test_old_result_cannot_replace_new_input(self):
  self.window.run_workspace(self.window.enhancement);self.window.load_image(ROOT/'data/dark_interior.jpg');self.drain();self.assertIsNone(self.window.enhancement.row);self.assertEqual(self.window.image.shape[:2],(889,500))
 def test_automatic_values_and_histogram(self):
  self.window.run_workspace(self.window.enhancement);self.drain();p=self.window.enhancement
  params=p.row['parameters']
  self.assertIn('Karışım katsayısı',p.auto.toolTip())
  for key,prefix in [('gamma_applied','p '),('clip_applied','clip '),('alpha_applied','α ')]:
   self.assertIsInstance(params[key],float);self.assertIn(prefix+f'{params[key]:.4f}',p.auto.text())
  self.assertEqual(p.stage_status.text(),'Uygulandı');self.assertIn('ızgara 8×8',p.auto.text())
  self.assertEqual(p.histogram.original_counts,histogram(self.window.image))
  self.assertEqual(p.histogram.enhanced_counts,histogram(p.row['image']))
  self.assertEqual(sum(p.histogram.enhanced_counts),self.window.image.shape[0]*self.window.image.shape[1])
 def test_viewer_modes_divider_and_coordinate_mapping(self):
  self.window.show();self.app.processEvents()
  v=self.window.enhancement.viewer;im=self.image();v.resize(640,300);v.set_images(im,im);v.set_mode('wipe');self.assertEqual(v.mapping_rect().width()/v.mapping_rect().height(),256/192)
  v.show();self.app.processEvents();QTest.mousePress(v,Qt.LeftButton,pos=QPoint(v.width()//2,100));QTest.mouseMove(v,QPoint(v.width()*3//4,100));QTest.mouseRelease(v,Qt.LeftButton,pos=QPoint(v.width()*3//4,100));self.assertAlmostEqual(v.divider,.75,places=2)
  for mode in ['side','original','enhanced','wipe']:v.set_mode(mode);self.assertGreater(v.mapping_rect().width(),0)
  v.one_to_one();self.assertAlmostEqual(v.mapping_rect().width()*v.devicePixelRatioF(),256);v.fit();self.assertEqual(v.zoom,1)
 def test_missing_reference_and_model_statuses(self):
  with patch('lowlight.metrics.service.backend',side_effect=ValueError('missing model')):
   self.window.run_workspace(self.window.enhancement);self.drain()
  row=self.window.enhancement.row;self.assertIsNone(row['metrics']['niqe']);self.assertIsNone(row['metrics']['psnr_db']);self.assertEqual(self.window.enhancement.metric_labels['psnr_db'].text(),'Referans gerekli')
 def test_valid_reference_and_mismatched_reference(self):
  self.window.reference=self.window.image.copy();self.window.aligned=False;self.window.run_workspace(self.window.enhancement);self.drain();self.assertIsNone(self.window.enhancement.row['metrics']['psnr_db'])
  self.window.aligned=True;self.window.run_workspace(self.window.enhancement);self.drain();self.assertIsNotNone(self.window.enhancement.row['metrics']['psnr_db'])
  self.window.reference=self.window.reference[:100];self.window.run_workspace(self.window.enhancement);self.drain();self.assertIsNone(self.window.enhancement.row['metrics']['ssim'])
 def test_png_save_unicode_and_exclusive_write(self):
  self.window.run_workspace(self.window.enhancement);self.drain()
  with tempfile.TemporaryDirectory(prefix='visionlab-desktop-test-') as directory:
   path=Path(directory)/'iyileştirilmiş.png'
   with patch('desktop.main_window.dialog_path',return_value=str(path)):
    self.window.save_image(self.window.enhancement);np.testing.assert_array_equal(decode(path.read_bytes()),self.window.enhancement.row['image']);before=path.read_bytes();self.window.save_image(self.window.enhancement);self.assertEqual(path.read_bytes(),before);self.assertIn('zaten var',self.window.last_message)
 def test_comparison_and_csv_export(self):
  self.window.run_comparison();self.drain();self.assertEqual(len(self.window.comparison.rows),4);self.assertEqual(self.window.comparison.table.rowCount(),4)
  self.assertEqual(len(self.window.comparison.viewers),5);self.assertEqual(self.window.comparison.viewers[0].mode,'original')
  with tempfile.TemporaryDirectory(prefix='visionlab-desktop-test-') as directory:
   path=Path(directory)/'karşılaştırma.csv'
   with patch('desktop.main_window.dialog_path',return_value=str(path)):self.window.export_comparison()
   text=path.read_text(encoding='utf-8-sig');self.assertIn('Referans gerekli',text);self.assertIn('NIQE_durumu',text)
   records=list(csv.DictReader(io.StringIO(text)));self.assertEqual(len(records),4)
   for record,row in zip(records,self.window.comparison.rows):
    self.assertEqual(record['Yöntem'],APPROVED_METHODS[row['method']])
    self.assertEqual(float(record['NIQE']),row['metrics']['niqe']);self.assertEqual(float(record['Süre_ms']),row['runtime_ms'])
    self.assertEqual(record['PSNR_dB'],'Referans gerekli');self.assertEqual(record['SSIM'],'Referans gerekli')
 def test_scientific_dashboard_all_groups_and_figures(self):
  p=self.window.results;seen=set()
  self.assertEqual([p.sections.tabText(i) for i in range(p.sections.count())],SECTIONS)
  with patch('desktop.workers.apply',side_effect=AssertionError('Scientific display must remain read only')):
   for section in range(3):
    p.sections.setCurrentIndex(section)
    for i in range(p.group.count()):
     p.group.setCurrentIndex(i);seen.add(p.filename);self.assertGreater(p.table.rowCount(),0)
     for dataset in range(p.dataset.count()):
      p.dataset.setCurrentIndex(dataset)
      self.assertTrue(all(r['dataset']==p.dataset.currentData() for r in p.filtered_rows))
   p.sections.setCurrentIndex(3);figure_ids=set()
   for i in range(p.figure.count()):
    p.figure.setCurrentIndex(i);self.assertFalse(p.view.pix.isNull());figure_ids.add(p.figure.currentData()['id'])
  self.assertEqual(seen,set(GROUPS.values()));self.assertEqual(p.figure.count(),len(p.figure_records))
  self.assertTrue({'F12_SUCCESS','F13_SYNTHETIC_FAILURE','F14_REAL_FAILURE'}.issubset(figure_ids))
 def test_all_method_information_is_available(self):
  c=self.window.enhancement.controls;c.method.setCurrentIndex(c.method.findData('gamma'));opened=[]
  def inspect(dialog):
   p=dialog.findChild(InformationPage);self.assertIsNotNone(p);opened.append(dialog.windowTitle())
   self.assertEqual(p.methods.currentData(),'gamma')
   self.assertEqual({p.methods.itemData(i):p.methods.itemText(i) for i in range(p.methods.count())},APPROVED_METHODS)
   for i in range(p.methods.count()):
    p.methods.setCurrentIndex(i);self.assertIn('Matematik',p.text.toPlainText());self.assertIn('Kaynaklar',p.text.toPlainText());self.assertIn(p.methods.currentText(),p.text.toPlainText())
   return 0
  with patch.object(QDialog,'exec',new=inspect):self.window.show_method_information()
  self.assertEqual(opened,['Yöntem Bilgileri'])
 def test_safe_shutdown_with_pending_worker(self):
  self.window.show();self.window.run_workspace(self.window.enhancement);self.window.close();self.assertTrue(self.window.closing);self.drain();QTest.qWait(10);self.app.processEvents();self.assertFalse(self.window.isVisible())

 def test_changed_settings_invalidate_previous_output(self):
  self.window.run_workspace(self.window.enhancement);self.drain();self.assertIsNotNone(self.window.enhancement.row);self.window.enhancement.controls.method.setCurrentIndex(2);self.assertIsNone(self.window.enhancement.row);self.assertFalse(self.window.enhancement.save.isEnabled())

 def test_zoom_pan_and_fullscreen(self):
  self.window.show();self.app.processEvents()
  from PySide6.QtCore import QPointF
  from PySide6.QtGui import QWheelEvent
  v=self.window.enhancement.viewer;v.resize(640,300);v.set_images(self.image(),self.image());v.show();self.app.processEvents()
  event=QWheelEvent(QPointF(100,80),QPointF(100,80),QPoint(),QPoint(0,120),Qt.NoButton,Qt.NoModifier,Qt.NoScrollPhase,False);v.wheelEvent(event);self.assertGreater(v.zoom,1)
  before=QPointF(v.pan);QTest.mousePress(v,Qt.LeftButton,pos=QPoint(20,70));QTest.mouseMove(v,QPoint(60,90));QTest.mouseRelease(v,Qt.LeftButton,pos=QPoint(60,90));self.assertNotEqual(v.pan,before)
  states=[]
  def close_fullscreen():
   from PySide6.QtWidgets import QDialog
   dialogs=[d for d in self.app.topLevelWidgets() if isinstance(d,QDialog) and d.windowTitle()=='VISION LAB — Tam ekran karşılaştırma']
   for d in dialogs:states.append(d.isFullScreen());d.close()
  QTimer.singleShot(50,close_fullscreen);v.full_screen();self.assertEqual(states,[True])

 def test_identical_valid_reference_reports_infinity(self):
  # Original is always a visual control, not a selectable enhancement. Use a
  # genuine public method with its exact output as the aligned reference.
  self.window.reference=apply(self.window.image,'gamma')[0];self.window.aligned=True
  for key,check in self.window.comparison.methods.items():check.setChecked(key=='gamma')
  self.window.run_comparison();self.drain();p=self.window.comparison
  columns={p.table.horizontalHeaderItem(i).text():i for i in range(p.table.columnCount())}
  self.assertEqual([r['method'] for r in p.rows],['gamma']);self.assertEqual(len(p.viewers),2);self.assertEqual(p.viewers[0].mode,'original')
  self.assertIsNone(p.rows[0]['metrics']['psnr_db']);self.assertTrue(p.rows[0]['metrics']['reference_status'].startswith('Pikseller aynı'))
  self.assertEqual(p.table.item(0,columns['PSNR (dB)']).text(),'∞ (eş pikseller)')
  self.assertEqual(float(p.table.item(0,columns['SSIM']).text()),1)

 def test_enhanced_only_does_not_mislabel_unprocessed_image(self):
  v=self.window.enhancement.viewer;v.resize(640,300);v.set_images(np.full((192,256,3),255,np.uint8));v.set_mode('enhanced');v.show();self.app.processEvents();self.assertEqual(v.grab().toImage().pixelColor(v.width()//2,80).name(),'#0f2133')
 def test_conflicting_actions_disabled_during_work(self):
  self.window.run_workspace(self.window.enhancement);self.assertFalse(self.window.comparison.aligned.isEnabled());self.assertTrue(all(not c.isEnabled() for c in self.window.comparison.methods.values()));self.drain();self.assertTrue(self.window.comparison.aligned.isEnabled())
  c=self.window.enhancement.controls;c.method.setCurrentIndex(c.method.findData('gamma'));c.gamma.setCurrentText('0.7')
  c.method.setCurrentIndex(c.method.findData('clahe'));c.clip.setCurrentText('4');c.tiles.setCurrentIndex(1)
  c.method.setCurrentIndex(c.method.findData('selected'))
  self.assertEqual(c.options(),{'space':'lab','bilateral':False,'strength':'light'})
  self.assertTrue(c.gamma.isHidden());self.assertTrue(c.clip.isHidden());self.assertTrue(c.tiles.isHidden())
  self.assertFalse(c.bilateral.isHidden())
 def test_corrupt_startup_uses_turkish_error(self):
  from run_desktop import main
  with patch('run_desktop.MainWindow',side_effect=ValueError('asset')),patch('run_desktop.QMessageBox.critical') as message:
   self.assertEqual(main(),2);self.assertIn('eksik veya değiştirilmiş',message.call_args.args[2])

 def test_all_nine_public_methods_execute_through_ui(self):
  with tempfile.TemporaryDirectory(prefix='visionlab-desktop-test-') as directory:
   image=self.image();path=Path(directory)/'input.png';path.write_bytes(png(image));self.assertTrue(self.window.load_image(path))
   c=self.window.enhancement.controls
   for method in APPROVED_METHODS:
    with self.subTest(method=method):
     c.method.setCurrentIndex(c.method.findData(method));options=c.options()
     self.window.run_workspace(self.window.enhancement);self.drain();row=self.window.enhancement.row
     self.assertEqual(row['method'],method);self.assertEqual(row['image'].dtype,np.uint8)
     np.testing.assert_array_equal(row['image'],apply(image,method,**options)[0])
     self.assertTrue(self.window.enhancement.save.isEnabled())

 def test_comparison_limit_and_optional_reference_controls(self):
  p=self.window.comparison
  self.assertEqual(set(p.methods),set(APPROVED_METHODS));self.assertEqual(len(p.selected_methods()),4)
  self.assertTrue(p.reference_controls.isHidden());p.advanced.setChecked(True);self.assertFalse(p.reference_controls.isHidden())
  self.assertFalse(p.methods['log'].isEnabled());p.methods['log'].setChecked(True)
  self.assertFalse(p.methods['log'].isChecked());self.assertEqual(len(p.selected_methods()),4)
  p.methods['he'].setChecked(False);self.assertTrue(p.methods['log'].isEnabled());p.methods['log'].setChecked(True)
  self.assertEqual(len(p.selected_methods()),4)
  for ref,aligned,count in [(None,False,6),(self.window.image.copy(),False,6),(self.window.image[:100],True,6),(self.window.image.copy(),True,8)]:
   self.window.reference=ref;self.window.aligned=aligned;p.reset();self.assertEqual(p.table.columnCount(),count)
  for check in p.methods.values():check.setChecked(False)
  self.assertFalse(p.run.isEnabled());self.assertEqual(len(p.viewers),1);self.assertEqual(p.viewers[0].mode,'original')

 def test_qt_metric_virtual_remains_callable(self):
  p=self.window.results
  self.assertGreater(p.metric(QPaintDevice.PdmDpiX),0)
  self.window.show();self.window.navigate(2)
  for section in range(4):
   p.sections.setCurrentIndex(section);self.app.processEvents();p.grab();self.assertGreater(p.metric(QPaintDevice.PdmDpiY),0)
  self.window.close();self.app.processEvents()

 def test_scientific_export_preserves_approved_csv(self):
  p=self.window.results;sent=[]
  with patch.object(self.window,'save_bytes',side_effect=lambda *args:sent.append(args)):
   for section in range(3):
    p.sections.setCurrentIndex(section)
    for i in range(p.group.count()):
     p.group.setCurrentIndex(i);p.export();self.assertEqual(sent[-1][0],artifact(p.filename).read_bytes())
  self.assertEqual(len(sent),len(GROUPS))
