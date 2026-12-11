"""MINGLE local demo API. No real payment, email or production identity provider."""
import os, json, sqlite3, secrets, hashlib, hmac, re, csv, io, base64, mimetypes, time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, unquote
from http.cookies import SimpleCookie
ROOT=Path(__file__).parent; PUBLIC=ROOT/'public'; DB=Path(os.environ.get('MINGLE_DB',str(ROOT/'data/mingle.sqlite'))); DB.parent.mkdir(exist_ok=True,parents=True)
if os.environ.get('MINGLE_MODE','demo')!='demo': raise SystemExit('Production disabled: implement real adapters and security review first.')
def now(): return datetime.now(timezone.utc).isoformat()
def uid(): return secrets.token_urlsafe(18)
def digest(p,s): return hashlib.scrypt(p.encode(),salt=bytes.fromhex(s),n=16384,r=8,p=1).hex()
def conn():
 c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
def rows(c,q,p=()): return [dict(r) for r in c.execute(q,p)]
def row(c,q,p=()):
 r=c.execute(q,p).fetchone(); return dict(r) if r else None
def init():
 with conn() as c:
  c.executescript('''
  CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT UNIQUE NOT NULL,hash TEXT NOT NULL,salt TEXT NOT NULL,role TEXT DEFAULT 'member',profile TEXT NOT NULL,created TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id TEXT REFERENCES users(id),expires INTEGER);
  CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,title TEXT,category TEXT,pillar TEXT,city TEXT,location TEXT,date TEXT,price INTEGER CHECK(price>=0),capacity INTEGER CHECK(capacity>0),image TEXT,kind TEXT,description TEXT,status TEXT DEFAULT 'published',age TEXT DEFAULT '18+',questions TEXT DEFAULT '[]');
  CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY,user_id TEXT REFERENCES users(id),event_id TEXT REFERENCES events(id),quantity INTEGER,total INTEGER,status TEXT,created TEXT,answers TEXT,promo TEXT);
  CREATE TABLE IF NOT EXISTS tickets(id TEXT PRIMARY KEY,order_id TEXT REFERENCES orders(id),event_id TEXT REFERENCES events(id),token TEXT UNIQUE,status TEXT,checked_at TEXT,participant TEXT);
  CREATE TABLE IF NOT EXISTS favorites(user_id TEXT REFERENCES users(id),event_id TEXT REFERENCES events(id),PRIMARY KEY(user_id,event_id));
  CREATE TABLE IF NOT EXISTS promos(code TEXT PRIMARY KEY,percent INTEGER CHECK(percent BETWEEN 1 AND 100),quota INTEGER,used INTEGER DEFAULT 0,active INTEGER DEFAULT 1);
  CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,actor TEXT,action TEXT,object_id TEXT,created TEXT);
  CREATE TABLE IF NOT EXISTS expenses(id TEXT PRIMARY KEY,event_id TEXT REFERENCES events(id),label TEXT,amount INTEGER,created TEXT);
  CREATE TABLE IF NOT EXISTS outbox(id TEXT PRIMARY KEY,user_id TEXT,subject TEXT,created TEXT);
  CREATE TABLE IF NOT EXISTS waitlist(user_id TEXT REFERENCES users(id),event_id TEXT REFERENCES events(id),created TEXT,PRIMARY KEY(user_id,event_id));
  CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY,kind TEXT,title TEXT,details TEXT,created TEXT);
  CREATE TABLE IF NOT EXISTS order_keys(user_id TEXT NOT NULL,request_key TEXT NOT NULL,request_hash TEXT NOT NULL,order_id TEXT NOT NULL REFERENCES orders(id),PRIMARY KEY(user_id,request_key));
  CREATE TABLE IF NOT EXISTS reviews(user_id TEXT,event_id TEXT,rating INTEGER,comment TEXT,PRIMARY KEY(user_id,event_id));
  CREATE TABLE IF NOT EXISTS newsletter(email TEXT PRIMARY KEY,consented TEXT);
  CREATE TABLE IF NOT EXISTS contacts(id TEXT PRIMARY KEY,email TEXT,subject TEXT,message TEXT,created TEXT);
  ''')
  if not c.execute('SELECT 1 FROM events').fetchone():
   for e in json.loads((PUBLIC/'assets/catalogue.json').read_text()):
    c.execute('INSERT INTO events(id,title,category,pillar,city,location,date,price,capacity,image,kind,description) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',e)
   c.execute('UPDATE events SET questions=? WHERE id=?',(json.dumps(['Préférence alimentaire (facultatif, sans données de santé)']), 'atelier-cuisine'))
  for email,role,name in [('demo@mingle.local','member','Camille'),('studio@mingle.local','admin','Équipe MINGLE')]:
   if not c.execute('SELECT 1 FROM users WHERE email=?',(email,)).fetchone():
    s=secrets.token_hex(16); c.execute('INSERT INTO users VALUES(?,?,?,?,?,?,?)',(uid(),email,digest('MingleDemo2027!',s),s,role,json.dumps({'first':name,'city':'Paris','interests':['Apéros & Afterworks','Sport & Bien-être'],'visible':False,'marketing':False}),now()))
  c.execute("INSERT OR IGNORE INTO promos(code,percent,quota) VALUES('BIENVENUE10',10,100)")
  if os.environ.get('MINGLE_SEED_DEMO')=='1':
   from demo_seed import seed
   seed(c,uid,digest,now)
