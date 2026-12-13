"""Existing Turkish Streamlit demonstration, extended with frozen approved methods."""
import hashlib,json
from pathlib import Path
import cv2
import numpy as np
import pandas as pd
import streamlit as st
from lowlight.algorithms import METHODS,SPACES,apply,supported_spaces
from lowlight.image_io import decode,png,histogram
from lowlight.metrics.service import evaluate
from lowlight.results import GROUPS,read_table,artifact,figures
from lowlight.style import CSS
ROOT=Path(__file__).resolve().parent
SAMPLES={'Gece sokağı':'night_street.jpg','Karanlık iç mekân':'dark_interior.jpg','Karma gün ışığı':'mixed_sunlight.jpg'}
LOCAL_CSS="""<style>
#MainMenu,footer,[data-testid='stToolbar'] {visibility:hidden;}
[data-testid='stElementToolbar'] {display:none;}
[data-testid='stFileUploaderDropzoneInstructions'] {display:none;}
[data-testid='stFileUploaderDropzone'] button [data-testid='stMarkdownContainer'] p {font-size:0;}
[data-testid='stFileUploaderDropzone'] button [data-testid='stMarkdownContainer'] p::after {content:'Dosya seç · JPG / PNG · en fazla 32 MB';font-size:13px;}
[data-testid='stFileUploaderDropzone'] button [data-testid='stIconMaterial'] {display:none;}
</style>"""
def parameters(params):
 def first(*names):
  return next((params[n] for n in names if params.get(n) is not None),None)
 values={'Etkin gamma üssü p':first('gamma_applied','gamma','p'),
         'CLAHE clipLimit':first('clip_applied','clip_limit','clip'),
         'Karışım katsayısı α':first('alpha_applied','alpha')}
 columns=st.columns(3)
 for column,(label,value) in zip(columns,values.items()):column.metric(label,'—' if value is None else f'{value:.4f}')
 if params.get('skip_reason'):
  st.caption('Sabit parlaklık veya kimlik koşulu: ilgili iyileştirme aşamaları atlandı. Gösterilen seçimler uygulanmış bir değişiklik anlamına gelmez.')
def plots(image,out=None):
 data={'Parlaklık düzeyi':list(range(256)),'Özgün':histogram(image)}
 if out is not None:data['İyileştirilmiş']=histogram(out)
 st.line_chart(data,x='Parlaklık düzeyi',y=list(data)[1:],x_label='Kodlanmış Y (0–255)',y_label='Piksel sayısı',height=220)
def metric_row(label,result,elapsed):
 return {'Yöntem':label,'PSNR (dB)':result['psnr_db'],'SSIM':result['ssim'],'NIQE':result['niqe'],'BRISQUE':result['brisque'],
         'Entropi (bit)':result['entropy_bits'],'Ortalama Y':result['mean_luma'],'Kontrast (std Y)':result['std_luma'],
         'İşlem süresi (ms)':elapsed,'Referans durumu':result['reference_status'],'NIQE durumu':result['niqe_status'],'BRISQUE durumu':result['brisque_status']}
