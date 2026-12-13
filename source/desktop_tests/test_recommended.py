"""Small procedural checks for the interactive recommendation; no research selection."""
import os,unittest,time
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import cv2,numpy as np
from run_desktop import create_app
from desktop.main_window import MainWindow
from lowlight.recommended import enhance
from lowlight.interactive import apply
from lowlight.algorithms import apply as frozen_apply,METHODS

class RecommendedPolicyTests(unittest.TestCase):
 def image(self):
  y,x=np.indices((192,256));return np.stack([(x%80)+1,(y%70)+1,((x+y)%90)+1],axis=2).astype(np.uint8)
 def test_deterministic_shape_and_input_preservation(self):
  image=self.image();before=image.copy()
  for strength in ('light','balanced','strong'):
   out,p=enhance(image,strength);again,q=enhance(image,strength)
   np.testing.assert_array_equal(out,again);np.testing.assert_array_equal(image,before)
   self.assertEqual(out.shape,image.shape);self.assertEqual(out.dtype,np.uint8);self.assertEqual(p,q)
 def test_highlights_and_no_new_saturated_channels(self):
  rng=np.random.default_rng(7);image=rng.integers(0,256,(192,256,3),dtype=np.uint8)
  image[:40]=rng.integers(230,256,(40,256,3),dtype=np.uint8)
  for strength in ('light','balanced','strong'):
   out,p=enhance(image,strength)
   self.assertFalse(np.any((out==255)&(image<255)))
   np.testing.assert_array_equal(out[:40],image[:40])
 def test_bright_and_constant_guards(self):
  bright=np.repeat(np.tile(np.linspace(165,250,256).astype(np.uint8),(192,1))[:,:,None],3,axis=2)
  for image in [bright,np.zeros_like(bright),np.full_like(bright,45),np.full_like(bright,255)]:
   for strength in ('light','balanced','strong'):
    out,p=enhance(image,strength,True);np.testing.assert_array_equal(out,image);self.assertFalse(p['stages_applied'])
 def test_effect_levels_and_dark_visibility(self):
  image=self.image();means=[]
  for strength in ('light','balanced','strong'):
   out,p=enhance(image,strength);means.append(float(cv2.cvtColor(out,cv2.COLOR_BGR2YCrCb)[:,:,0].mean()))
   self.assertEqual(p['strength'],strength);self.assertTrue(p['stages_applied'])
  self.assertLess(means[0],means[1]);self.assertLess(means[1],means[2])
  self.assertGreater(means[1],cv2.cvtColor(image,cv2.COLOR_BGR2YCrCb)[:,:,0].mean()+15)
 def test_other_methods_and_historical_implementation(self):
  image=self.image()
  for method in METHODS:
   if method=='selected':continue
   np.testing.assert_array_equal(apply(image,method)[0],frozen_apply(image,method)[0])
  self.assertNotEqual(apply(image,'selected')[1].get('policy_id'),frozen_apply(image,'selected')[1].get('policy_id'))
 def test_validation_and_bilateral(self):
  for invalid in ['','unknown']:
   with self.assertRaises(ValueError):enhance(self.image(),invalid)
  with self.assertRaises(ValueError):apply(self.image(),'gamma',strength='strong')
  for bilateral in [False,True]:
   out,p,_=apply(self.image(),'selected',bilateral=bilateral);self.assertEqual(p['bilateral'],bilateral);self.assertFalse(np.any((out==255)&(self.image()<255)))

class RecommendedUITests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.app=create_app()
 def setUp(self):self.window=MainWindow(auto_run=False);self.window.show();self.app.processEvents()
 def tearDown(self):
  while self.window.jobs:self.app.processEvents();time.sleep(.005)
  self.window.close();self.app.processEvents()
 def test_single_default_effect_control_and_method_visibility(self):
  c=self.window.enhancement.controls;self.assertEqual(c.method.count(),9)
  self.assertEqual([c.strength.itemText(i) for i in range(c.strength.count())],['Hafif','Dengeli','Güçlü'])
  self.assertEqual(c.strength.currentData(),'light');self.assertTrue(c.strength.isVisible())
  c.method.setCurrentIndex(c.method.findData('gamma'));self.assertFalse(c.strength.isVisible());self.assertNotIn('strength',c.options())
 def test_worker_uses_effect_and_setting_invalidates(self):
  p=self.window.enhancement;p.controls.strength.setCurrentIndex(2);self.window.run_workspace(p)
  deadline=time.monotonic()+30
  while self.window.jobs and time.monotonic()<deadline:self.app.processEvents();time.sleep(.005)
  self.assertFalse(self.window.jobs);self.assertFalse(self.window.last_error)
  self.assertEqual(p.row['parameters']['strength'],'strong');self.assertIn('koruma %20–85',p.auto.text())
  self.assertIn('Güçlü',p.auto.toolTip());p.controls.strength.setCurrentIndex(0)
  self.assertIsNone(p.row);self.assertFalse(p.save.isEnabled())
 def test_target_resolution_effect_control_layout(self):
  p=self.window.enhancement
  for width,height in [(1366,768),(1920,1080)]:
   self.window.resize(width,height);self.app.processEvents();self.app.processEvents()
   for strength in range(3):
    p.controls.strength.setCurrentIndex(strength)
    for control in [p.controls.method,p.controls.strength,p.controls.bilateral,p.controls.run,p.inspector]:
     origin=control.mapTo(p,control.rect().topLeft())
     self.assertGreaterEqual(origin.x(),0);self.assertLessEqual(origin.x()+control.width(),p.width())
     self.assertLessEqual(origin.y()+control.height(),p.height())

 def test_enhancement_and_comparison_share_light_default(self):
  w=self.window;w.image=np.random.default_rng(42).integers(0,80,(192,256,3),dtype=np.uint8)
  w.run_workspace(w.enhancement)
  deadline=time.monotonic()+40
  while w.jobs and time.monotonic()<deadline:self.app.processEvents();time.sleep(.005)
  self.assertFalse(w.jobs);self.assertFalse(w.last_error)
  enhanced=w.enhancement.row
  self.assertEqual(enhanced['parameters']['strength'],'light')
  w.run_comparison()
  deadline=time.monotonic()+40
  while w.jobs and time.monotonic()<deadline:self.app.processEvents();time.sleep(.005)
  self.assertFalse(w.jobs);self.assertFalse(w.last_error)
  selected=next(row for row in w.comparison.rows if row['method']=='selected')
  self.assertEqual(selected['parameters'],enhanced['parameters'])
  self.assertFalse(selected['parameters']['scientific_policy'])
  np.testing.assert_array_equal(selected['image'],enhanced['image'])
  c=w.enhancement.controls;c.strength.setCurrentIndex(2)
  c.method.setCurrentIndex(c.method.findData('gamma'));c.method.setCurrentIndex(c.method.findData('selected'))
  self.assertEqual(c.strength.currentData(),'light')