def event_list(c,all=False):
 return rows(c,"SELECT e.*, e.capacity-COALESCE((SELECT SUM(o.quantity) FROM orders o WHERE o.event_id=e.id AND o.status='paid'),0) AS remaining FROM events e "+('' if all else "WHERE e.status='published' AND julianday(e.date)>julianday('now') ")+ 'ORDER BY date')
def audit(c,u,action,obj): c.execute('INSERT INTO audit(actor,action,object_id,created) VALUES(?,?,?,?)',(u['id'],action,obj,now()))
def notify(c,u,subject): c.execute('INSERT INTO outbox VALUES(?,?,?,?)',(uid(),u,subject,now()))
def validate_profile(p):
 if not isinstance(p,dict): raise ApiError('Profil invalide.')
 if p.get('age') not in (None,'') and not 18<=int(p['age'])<=120: raise ApiError('Cette démo est réservée aux adultes de 18 ans et plus.')
 for k in ('interests','goals'):
  if k in p and (not isinstance(p[k],list) or len(p[k])>30 or any(not isinstance(x,str) or len(x)>100 for x in p[k])): raise ApiError('Préférences invalides.')
 for k in ('first','last','city','bio','style','budget','group','days'):
  if k in p and (not isinstance(p[k],str) or len(p[k])>1000): raise ApiError('Champ de profil invalide.')
 return p
def safe_user(u): return {'id':u['id'],'email':u['email'],'role':u['role'],'profile':json.loads(u['profile'])} if u else None
class ApiError(Exception):
 def __init__(self,msg,status=400): self.msg=msg; self.status=status
