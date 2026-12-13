"""Exclusive local PyInstaller builder. Never replace an existing delivery."""
import argparse,subprocess,sys,os
from pathlib import Path
def main():
 parser=argparse.ArgumentParser(description='VISION LAB yerel Windows paketi');parser.add_argument('--run-id',required=True);args=parser.parse_args()
 import re
 if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,70}',args.run_id):raise ValueError('Geçersiz paket kimliği.')
 root=Path(__file__).resolve().parent;work=root/'desktop_builds'/args.run_id;dist=root/'desktop_delivery'/args.run_id
 work.mkdir(parents=True,exist_ok=False);dist.mkdir(parents=True,exist_ok=False)
 env=dict(os.environ,PYTHONIOENCODING='utf-8')
 command=[sys.executable,'-B','-m','PyInstaller',str(root/'packaging_desktop/visionlab.spec'),'--distpath',str(dist),'--workpath',str(work/'work')]
 with (work/'build.log').open('x',encoding='utf-8') as log:
  result=subprocess.run(command,cwd=root,stdout=log,stderr=subprocess.STDOUT,env=env)
 print('Paket hazır.' if result.returncode==0 else 'Paket oluşturulamadı; build.log dosyasını inceleyin.');return result.returncode
if __name__=='__main__':raise SystemExit(main())