def recorded_results():
 st.caption('Salt okunur onaylı deneyler. Bu ekran benchmark çalıştırmaz; aşağıdaki sayılar yüklediğiniz görüntüye ait değildir.')
 group=st.selectbox('Deney ve veri rolü',list(GROUPS),key='result_group')
 rows=read_table(GROUPS[group]);name=GROUPS[group]
 if name.startswith(('T21','T26')):
  dataset=st.selectbox('Ayrı gösterilecek veri grubu',list(dict.fromkeys(r['dataset'] for r in rows)),key='result_dataset')
  rows=[r for r in rows if r['dataset']==dataset]
 if name.startswith('T26'):
  metric=st.selectbox('Ablasyon ölçütü',['ssim','psnr_db','niqe','brisque'],format_func=lambda x:{'ssim':'SSIM','psnr_db':'PSNR (dB)','niqe':'NIQE','brisque':'BRISQUE'}[x],key='ablation_metric')
  rows=[r for r in rows if r['metric']==metric]
  display=[{'Karşılaştırma':r['comparison'],'Ortalama sahne farkı':r['scene_mean_delta'],'Betimleyici %95 aralık':r['ci95'],'Koşul sayısı':r['conditions'],'Sahne sayısı':r['scenes']} for r in rows]
  st.caption('Fark ilk yöntem eksi eşlenik kontrol. NIQE/BRISQUE için pozitif fark kötüleşebilir. Aralıklar anlamlılık testi değildir.')
 elif name.startswith('T21'):
  display=[{'Yöntem':r['config'].split('.')[-1],'Ortalama görüntü medyanı (ms)':float(r['mean_ms']),'Görüntü sayısı':r['n']} for r in rows]
  st.caption('Yalnız ek, iyileştirme işlemi süreleri; 1 ısınma + 3 tekrar medyanı, tek CPU thread. 1.274 çıktının pikselleri eşdeğer. Özgün çözünürlükteki ve tanılama kapsayıcısı süreleriyle karşılaştırmayın.')
 else:
  def val(r,*keys):
   raw=next((r[k] for k in keys if r.get(k) not in ('',None)),None)
   return float(raw) if raw is not None else None
  display=[{'Yöntem':r.get('config',r.get('method','')),'Başarılı / beklenen':str(r.get('n_complete',r.get('n_success','')))+' / '+str(r.get('n_expected','15')),
            'PSNR (dB)':val(r,'psnr_db_mean','mean_psnr_db'),'SSIM':val(r,'ssim_mean','mean_ssim'),'NIQE':val(r,'niqe_mean'),'BRISQUE':val(r,'brisque_mean')} for r in rows]
 st.dataframe(pd.DataFrame(display),hide_index=True,width='stretch')
 if 'sentetik' in group.lower() or 'doğrulama' in group.lower():st.info('Sentetik görüntüler gerçek düşük ışık çekimini tam modellemez. Doğrulama kümesi daha önce incelenmiştir; el değmemiş test değildir.')
 if 'SMALL' in group:st.info('Bu beş gerçek SMALL girdisi yalnız referanssız değerlendirilmiştir. Native low/reference geometrisi sertifikalı değildir; PSNR/SSIM üretilmez.')
 if 'LOL' in group:st.caption('LOL eval15 önceden incelenmiş betimleyici benchmarktır; parametre seçimi için kullanılmadı.')
 st.download_button('Gösterilen onaylı tablonun CSV dosyasını indir',artifact(name).read_bytes(),file_name=name,mime='text/csv',key='table_download')
 allfigs=figures();chosen=st.selectbox('Onaylı grafik veya görsel panel',range(len(allfigs)),format_func=lambda i:allfigs[i]['caption'],index=9,key='result_figure')
 fig=allfigs[chosen];st.image(str(artifact(fig['png'])),caption=fig['caption'],width='stretch')
 st.caption('Şekil bağlamı: '+'; '.join(fig['contexts']))
 st.warning('Hibrit evrensel olarak üstün değildir. MEF/SMALL NIQE ve BRISQUE sonuçları uyuşmayabilir; bilateral ayrıntıyı da azaltabilir. Tam LIME/MSRCR uygulanmış sayılmaz.')
 with st.expander('Kapsam, kaynak ve tüm tablo dosyaları'):
  st.write('Geliştirme: 5 sahne / 30 sentetik koşul. İncelenmiş doğrulama: 4 sahne / 24 koşul. Aynı sahnenin koşulları bağımsız görüntüler değildir. Ayrılmış test görüntüleri açılmadı.')
  catalog=json.loads(artifact('table_catalog.json').read_bytes())
  filename=st.selectbox('Onaylı arşiv tablosu',[r['table'] for r in catalog],key='archive_table')
  st.download_button('Arşiv tablosunu indir',artifact(filename).read_bytes(),file_name=filename,key='archive_download')
  st.write('Fotoğraf kaynakları: SMALL CC BY 4.0 ve Waterloo MEF kullanım bildirimi. Bilimsel panellerde seçme kuralları kaydedilmiştir; başarı/başarısızlık uç örnekleri genel üstünlük kanıtı değildir.')
