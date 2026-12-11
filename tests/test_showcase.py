import sys,os,tempfile,subprocess,time,unittest,socket,urllib.request,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from test_api import Client
ROOT=Path(__file__).resolve().parents[1]
class Showcase(unittest.TestCase):
 def test_seed_and_scan(self):
  with tempfile.TemporaryDirectory() as td:
   s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close();url=f'http://127.0.0.1:{port}';env={**os.environ,'MINGLE_DB':str(Path(td)/'demo.sqlite'),'MINGLE_SEED_DEMO':'1','MINGLE_PORT':str(port)}
   for cycle in range(2):
    p=subprocess.Popen([sys.executable,str(ROOT/'server.py')],env=env,stdout=subprocess.DEVNULL)
    try:
     for _ in range(80):
      try:Client(url).call('health');break
      except OSError:time.sleep(.1)
     a=Client(url);a.login();m=a.call('member');self.assertTrue(m['orders'] and m['tickets'] and m['favorites'] and m['notifications']);self.assertTrue(any(t['status']=='checked' for t in m['tickets']));self.assertTrue(any(t['status']=='void' for t in m['tickets']));a.call('studio/demo-scan',status=403)
     b=Client(url);b.login(True);studio=b.call('studio');counts=(len(studio['members']),len(studio['orders']),len(studio['tickets']));self.assertGreater(counts[1],20);self.assertEqual({r['kind'] for r in studio['records']},{'partners','team','marketing','content','solidarity'});self.assertTrue(studio['expenses'] and studio['contacts'] and studio['newsletter']);self.assertEqual(len(b.call('events')),24)
     if cycle==0:
      before=counts;t=b.call('studio/demo-scan');b.call('studio/scan',t);b.call('studio/scan',t,status=400)
     else:self.assertEqual(counts,before)
     self.assertIn('Disallow: /',urllib.request.urlopen(url+'/robots.txt').read().decode());manifest=json.load(urllib.request.urlopen(url+'/manifest.webmanifest'));self.assertEqual(manifest['start_url'],'/app')
    finally:p.terminate();p.wait()
if __name__=='__main__':unittest.main(verbosity=2)