class Handler(BaseHTTPRequestHandler):
 def log_message(self,fmt,*args): pass
 def reply(self,data,status=200,cookie=None):
  b=json.dumps(data,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(b))); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','same-origin');
  if cookie: self.send_header('Set-Cookie',cookie)
  self.end_headers(); self.wfile.write(b)
 def getuser(self,c):
  s=SimpleCookie(self.headers.get('Cookie','')); token=s.get('mingle_session'); return row(c,'SELECT u.* FROM users u JOIN sessions s ON u.id=s.user_id WHERE s.token=? AND s.expires>?',(token.value if token else '',int(time.time())))
 def require(self,u,admin=False):
  if not u: raise ApiError('Connecte-toi pour continuer.',401)
  if admin and u['role']!='admin': raise ApiError('Accès réservé à Studio.',403)
 def body(self):
  n=int(self.headers.get('Content-Length','0')); 
  if n>100000: raise ApiError('Requête trop grande.',413)
  try: d=json.loads(self.rfile.read(n) or b'{}'); assert isinstance(d,dict); return d
  except Exception: raise ApiError('JSON invalide.')
 def do_GET(self): self.handle_request(False)
 def do_POST(self): self.handle_request(True)
 def handle_request(self,post):
  path=unquote(urlparse(self.path).path)
  if not path.startswith('/api/'):
   if post: return self.reply({'error':'Méthode interdite'},405)
   file=(PUBLIC/path.lstrip('/')).resolve()
   if not file.is_relative_to(PUBLIC.resolve()): return self.reply({'error':'Introuvable'},404)
   if not file.is_file():
    if '.' in Path(path).name: return self.reply({'error':'Introuvable'},404)
    file=PUBLIC/'index.html'
   b=file.read_bytes(); self.send_response(200); self.send_header('Content-Type',('application/manifest+json' if file.suffix=='.webmanifest' else mimetypes.guess_type(file)[0] or 'application/octet-stream')); self.send_header('Content-Length',str(len(b))); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','same-origin'); self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'"); self.end_headers(); self.wfile.write(b); return
  try:
   if post:
    origin=self.headers.get('Origin'); host=self.headers.get('Host');
    if origin and urlparse(origin).netloc!=host: raise ApiError('Origine non autorisée.',403)
   d=self.body() if post else {}; 
   with conn() as c:
    u=self.getuser(c); result,cookie=self.api(c,u,path,post,d)
   self.reply(result,cookie=cookie)
  except ApiError as e: self.reply({'error':e.msg},e.status)
  except (ValueError,TypeError,KeyError,sqlite3.IntegrityError): self.reply({'error':'Données invalides ou opération impossible.'},400)
  except Exception as e: print(type(e).__name__,str(e)); self.reply({'error':'Erreur interne.'},500)
 def api(self,c,u,p,post,d):
  cookie=None
  if not post:
   if p=='/api/events': return event_list(c),None
   if p=='/api/me': return safe_user(u),None
   if p=='/api/health': return {'mode':'demo','version':'3.0','ok':True},None
   if p=='/api/member':
    self.require(u); orders=rows(c,'SELECT o.*,e.title,e.date,e.location,e.image FROM orders o JOIN events e ON o.event_id=e.id WHERE user_id=? ORDER BY created DESC',(u['id'],)); tickets=rows(c,'SELECT t.*,e.title,e.date,e.location,e.image,o.status AS order_status FROM tickets t JOIN orders o ON t.order_id=o.id JOIN events e ON t.event_id=e.id WHERE o.user_id=?',(u['id'],));
    return {'orders':orders,'tickets':tickets,'favorites':[r['event_id'] for r in rows(c,'SELECT event_id FROM favorites WHERE user_id=?',(u['id'],))],'notifications':rows(c,'SELECT subject,created FROM outbox WHERE user_id=? ORDER BY created DESC',(u['id'],))},None
   if p.startswith('/api/qr/'):
    self.require(u); t=row(c,'SELECT t.*,o.user_id FROM tickets t JOIN orders o ON o.id=t.order_id WHERE t.token=?',(p.split('/')[-1],));
    if not t or (t['user_id']!=u['id'] and u['role']!='admin'): raise ApiError('Billet introuvable.',404)
    try:
     import qrcode
     f=io.BytesIO(); qrcode.make(t['token']).save(f,format='PNG'); return {'image':'data:image/png;base64,'+base64.b64encode(f.getvalue()).decode()},None
    except ImportError: return {'image':None},None
   if p=='/api/studio/demo-scan':
    self.require(u,True)
    # Test ticket limited to explicitly seeded local event. Never alter other events.
    t=row(c,"SELECT t.token,t.event_id FROM tickets t JOIN events e ON e.id=t.event_id WHERE t.event_id='demo-live' AND t.status='valid' AND julianday(e.date) BETWEEN julianday('now','-12 hours') AND julianday('now','+2 hours') LIMIT 1")
    if not t: raise ApiError('Aucun billet démo valide : relance avec une base de démonstration neuve.',404)
    return {'event':t['event_id'],'token':t['token']},None
   if p=='/api/studio':
    self.require(u,True); return {'events':event_list(c,True),'orders':rows(c,'SELECT o.*,e.title,u.email FROM orders o JOIN events e ON e.id=o.event_id JOIN users u ON u.id=o.user_id ORDER BY created DESC'),'tickets':rows(c,'SELECT t.*,e.title FROM tickets t JOIN events e ON t.event_id=e.id'),'members': [safe_user(x) for x in rows(c,'SELECT * FROM users')],'promos':rows(c,'SELECT * FROM promos'),'expenses':rows(c,'SELECT x.*,e.title FROM expenses x JOIN events e ON e.id=x.event_id'),'audit':rows(c,'SELECT * FROM audit ORDER BY id DESC LIMIT 100'),'records':rows(c,'SELECT * FROM records ORDER BY created DESC'),'waitlist':rows(c,'SELECT * FROM waitlist'),'outbox':rows(c,'SELECT subject,created FROM outbox ORDER BY created DESC'),'newsletter':rows(c,'SELECT * FROM newsletter ORDER BY consented DESC'),'contacts':rows(c,'SELECT * FROM contacts ORDER BY created DESC')},None
   raise ApiError('Route inconnue.',404)
  if p in ['/api/newsletter','/api/contact']:
   email=str(d.get('email','')).strip().lower()
   if len(email)>254 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email): raise ApiError('Adresse e-mail invalide.')
   if p=='/api/newsletter':
    if not d.get('consent'): raise ApiError('Le consentement est nécessaire.')
    c.execute('INSERT OR IGNORE INTO newsletter VALUES(?,?)',(email,now()))
   else:
    subject=str(d.get('subject','')).strip()[:150]; message=str(d.get('message','')).strip()[:3000]
    if not subject or not message: raise ApiError('Sujet et message requis.')
    c.execute('INSERT INTO contacts VALUES(?,?,?,?,?)',(uid(),email,subject,message,now()))
   return {'ok':True},None
  if p in ['/api/login','/api/signup']:
   email=str(d.get('email','')).strip().lower(); pw=str(d.get('password',''))
   if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or not 10<=len(pw)<=128: raise ApiError('E-mail valide et mot de passe de 10 caractères minimum requis.')
   if p=='/api/signup':
    profile=validate_profile(d.get('profile',{})); first=str(profile.get('first','')).strip()[:80]
    if not first or not d.get('terms'): raise ApiError('Prénom et acceptation des conditions requis.')
    s=secrets.token_hex(16); i=uid(); profile={k:v for k,v in profile.items() if k in ['first','last','city','age','interests','goals','style','budget','group','days','bio','visible','marketing']}; profile['visible']=False; c.execute('INSERT INTO users VALUES(?,?,?,?,?,?,?)',(i,email,digest(pw,s),s,'member',json.dumps(profile),now())); notify(c,i,'Bienvenue chez MINGLE (simulation, aucun e-mail envoyé)'); u=row(c,'SELECT * FROM users WHERE id=?',(i,))
   else:
    u=row(c,'SELECT * FROM users WHERE email=?',(email,));
    if not u or not hmac.compare_digest(digest(pw,u['salt']),u['hash']): raise ApiError('Identifiants incorrects.',401)
   token=uid(); c.execute('INSERT INTO sessions VALUES(?,?,?)',(token,u['id'],int(time.time())+86400)); return safe_user(u),f'mingle_session={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age=86400'
  if p=='/api/logout':
   s=SimpleCookie(self.headers.get('Cookie','')); t=s.get('mingle_session');
   if t: c.execute('DELETE FROM sessions WHERE token=?',(t.value,))
   return {'ok':True},'mingle_session=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax'
  self.require(u)
  if p=='/api/profile':
   profile=json.loads(u['profile']); validate_profile(d); profile.update({k:v for k,v in d.items() if k in ['first','last','city','age','interests','goals','style','budget','group','days','bio','visible','marketing']}); c.execute('UPDATE users SET profile=? WHERE id=?',(json.dumps(profile),u['id'])); return {'ok':True},None
  if p=='/api/favorite':
   e=d['event']; exists=c.execute('SELECT 1 FROM favorites WHERE user_id=? AND event_id=?',(u['id'],e)).fetchone(); c.execute('DELETE FROM favorites WHERE user_id=? AND event_id=?' if exists else 'INSERT INTO favorites VALUES(?,?)',(u['id'],e)); return {'active':not bool(exists)},None
  if p=='/api/waitlist':
   ev=next((x for x in event_list(c) if x['id']==d['event']),None)
   if not ev or ev['remaining']>0: raise ApiError('Liste d’attente indisponible.')
   c.execute('INSERT OR IGNORE INTO waitlist VALUES(?,?,?)',(u['id'],d['event'],now())); return {'ok':True},None
  if p=='/api/order':
   c.execute('BEGIN IMMEDIATE'); key=str(d.get('request_key','')); fingerprint=hashlib.sha256(json.dumps({k:v for k,v in d.items() if k!='request_key'},sort_keys=True).encode()).hexdigest()
   if not key: raise ApiError('Clé de réservation obligatoire.')
   if key:
    if len(key)>100: raise ApiError('Clé de réservation invalide.')
    previous=row(c,'SELECT * FROM order_keys WHERE user_id=? AND request_key=?',(u['id'],key))
    if previous:
     if previous['request_hash']!=fingerprint: raise ApiError('Clé de réservation déjà utilisée.',409)
     old=row(c,'SELECT id,total FROM orders WHERE id=?',(previous['order_id'],)); return old,None
   e=next((x for x in event_list(c) if x['id']==d['event']),None); n=int(d.get('quantity',1));
   if not e or not 1<=n<=6 or n>e['remaining'] or datetime.fromisoformat(e['date'])<=datetime.now(timezone.utc): raise ApiError('Disponibilité insuffisante ou événement fermé.')
   if not d.get('terms'): raise ApiError('Accepte les conditions de démonstration.')
   if d.get('simulate_failure'): raise ApiError('Paiement simulé refusé ; aucune place débitée.')
   promo=str(d.get('promo','')).strip().upper(); total=e['price']*n
   if promo:
    pr=row(c,'SELECT * FROM promos WHERE code=? AND active=1 AND used<quota',(promo,));
    if not pr: raise ApiError('Code promotionnel indisponible.')
    total=total*(100-pr['percent'])//100; c.execute('UPDATE promos SET used=used+1 WHERE code=?',(promo,))
   o=uid(); c.execute('INSERT INTO orders VALUES(?,?,?,?,?,?,?,?,?)',(o,u['id'],e['id'],n,total,'paid',now(),json.dumps(d.get('answers',{})),promo)); names=d.get('participants',[])
   for j in range(n): c.execute('INSERT INTO tickets VALUES(?,?,?,?,?,?,?)',(uid(),o,e['id'],uid(),'valid',None,str(names[j] if j<len(names) else json.loads(u['profile']).get('first','Participant'))[:100]))
   if key: c.execute('INSERT INTO order_keys VALUES(?,?,?,?)',(u['id'],key,fingerprint,o))
   notify(c,u['id'],'Réservation simulée confirmée — '+e['title']); audit(c,u,'demo_order',o); return {'id':o,'total':total},None
  if p=='/api/review':
   if not row(c,"SELECT t.id FROM tickets t JOIN orders o ON o.id=t.order_id WHERE o.user_id=? AND t.event_id=? AND t.status='checked'",(u['id'],d['event'])): raise ApiError('Avis réservé aux participants présents.',403)
   rating=int(d['rating']);
   if not 1<=rating<=5: raise ApiError('Note invalide.')
   c.execute('INSERT OR REPLACE INTO reviews VALUES(?,?,?,?)',(u['id'],d['event'],rating,str(d.get('comment',''))[:1000])); return {'ok':True},None
  self.require(u,True)
  if p=='/api/studio/event':
   eid=d.get('id') or uid(); fields=['title','category','pillar','city','location','date','price','capacity','image','kind','description','status','age','questions']; vals=[d[k] for k in fields];
   if not str(d['title']).strip() or not re.fullmatch(r'[a-z0-9-]+',d['image']) or d['status'] not in ['draft','published','closed','cancelled','archived'] or not 0<=int(d['price'])<=1000000 or not 1<=int(d['capacity'])<=100000 or datetime.fromisoformat(d['date']).tzinfo is None: raise ApiError('Champs événement invalides.')
   c.execute('BEGIN IMMEDIATE'); sold=c.execute("SELECT COALESCE(SUM(quantity),0) FROM orders WHERE event_id=? AND status='paid'",(eid,)).fetchone()[0];
   if sold>int(d['capacity']): raise ApiError('Jauge inférieure aux billets vendus.')
   if d['status']=='cancelled' and sold: raise ApiError('Rembourse les commandes avant annulation.')
   c.execute('INSERT INTO events(id,'+','.join(fields)+') VALUES('+','.join('?' for _ in range(15))+') ON CONFLICT(id) DO UPDATE SET '+','.join(f+'=excluded.'+f for f in fields),[eid]+vals); audit(c,u,'event_save',eid); return {'id':eid},None
  if p=='/api/studio/scan':
   c.execute('BEGIN IMMEDIATE'); t=row(c,'SELECT * FROM tickets WHERE token=?',(d['token'].strip(),));
   if not t or t['status']!='valid': raise ApiError('Billet inconnu, remboursé ou déjà scanné.')
   if not d.get('event') or t['event_id']!=d['event']: raise ApiError('Sélectionne le bon événement.')
   event=row(c,'SELECT * FROM events WHERE id=?',(t['event_id'],)); start=datetime.fromisoformat(event['date']); current=datetime.now(timezone.utc)
   if event['status']=='cancelled' or not start-timedelta(hours=2)<=current<=start+timedelta(hours=12): raise ApiError('Contrôle hors créneau autorisé (2 h avant à 12 h après).')
   c.execute("UPDATE tickets SET status='checked',checked_at=? WHERE id=?",(now(),t['id'])); audit(c,u,'checkin',t['id']); return {'participant':t['participant'],'ok':True},None
  if p=='/api/studio/refund':
   c.execute('BEGIN IMMEDIATE'); o=row(c,"SELECT * FROM orders WHERE id=? AND status='paid'",(d['id'],));
   if not o: raise ApiError('Commande non remboursable.')
   c.execute("UPDATE orders SET status='refunded' WHERE id=?",(o['id'],)); c.execute("UPDATE tickets SET status='void' WHERE order_id=? AND status!='checked'",(o['id'],)); notify(c,o['user_id'],'Remboursement simulé'); audit(c,u,'demo_refund',o['id']); return {'ok':True},None
  if p=='/api/studio/export':
   kind=d.get('kind'); queries={'tickets':('SELECT participant,event_id,status,checked_at FROM tickets',['participant','event_id','status','checked_at']),'orders':('SELECT id,event_id,quantity,total,status,created FROM orders',['id','event_id','quantity','total','status','created']),'members':('SELECT id,email,created FROM users WHERE role=\'member\'',['id','email','created']),'expenses':('SELECT event_id,label,amount,created FROM expenses',['event_id','label','amount','created'])}
   if kind not in queries: raise ApiError('Export non autorisé.',403)
   q,fields=queries[kind]; data=rows(c,q); audit(c,u,'export_'+kind,kind); return {'fields':fields,'rows':data},None
  if p=='/api/studio/promo':
   code=str(d['code']).strip().upper();
   if not re.fullmatch(r'[A-Z0-9_-]{2,30}',code): raise ApiError('Code invalide.')
   if not 1<=int(d['quota'])<=100000: raise ApiError('Quota invalide.')
   c.execute('INSERT INTO promos(code,percent,quota) VALUES(?,?,?)',(code,int(d['percent']),int(d['quota']))); audit(c,u,'promo_create',code); return {'ok':True},None
  if p=='/api/studio/expense':
   n=int(d['amount']);
   if n<0: raise ApiError('Montant invalide.')
   c.execute('INSERT INTO expenses VALUES(?,?,?,?,?)',(uid(),d['event'],str(d['label'])[:100],n,now())); return {'ok':True},None
  if p=='/api/studio/record':
   if d['kind'] not in ['partners','team','marketing','solidarity','content']: raise ApiError('Type invalide.')
   i=uid(); c.execute('INSERT INTO records VALUES(?,?,?,?,?)',(i,d['kind'],str(d['title'])[:150],str(d.get('details',''))[:4000],now())); audit(c,u,'record_create',i); return {'ok':True},None
  raise ApiError('Route inconnue.',404)
if __name__=='__main__':
 init(); host=os.environ.get('MINGLE_HOST') or ('0.0.0.0' if os.environ.get('MINGLE_ALLOW_CLOUD')=='1' else '127.0.0.1'); port=int(os.environ.get('PORT') or os.environ.get('MINGLE_PORT') or '8080');
 allowed=['127.0.0.1','localhost'];
 if os.environ.get('MINGLE_ALLOW_CLOUD')=='1': allowed += ['0.0.0.0','::']
 if host not in allowed: raise SystemExit('Local demo only: refusing non-loopback bind. Set MINGLE_ALLOW_CLOUD=1 for approved cloud demo.')
 print(f'MINGLE DEMO: http://{host}:{port}',flush=True); ThreadingHTTPServer((host,port),Handler).serve_forever()