def main():
 cv2.setNumThreads(1);cv2.ocl.setUseOpenCL(False)
 st.set_page_config(page_title='Düşük Işıklı Görüntü İyileştirme',layout='wide')
 st.html(CSS+LOCAL_CSS)
 st.title('Düşük Işıklı Görüntü İyileştirme')
 st.caption('Sayısal Görüntü İşleme — Dönem Projesi · Muhammed Muhammed — 230205922')
 left,right=st.columns([1,1.25])
 with left:uploaded=st.file_uploader('JPG veya PNG yükleyin',type=['jpg','jpeg','png'],key='input_upload')
 with right:sample=st.selectbox('Veya onaylı örnek görüntü seçin',list(SAMPLES),disabled=uploaded is not None,key='sample')
 try:
  data=uploaded.getvalue() if uploaded is not None else (ROOT/'data'/SAMPLES[sample]).read_bytes();image=decode(data);identity=hashlib.sha256(data).hexdigest()
 except (OSError,ValueError,cv2.error) as error:st.error(f'Görüntü açılamadı: {error}');return
 st.caption(f'{image.shape[1]} × {image.shape[0]} piksel · Aynı özgün pikseller tüm canlı karşılaştırmalarda kullanılır. Yükleme örnek seçiminin yerini alır.')
 demo,analysis,comparison,results=st.tabs(['Görüntü İyileştirme','Parametre Analizi','Yöntem Karşılaştırması','Deney Sonuçları'])
 with demo:
  method=st.selectbox('İyileştirme yöntemi',list(METHODS),format_func=METHODS.get,index=10,key='demo_method')
  spaces=supported_spaces(method)
  space=st.selectbox('Desteklenen renk uzayı',spaces,format_func=SPACES.get,disabled=len(spaces)==1,key='demo_space')
  bf=st.checkbox('Doğrulanmış bilateral varyantını kullan',disabled=method not in ('selected','legacy'),key='demo_bf')
  use_bf=bf and method in ('selected','legacy');key=(identity,method,space,use_bf)
  st.caption('Sabit klasik ayarlar: p=0.5, CLAHE clipLimit=2, tileGridSize=8×8. Seçilmiş hibritin otomatik politikası ve sınırları değiştirilemez. Elle denemeler ayrı sekmededir.')
  saved=st.session_state.get('enhancement')
  if saved is not None and saved['key']!=key:saved=None
  if st.button('İyileştir',type='primary',key='enhance_button'):
   try:
    with st.spinner('Görüntü işleniyor…'):out,params,elapsed=apply(image,method,space,bilateral=use_bf)
    saved=dict(key=key,output=out,params=params,elapsed=elapsed,png=png(out));st.session_state['enhancement']=saved
   except (ValueError,cv2.error,MemoryError) as e:st.error('İşlem tamamlanamadı: '+str(e));saved=None
  a,b=st.columns(2)
  with a:st.markdown('**Orijinal**');st.image(image,channels='BGR',width='stretch')
  with b:
   st.markdown('**İyileştirilmiş**')
   if saved is None:st.info('Sonuç için İyileştir düğmesine basın.')
   else:st.image(saved['output'],channels='BGR',width='stretch')
  if saved is not None:
   st.caption(f"İşlem süresi: {saved['elapsed']:.2f} ms · Tek çağrı; dosya okuma ve metrik hesabı hariç. Kayıtlı hız benchmarkı değildir.")
   parameters(saved['params']);st.download_button('İyileştirilmiş görüntüyü indir (PNG)',saved['png'],file_name='iyilestirilmis.png',mime='image/png',key='enhanced_download')
  if st.checkbox('Önce / sonra histogramlarını göster',value=True,key='demo_hist'):plots(image,saved['output'] if saved else None)
 with analysis:
  st.subheader('Elle parametre denemesi')
  st.info('Bu denemeler yüklenen görüntü içindir; bilimsel ayar seçimi değildir ve onaylı deney sonuçlarına yazılmaz.')
  manual=st.selectbox('Denenecek klasik yöntem',['gamma','clahe'],format_func=lambda x:METHODS[x],key='manual_method')
  mspace=st.selectbox('Deneme renk uzayı',list(SPACES),format_func=SPACES.get,index=1,key='manual_space')
  exponent=st.select_slider('Etkin doğrudan gamma üssü p',options=[.4,.5,.7],value=.5,key='manual_gamma')
  clip=st.select_slider('CLAHE clipLimit',options=[2,3,4],value=2,key='manual_clip')
  tiles=st.select_slider('CLAHE tileGridSize',options=[8,16],value=8,key='manual_tiles')
  st.caption('Gamma: çıktı = round(255 × (girdi/255)^p). p<1 aydınlatır. Eski reciprocal gamma argümanı γ=1/p; örneğin γ=2.2 için p≈0.4545. Izgara değeri piksel boyutu değil, her yöndeki bölge sayısıdır.')
  if st.button('Elle denemeyi göster',key='manual_button'):
   out,params,elapsed=apply(image,manual,mspace,gamma=exponent,clip=clip,tiles=tiles)
   st.image(out,channels='BGR',caption=f'Elle deneme · {elapsed:.2f} ms · kayıtlı bilimsel sonuç değildir',width='stretch');plots(image,out)
  st.subheader('Sabit ve otomatik seçimin aynı girdide karşılaştırılması')
  analysis_bf=st.checkbox('Hibrit karşılaştırmasında doğrulanmış bilateral varyantını kullan',key='analysis_bf')
  if st.button('Sabit / uyarlanabilir karşılaştırmasını göster',key='adaptive_button'):
   columns=st.columns(3)
   for column,m in zip(columns,['gamma','legacy','selected']):
    out,params,elapsed=apply(image,m,'lab',bilateral=analysis_bf and m in ('legacy','selected'))
    with column:st.image(out,channels='BGR',caption=METHODS[m],width='stretch');parameters(params)
  st.caption('Seçilmiş politika: hedef b=0.5, gamma sınırı [0.25,1]; CLAHE kuvveti ve α özgün parlaklık/kontrasttan hesaplanır. Legacy sınırı [0.4,1]. Sabit parlaklıkta aşamalar atlanır. Bilateral d=5, σcolor=15, σspace=3 yalnız doğrulanmış hibrit varyantıdır.')
 with comparison:
  selected=st.multiselect('Karşılaştırılacak yöntemler',list(METHODS),default=['original','gamma','legacy','selected'],format_func=METHODS.get,placeholder='Yöntemleri seçin',key='comparison_methods')
  ref_file=st.file_uploader('İsteğe bağlı hizalı referans (JPG/PNG)',type=['jpg','jpeg','png'],key='reference_upload')
  aligned=st.checkbox('Referansın aynı sahneye ait ve piksel düzeyinde hizalı olduğunu doğruladım',key='reference_confirm')
  st.warning('Eşit boyut hizalama kanıtı değildir. Referans verilmezse veya hizalama doğrulanmazsa PSNR/SSIM hesaplanmaz. Kullanıcı beyanı otomatik geometrik sertifika değildir; native SMALL çiftleri bu amaçla kullanılmamalıdır.')
  if st.button('Yöntemleri aynı girdide karşılaştır',key='compare_button'):
   try:
    reference=decode(ref_file.getvalue()) if ref_file is not None else None
    if not selected:st.info('En az bir yöntem seçin.')
    else:
     values=[];columns=st.columns(2)
     for i,m in enumerate(selected):
      space='lab' if 'lab' in supported_spaces(m) else 'rgb';out,params,elapsed=apply(image,m,space)
      result=evaluate(out,image,reference,aligned);values.append(metric_row(METHODS[m],result,elapsed))
      with columns[i%2]:st.image(out,channels='BGR',caption=METHODS[m],width='stretch')
     st.dataframe(pd.DataFrame(values),hide_index=True,width='stretch')
     st.caption('Canlı demo ölçümleri; tek görüntü ve aynı ön işlem. NIQE için iki boyut da en az192, BRISQUE için32 piksel gerekir. Tanımsız skorlar boş ve açıklamalı kalır; sıfır doldurulmaz. Metrikler insan tercihi veya evrensel sıralama değildir.')
   except (OSError,ValueError,cv2.error,MemoryError) as e:st.error('Karşılaştırma tamamlanamadı: '+str(e))
 with results:
  try:recorded_results()
  except (OSError,ValueError,KeyError) as e:st.error('Onaylı sonuçlar açılamadı: '+str(e))
if __name__=='__main__':main()
