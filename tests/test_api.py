from datetime import datetime,timezone,timedelta
import uuid
import unittest, tempfile, subprocess, os, sys, time, urllib.request, urllib.error, json, http.cookiejar, socket, concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Client:
 def __init__(self,url): self.url=url; self.opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
 def call(self,path,data=None,status=200):
  if path=='order' and data is not None and 'request_key' not in data: data={**data,'request_key':str(uuid.uuid4())}
  req=urllib.request.Request(self.url+'/api/'+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'})
  try:
   with self.opener.open(req,timeout=10) as r: result=json.load(r); actual=r.status
  except urllib.error.HTTPError as e: actual=e.code; result=json.load(e)
  assert actual==status,(path,actual,result,status); return result
 def login(self,admin=False): return self.call('login',{'email':'studio@mingle.local' if admin else 'demo@mingle.local','password':'MingleDemo2027!'})
class Integration(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory(); sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close();cls.url=f'http://127.0.0.1:{port}';cls.proc=subprocess.Popen([sys.executable,str(ROOT/'server.py')],env={**os.environ,'MINGLE_DB':str(Path(cls.tmp.name)/'test.sqlite'),'MINGLE_PORT':str(port)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  for i in range(60):
   try: Client(cls.url).call('health');break
   except OSError: time.sleep(.1)
  else: raise RuntimeError('server not ready')
 @classmethod
 def tearDownClass(cls): cls.proc.terminate();cls.proc.wait(timeout=5);cls.tmp.cleanup()
 def client(self): return Client(self.url)
 def test_01_catalogue(self):
  es=self.client().call('events');self.assertEqual(len(es),24);self.assertEqual(len(set(x['id'] for x in es)),24);self.assertTrue(all(x['remaining']==x['capacity'] for x in es));self.assertTrue(all((ROOT/'public/assets'/f"{x['image']}.webp").exists() for x in es))
 def test_02_auth_and_permissions(self):
  a=self.client();a.call('studio',status=401);a.call('login',{'email':'demo@mingle.local','password':'wrong-password'},401);a.login();a.call('studio',status=403);a.call('logout',{});self.assertIsNone(a.call('me'))
 def test_03_signup_profile_favorite(self):
  a=self.client();u=a.call('signup',{'email':'test@example.local','password':'TestPassword2027!','terms':True,'profile':{'first':'Test','city':'Paris','visible':True,'interests':['Ateliers créatifs']}});self.assertFalse(u['profile']['visible']);a.call('profile',{'city':'Lyon'});self.assertEqual(a.call('me')['profile']['city'],'Lyon');self.assertTrue(a.call('favorite',{'event':'ceramique'})['active']);self.assertIn('ceramique',a.call('member')['favorites']);self.assertFalse(a.call('favorite',{'event':'ceramique'})['active'])
 def test_04_purchase_scan_refund(self):
  a=self.client();a.login();e=next(x for x in a.call('events') if x['id']=='apero-rooftop');a.call('order',{'event':e['id'],'quantity':2,'terms':True,'simulate_failure':True},400);self.assertEqual(len(a.call('member')['orders']),0);o=a.call('order',{'event':e['id'],'quantity':2,'terms':True,'promo':'BIENVENUE10','participants':['Camille','Alex']});self.assertEqual(o['total'],3420);ts=a.call('member')['tickets'];self.assertEqual(len(ts),2);self.assertNotEqual(ts[0]['token'],ts[1]['token']);self.assertTrue(a.call('qr/'+ts[0]['token'])['image'].startswith('data:image/png;base64,'));b=self.client();b.login(True);b.call('studio/scan',{'token':ts[0]['token'],'event':'yoga-brunch'},400);b.call('studio/scan',{'token':ts[0]['token'],'event':e['id']},400);b.call('studio/scan',{'token':ts[0]['token']},400);updated=dict(next(x for x in b.call('studio')['events'] if x['id']==e['id']));updated['date']=(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat();b.call('studio/event',updated);b.call('studio/scan',{'token':ts[0]['token'],'event':e['id']});b.call('studio/scan',{'token':ts[0]['token']},400);a.call('review',{'event':e['id'],'rating':5});b.call('studio/refund',{'id':o['id']});self.assertEqual(sorted(t['status'] for t in a.call('member')['tickets']),['checked','void']);self.assertEqual(next(x for x in a.call('events') if x['id']==e['id'])['remaining'],e['capacity'])
 def test_05_event_admin_and_race(self):
  b=self.client();b.login(True);e=dict(b.call('studio')['events'][0]);e.update(id='one-seat-test',title='Test one seat',capacity=1,price=100,status='draft');b.call('studio/event',e);self.assertNotIn(e['id'],[x['id'] for x in b.call('events')]);e['status']='published';b.call('studio/event',e)
  def buy(i):
   a=self.client();a.login();r=urllib.request.Request(self.url+'/api/order',data=json.dumps({'event':e['id'],'quantity':1,'terms':True,'request_key':str(uuid.uuid4())}).encode(),headers={'Content-Type':'application/json'});
   try:
    with a.opener.open(r,timeout=10) as rr:return rr.status
   except urllib.error.HTTPError as err:return err.code
  with concurrent.futures.ThreadPoolExecutor(2) as pool: self.assertEqual(sorted(pool.map(buy,range(2))),[200,400]);
  e['price']=300;b.call('studio/event',e);o=next(x for x in b.call('studio')['orders'] if x['event_id']==e['id']);self.assertEqual(o['total'],100)
  e['status']='cancelled';b.call('studio/event',e,400);b.call('studio/refund',{'id':o['id']});b.call('studio/event',e);self.assertNotIn(e['id'],[x['id'] for x in b.call('events')]);
 def test_06_studio_records(self):
  b=self.client();b.login(True);b.call('studio/promo',{'code':'TEST20','percent':20,'quota':2});b.call('studio/expense',{'event':'apero-rooftop','label':'Lieu','amount':2000});b.call('studio/record',{'kind':'partners','title':'Lieu test','details':'Brouillon'});s=b.call('studio');self.assertTrue(any(x['code']=='TEST20' for x in s['promos']));self.assertTrue(any(x['label']=='Lieu' for x in s['expenses']));self.assertTrue(any(x['title']=='Lieu test' for x in s['records']))
 def test_07_idempotence_and_age(self):
  a=self.client();a.login();d={'event':'ceramique','quantity':1,'terms':True,'request_key':'test-idem-1'};one=a.call('order',d);two=a.call('order',d);self.assertEqual(one,two);a.call('order',{**d,'quantity':2},409);a.call('profile',{'age':12},400);a.call('profile',{'age':25});self.assertEqual(a.call('me')['profile']['age'],25)
 def test_08_past_event(self):
  b=self.client();b.login(True);e=dict(b.call('studio')['events'][0]);e.update(id='past-test',date=(datetime.now(timezone.utc)-timedelta(days=1)).isoformat(),status='published');b.call('studio/event',e);self.assertNotIn('past-test',[x['id'] for x in b.call('events')]);self.assertTrue(any(x['id']=='past-test' for x in b.call('studio')['events']))
 def test_09_export(self):
  a=self.client();a.login();a.call('studio/export',{'kind':'members'},403);b=self.client();b.login(True);ex=b.call('studio/export',{'kind':'members'});self.assertEqual(ex['fields'],['id','email','created']);self.assertTrue(all('profile' not in x for x in ex['rows']));self.assertTrue(any(x['action']=='export_members' for x in b.call('studio')['audit']))
if __name__=='__main__': unittest.main(verbosity=2)
