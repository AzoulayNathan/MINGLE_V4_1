"""Seed isolated local demo database. Never import in production. Idempotent marker."""
import json, secrets
from datetime import datetime, timedelta, timezone

def seed(c, uid, digest, now):
 c.execute('CREATE TABLE IF NOT EXISTS demo_seed_version(version TEXT PRIMARY KEY)')
 if c.execute("SELECT 1 FROM demo_seed_version WHERE version='v3'").fetchone(): return
 member=c.execute("SELECT id FROM users WHERE email='demo@mingle.local'").fetchone()[0]
 admin=c.execute("SELECT id FROM users WHERE email='studio@mingle.local'").fetchone()[0]
 names=['Alex','Inès','Sam','Nora','Jules','Lina','Robin','Sofia','Mehdi','Léa','Noa','Maya']
 ids=[(member,'Camille')]
 for i,name in enumerate(names):
  u=uid();salt=secrets.token_hex(16);c.execute('INSERT INTO users VALUES(?,?,?,?,?,?,?)',(u,f'profil-{i+1}@example.invalid',digest(secrets.token_urlsafe(24),salt),salt,'member',json.dumps({'first':name,'city':'Paris','age':24+i,'visible':False,'marketing':False,'interests':['Apéros & Afterworks','Ateliers créatifs']}),now()));ids.append((u,name))
 base=datetime.now(timezone.utc)
 # Add a past and live event only for showcase; catalogue tests use unseeded DB.
 template=dict(c.execute("SELECT * FROM events WHERE id='apero-rooftop'").fetchone())
 for eid,title,dt,status in [('demo-past','Apéro des nouveaux · passé',base-timedelta(days=5),'archived'),('demo-live','Check-in démo · en cours',base+timedelta(minutes=30),'closed'),('demo-draft','Atelier des nouveaux · brouillon',base+timedelta(days=60),'draft'),('demo-cancelled','Sortie annulée · exemple',base+timedelta(days=22),'cancelled')]:
  e=dict(template,id=eid,title=title,date=dt.isoformat(),status=status,capacity=32)
  c.execute('INSERT OR IGNORE INTO events VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',tuple(e[k] for k in ['id','title','category','pillar','city','location','date','price','capacity','image','kind','description','status','age','questions']))
 def purchase(user,name,eid,qty,stamp,state='paid',checked=False):
  ev=c.execute('SELECT price,capacity FROM events WHERE id=?',(eid,)).fetchone()
  if not ev:return
  sold=c.execute("SELECT COALESCE(SUM(quantity),0) FROM orders WHERE event_id=? AND status='paid'",(eid,)).fetchone()[0]
  if state=='paid' and sold+qty>ev['capacity']:return
  o=uid();c.execute('INSERT INTO orders VALUES(?,?,?,?,?,?,?,?,?)',(o,user,eid,qty,ev['price']*qty,state,stamp,json.dumps({'demo':True}),''))
  for j in range(qty):c.execute('INSERT INTO tickets VALUES(?,?,?,?,?,?,?)',(uid(),o,eid,uid(),'checked' if checked else 'void' if state=='refunded' else 'valid',stamp if checked else None,name if j==0 else f'Invité de {name}'))
  c.execute('INSERT INTO outbox VALUES(?,?,?,?)',(uid(),user,'Billet démo · '+eid,stamp))
 for j,(u,name) in enumerate(ids):
  stamp=(base-timedelta(days=14-j)).isoformat();purchase(u,name,'demo-past',1,stamp,checked=True)
  for k,eid in enumerate(['apero-rooftop','yoga-brunch','atelier-cuisine','ceramique']):
   if j%3!=k%3:purchase(u,name,eid,1+(j%4==0),stamp)
 # One realistic sold-out example (only in a newly seeded demo).
 sold=c.execute("SELECT COALESCE(SUM(quantity),0) FROM orders WHERE event_id='ceramique' AND status='paid'").fetchone()[0]
 if sold>0:c.execute("UPDATE events SET capacity=? WHERE id='ceramique'",(sold,))
 purchase(member,'Camille','demo-live',1,now());purchase(member,'Camille','apero-rooftop',1,now(),state='refunded')
 for e in ['ceramique','atelier-cuisine']:c.execute('INSERT OR IGNORE INTO favorites VALUES(?,?)',(member,e))
 for eid,amount in [('apero-rooftop',16500),('atelier-cuisine',22000),('yoga-brunch',9000),('demo-past',12000)]:
  c.execute('INSERT INTO expenses VALUES(?,?,?,?,?)',(uid(),eid,'Location / matériel (fictif)',amount,now()))
 for kind,title,detail in [('partners','Terrasse Démo · Bastille','Lieu fictif · 36 places · accès à confirmer'),('partners','Atelier Démo · Canal','Partenaire fictif · convention non signée'),('team','Nora · accueil','Affectation exemple, aucun droit créé'),('team','Alex · organisation','Affectation exemple, aucun droit créé'),('marketing','Sortir ce week-end','Brouillon de newsletter fictif · non envoyé'),('marketing','Bienvenue chez MINGLE','Brouillon de campagne · non envoyé'),('content','Hero · Sortir, rencontrer, partager','Brouillon · non publié'),('solidarity','Association fictive · lien social','Projet exemple · aucun don effectué')]:
  c.execute('INSERT INTO records VALUES(?,?,?,?,?)',(uid(),kind,title,detail,now()))
 c.execute('INSERT OR IGNORE INTO newsletter VALUES(?,?)',('newsletter-demo@example.invalid',now()))
 c.execute('INSERT INTO contacts VALUES(?,?,?,?,?)',(uid(),'support-demo@example.invalid','Question sur un billet','Message fictif : comment retrouver mon QR ?',now()))
 c.execute('INSERT INTO audit(actor,action,object_id,created) VALUES(?,?,?,?)',(admin,'demo_seed','v3',now()))
 c.execute("INSERT INTO demo_seed_version VALUES('v3')")
