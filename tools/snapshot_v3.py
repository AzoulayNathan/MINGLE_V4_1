"""Build independent visual snapshot with isolated seed. No API in resulting HTML."""
import os,sys,json,subprocess,tempfile,time,urllib.request,http.cookiejar,base64,mimetypes,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as td:
 port=8127;url=f'http://127.0.0.1:{port}';p=subprocess.Popen([sys.executable,str(ROOT/'server.py')],env={**os.environ,'MINGLE_DB':td+'/sample.sqlite','MINGLE_SEED_DEMO':'1','MINGLE_PORT':str(port)},stdout=subprocess.DEVNULL)
 try:
  for i in range(80):
   try:urllib.request.urlopen(url+'/api/health',timeout=.5);break
   except OSError:time.sleep(.1)
  def session(email):
   o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
   def call(path,d=None):
    req=urllib.request.Request(url+'/api/'+path,data=json.dumps(d).encode() if d is not None else None,headers={'Content-Type':'application/json'});return json.load(o.open(req,timeout=8))
   u=call('login',{'email':email,'password':'MingleDemo2027!'});return u,call
  member,m=session('demo@mingle.local');admin,a=session('studio@mingle.local');data={'events':m('events'),'me':member,'member':m('member'),'admin':admin,'studio':a('studio')};t=next(t for t in data['member']['tickets'] if t['status']=='valid');data['qr']=m('qr/'+t['token']);data['qr_ticket']=t
  f=Path(td)/'data.json';f.write_text(json.dumps(data));result=subprocess.check_output(['node',str(ROOT/'tools/snapshot_v3.cjs'),str(f)],cwd=ROOT,text=True);screens=json.loads(result)
 finally:p.terminate();p.wait()
css='\n'.join((ROOT/'public'/x).read_text() for x in ('style.css','v2.css','v3.css'));assets={}
for f in (ROOT/'public/assets').iterdir():
 if f.suffix in ('.png','.webp'):
  assets['/assets/'+f.name]='data:'+mimetypes.guess_type(f.name)[0]+';base64,'+base64.b64encode(f.read_bytes()).decode()
# Single resource dictionary; substitute via JS before insertion, not duplicating huge images per screen.
safe=lambda x:json.dumps(x,ensure_ascii=False).replace('</','<\\/')
html='''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>MINGLE V3 | Aperçu des interfaces</title><style>'''+css+'''\n.preview-toolbar{position:sticky;top:0;z-index:90;background:#fff;color:#41051a;padding:10px 18px;border-bottom:1px solid #e9dfd6;font:13px system-ui;display:flex;gap:8px;align-items:center;flex-wrap:wrap}.preview-toolbar select,.preview-toolbar button{padding:7px 10px;border:1px solid #e9dfd6;border-radius:8px;background:#fff;color:#41051a}.preview-toolbar b{margin-right:auto}.preview-note{font-size:11px;color:#6e0d2e}.preview-app .topbar{position:relative}.preview-app .studio-top{position:relative}.preview-app .mobile-dock{position:sticky}.preview-app .btn,.preview-app a{cursor:default}.preview-app #toast{display:none!important}.preview-phone{max-width:430px;margin:12px auto;border:1px solid #ddd;border-radius:20px;overflow:hidden}.preview-phone .topbar{position:relative}.preview-app .hero-art img{animation:none}.preview-app .hero-copy>*{animation:none}</style></head><body><div class="preview-toolbar"><b>MINGLE V3 · Aperçu visuel</b><label>Écran <select id="screens"></select></label><button id="intro">Rejouer l’ouverture</button><span class="preview-note">Données fictives · navigation de prévisualisation uniquement · utiliser le ZIP pour les vrais parcours locaux.</span></div><div id="preview" class="preview-app"></div><script>const screens='''+safe(screens)+''',assets='''+safe(assets)+''';const sel=document.getElementById('screens'),root=document.getElementById('preview');Object.keys(screens).forEach(k=>{const o=document.createElement('option');o.value=k;o.textContent=k;sel.append(o)});function render(){let html=screens[sel.value];html=html.replace(/\\/assets\\/[a-zA-Z0-9._-]+/g,p=>assets[p]||p);root.innerHTML=html;root.classList.toggle('studio-mode',sel.value.startsWith('Studio'));root.classList.toggle('member-mode',sel.value.startsWith('Membre'));root.classList.toggle('app-mode',sel.value.startsWith('Membre')||sel.value==='Application mobile');root.querySelectorAll('img').forEach(i=>i.loading='eager');window.scrollTo(0,0)}sel.onchange=render;render();root.addEventListener('click',e=>{if(e.target.closest('a,button')&&!e.target.closest('summary'))e.preventDefault()});root.addEventListener('submit',e=>e.preventDefault());document.getElementById('intro').onclick=()=>{const el=document.createElement('div');el.className='splash';el.innerHTML='<div class="splash-shape"></div><div class="splash-shape two"></div><div class="splash-inner"><img class="splash-logo" src="'+assets['/assets/logo-inverse.png']+'" alt="mingle"><div class="splash-line">Less scrolling. More mingling.</div><div class="splash-progress"></div></div><button class="splash-skip">Passer</button>';document.body.append(el);const close=()=>{el.classList.add('closing');setTimeout(()=>el.remove(),450)};el.querySelector('button').onclick=close;setTimeout(close,1250)};</script></body></html>'''
# also substitute CSS url references
for p,datauri in assets.items(): html=html.replace("url('"+p+"')","url('"+datauri+"')")
out=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'docs/APERCU_V3.html';out.write_text(html);print('Snapshot',out,len(screens),'écrans',out.stat().st_size,'octets')
