"""Streamlit simulated rendering complements the required actual-browser inspection."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
ROOT=Path(__file__).resolve().parents[1]
class InterfaceTests(unittest.TestCase):
 def app(self):
  at=AppTest.from_file(str(ROOT/'app.py'),default_timeout=30).run();self.assertEqual(len(at.exception),0,[e.message for e in at.exception]);return at
 def test_four_sections_render(self):
  at=self.app();self.assertEqual([t.label for t in at.tabs],['Görüntü İyileştirme','Parametre Analizi','Yöntem Karşılaştırması','Deney Sonuçları'])
 def test_enhancement_and_download(self):
  at=self.app();at.button(key='enhance_button').click().run();self.assertEqual(len(at.exception),0)
  result=at.session_state['enhancement'];self.assertTrue(result['png'].startswith(bytes.fromhex('89504e47')));self.assertIn('alpha_applied',result['params'])
 def test_manual_and_adaptive_controls(self):
  at=self.app();at.select_slider(key='manual_gamma').set_value(.7);at.button(key='manual_button').click().run();self.assertEqual(len(at.exception),0)
  at.button(key='adaptive_button').click().run();self.assertEqual(len(at.exception),0)
 def test_comparison_missing_reference(self):
  at=self.app();at.button(key='compare_button').click().run();self.assertEqual(len(at.exception),0)
  tables=[d.value for d in at.dataframe];live=next(t for t in tables if 'Referans durumu' in t.columns)
  self.assertTrue(live['PSNR (dB)'].isna().all());self.assertTrue(live['SSIM'].isna().all());self.assertEqual(len(live),4)
 def test_read_only_runtime_and_ablation_pages(self):
  at=self.app();groups=[s for s in at.selectbox(key='result_group').options]
  runtime=next(s for s in groups if s.startswith('Adil çalışma'))
  at.selectbox(key='result_group').select(runtime).run();self.assertEqual(len(at.exception),0)
  ablation=next(s for s in groups if s.startswith('Kontrollü ablasyon'))
  at.selectbox(key='result_group').select(ablation).run();self.assertEqual(len(at.exception),0)
