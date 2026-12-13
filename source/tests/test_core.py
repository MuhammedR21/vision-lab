"""Functional QA of frozen integration; procedural fixtures are not scientific selection data."""
import hashlib,json,math,tempfile,unittest,uuid,subprocess,sys
from pathlib import Path
from unittest.mock import patch
import cv2
import numpy as np
from lowlight.algorithms import apply,execute,METHODS,CONFIGS
from lowlight.image_io import decode,png,histogram
from lowlight.metrics.service import evaluate
from lowlight.datasets import preflight,safe_path,specification
from lowlight.output_store import allocate,write_bytes,write_json
ROOT=Path(__file__).resolve().parents[1]
class CoreTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cv2.setNumThreads(1);cv2.ocl.setUseOpenCL(False)
 def image(self):return np.random.default_rng(42).integers(0,80,(192,256,3),dtype=np.uint8)
 def test_385_independent_approved_pixel_goldens(self):
  y,x=np.indices((192,256))
  images={'gradient':np.stack([x%256,y%256,(x+y)%256],axis=2).astype(np.uint8),
   'dark_noise':self.image(),'severe_noise':np.random.default_rng(43).integers(0,8,(192,256,3),dtype=np.uint8),
   'constant':np.full((192,256,3),64,np.uint8),'normal':np.repeat(np.tile(np.linspace(180,255,256).astype(np.uint8),(192,1))[:,:,None],3,axis=2)}
  golden=json.loads((ROOT/'configs/pixel_goldens.json').read_bytes());count=0
  for fixture in golden['fixtures']:
   image=images[fixture['id']];before=image.copy();self.assertEqual(hashlib.sha256(image.tobytes()).hexdigest(),fixture['input_sha256'])
   for case in fixture['cases']:
    out,params=execute(image,case['operation']);self.assertEqual(hashlib.sha256(out.tobytes()).hexdigest(),case['output_sha256'],(fixture['id'],case['operation']))
    if case['parameters'] is not None:self.assertEqual(params,case['parameters'])
    np.testing.assert_array_equal(image,before);count+=1
  self.assertEqual(count,385)
 def test_all_live_methods(self):
  image=self.image()
  for method in METHODS:
   out,params,elapsed=apply(image,method)
   self.assertEqual(out.dtype,np.uint8);self.assertEqual(out.shape,image.shape);self.assertGreaterEqual(elapsed,0)
 def test_png_upload_download_roundtrip(self):
  image=self.image();encoded=png(image);np.testing.assert_array_equal(decode(encoded),image)
 def test_jpg_and_grayscale_upload(self):
  image=self.image();ok,encoded=cv2.imencode('.jpg',image);self.assertTrue(ok);self.assertEqual(decode(encoded.tobytes()).shape,image.shape)
  ok,encoded=cv2.imencode('.png',image[:,:,0]);self.assertEqual(decode(encoded.tobytes()).shape,image.shape)
 def test_bad_uploads(self):
  for data in (b'',b'not an image'):
   with self.assertRaises(ValueError):decode(data)
  for image in (np.zeros((16,16,4),np.uint8),np.zeros((16,16,3),np.uint16),np.zeros((8,8,3),np.uint8)):
   ok,b=cv2.imencode('.png',image)
   with self.assertRaises(ValueError):decode(b.tobytes())
 def test_parameter_controls_and_supported_spaces(self):
  image=self.image()
  for space in ('rgb','lab','hsv','ycrcb'):
   for p in (.4,.5,.7):self.assertEqual(apply(image,'gamma',space,gamma=p)[0].shape,image.shape)
   for clip in (2,3,4):
    for tiles in (8,16):self.assertEqual(apply(image,'clahe',space,clip=clip,tiles=tiles)[0].shape,image.shape)
  for options in [dict(gamma=.2),dict(clip=9),dict(tiles=4),dict(bilateral=True)]:
   with self.assertRaises(ValueError):apply(image,'gamma','lab',**options)
  with self.assertRaises(ValueError):apply(image,'selected','rgb')
 def test_bilateral_and_automatic_parameter_display_values(self):
  image=self.image();out,a,_=apply(image,'selected','lab');denoised,b,_=apply(image,'selected','lab',bilateral=True)
  self.assertIsInstance(a['gamma_applied'],float);self.assertIsInstance(a['clip_applied'],float);self.assertIsInstance(a['alpha_applied'],float)
  for key in ('gamma_applied','clip_applied','alpha_applied'):self.assertEqual(a[key],b[key])
  constant=np.full_like(image,64);unchanged,info,_=apply(constant,'selected','lab');np.testing.assert_array_equal(unchanged,constant);self.assertFalse(info['stages_applied'])
 def test_histogram(self):
  values=histogram(self.image());self.assertEqual(len(values),256);self.assertEqual(sum(values),192*256)
 def test_reference_alignment_guard_and_numerical_psnr(self):
  image=np.full((192,256,3),80,np.uint8);reference=np.full_like(image,90)
  missing=evaluate(image,image);self.assertIsNone(missing['psnr_db']);self.assertIsNone(missing['ssim'])
  not_aligned=evaluate(image,image,reference,False);self.assertIsNone(not_aligned['psnr_db'])
  valid=evaluate(image,image,reference,True);self.assertAlmostEqual(valid['psnr_db'],20*math.log10(255/10),places=10)
  wrong=evaluate(image,image,reference[:100],True);self.assertIsNone(wrong['psnr_db'])
  identical=evaluate(image,image,image,True);self.assertIsNone(identical['psnr_db']);self.assertAlmostEqual(identical['ssim'],1)
 def test_missing_models_no_fake_scores(self):
  with patch('lowlight.metrics.service.backend',side_effect=ValueError('model missing')):
   result=evaluate(self.image(),self.image());self.assertIsNone(result['niqe']);self.assertIsNone(result['brisque'])
 def test_missing_dataset_and_reserved_test_guard(self):
  with tempfile.TemporaryDirectory() as directory:
   result,cases=preflight(directory);self.assertFalse(result['passed']);self.assertEqual(len(cases),3537);self.assertTrue(result['missing'])
   with self.assertRaises(ValueError):safe_path(directory,'../escape.png')
   with self.assertRaises(ValueError):safe_path(directory,'data/test/reserved.png')
 def test_exclusive_outputs_and_json(self):
  ident='unit-'+uuid.uuid4().hex;path=allocate('safeguards',ident);write_json(path/'fixture.json',dict(value=1));self.assertEqual(json.loads((path/'fixture.json').read_bytes()),dict(value=1))
  with self.assertRaises(FileExistsError):allocate('safeguards',ident)
  with self.assertRaises(FileExistsError):write_bytes(path/'fixture.json',b'changed')
  self.assertEqual(json.loads((path/'fixture.json').read_bytes()),dict(value=1))
 def test_full_declared_suite_actual_reproduction(self):
  p=ROOT/'reports/phase7a-r01/full_suite_summary.json'
  if not p.exists():self.skipTest('Full reproduction record not available; never infer success')
  summary=json.loads(p.read_bytes());self.assertTrue(summary['passed']);self.assertEqual(summary['cases'],3537);self.assertEqual(summary['failures'],0);self.assertEqual(summary['expected_pixel_hashes'],3357)
 def test_approved_results_and_legacy_sources_preserved(self):
  manifest=json.loads((ROOT/'configs/submission_original_files.json').read_bytes())
  for r in manifest:
   if r['first_party'] and (r['path'].startswith(('data/','results/')) or r['path'] in ('methods.py','evaluation.py','main.py')):
    self.assertEqual(hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest(),r['sha256'])
 def test_no_other_venv_imports_in_active_code(self):
  for p in (ROOT/'lowlight').rglob('*.py'):
   text=p.read_text(encoding='utf-8');self.assertNotIn('site-packages',text);self.assertNotIn('sys.path.append',text)

 def test_undefined_and_nonfinite_metrics_are_not_zero(self):
  from lowlight.metrics.nr import metric_result,NoReferenceMetrics
  value=metric_result(lambda:(float('nan'),{}));self.assertIsNone(value['value']);self.assertEqual(value['status'],'undefined')
  constant=np.full((192,256,3),64,np.uint8)
  for row in NoReferenceMetrics().evaluate(constant).values():self.assertIsNone(row['value']);self.assertEqual(row['status'],'undefined')
 def test_small_image_metrics_have_explicit_status(self):
  from lowlight.metrics.nr import NoReferenceMetrics
  image=self.image()[:20,:20];metrics=NoReferenceMetrics().evaluate(image)
  for row in metrics.values():self.assertIsNone(row['value']);self.assertEqual(row['status'],'undefined');self.assertTrue(row['error'])
