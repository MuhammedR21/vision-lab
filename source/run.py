"""Safe submission entry point: app, smoke, verify, reproduce."""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr,'reconfigure'):sys.stderr.reconfigure(encoding='utf-8')
def main():
 parser=argparse.ArgumentParser(description='Düşük ışık projesi: güvenli uygulama ve deney komutları')
 sub=parser.add_subparsers(dest='mode',required=True)
 app=sub.add_parser('app',help='Türkçe uygulamayı başlat');app.add_argument('--port',type=int,default=8501)
 sub.add_parser('smoke',help='İşlev ve arayüz testlerini çalıştır')
 ver=sub.add_parser('verify',help='Hash bütünlüğünü doğrula');ver.add_argument('--research-root',type=Path)
 rep=sub.add_parser('reproduce',help='Dondurulmuş bilimsel deneyleri yeni çıktıda yeniden üret');rep.add_argument('--data-root',type=Path,required=True);rep.add_argument('--suite',default='approved');rep.add_argument('--run-id')
 args=parser.parse_args()
 if args.mode=='verify':
  from lowlight.integrity import verify
  result=verify(args.research_root);print(json.dumps(result,ensure_ascii=False,indent=2));return 0 if result['passed'] else 1
 try:
  import cv2,numpy,scipy,skimage,streamlit
  if not hasattr(cv2,'quality'):raise ImportError('OpenCV quality modülü yok; opencv-contrib-python-headless gerekir.')
 except ImportError as e:
  print('Bağımlılıklar hazır değil:',e,'Kurulum için README.md dosyasını izleyin.',file=sys.stderr);return 2
 if args.mode=='app':return subprocess.call([sys.executable,'-B','-m','streamlit','run',str(ROOT/'app.py'),'--server.port',str(args.port),'--server.address','127.0.0.1','--browser.gatherUsageStats','false'],cwd=ROOT)
 if args.mode=='smoke':return subprocess.call([sys.executable,'-B','-m','unittest','discover','-s','tests','-v'],cwd=ROOT)
 from lowlight.integrity import verify
 integrity=verify()
 if not integrity["passed"]:
  print("Teslim bütünlüğü doğrulanamadı:",integrity["changed"],file=sys.stderr);return 2
 from lowlight.reproduction import reproduce
 try:return reproduce(args.data_root,args.suite,args.run_id)
 except FileExistsError:
  print('Bu çıktı kimliği zaten var; yeni --run-id seçin. Hiçbir kayıt değiştirilmedi.',file=sys.stderr);return 2
 except (ValueError,OSError) as error:
  print('İşlem başlatılamadı:',error,file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
