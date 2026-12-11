import sys,tempfile,unittest,json
from pathlib import Path
from datetime import datetime,timedelta,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'production/seo'));from build import build
class SEO(unittest.TestCase):
 def test_no_fake_pages_and_validated_markup(self):
  with tempfile.TemporaryDirectory() as td:
   data=json.loads((ROOT/'production/seo/event.example.json').read_text());self.assertEqual(build('https://mingle-verification.example.org',data,td),[]);self.assertFalse((Path(td)/'sorties').exists());self.assertIn('Disallow: /',(Path(td)/'robots.txt').read_text());self.assertNotIn('<loc>',(Path(td)/'sitemap.xml').read_text())
  with tempfile.TemporaryDirectory() as td:
   now=datetime.now(timezone.utc);record=dict(data[0],demo=False,verified=True,status='published',start=(now+timedelta(days=30)).isoformat(),end=(now+timedelta(days=30,hours=2)).isoformat(),title='Test synthétique de validation',image='https://mingle-verification.example.org/image.webp',booking_url='https://mingle-verification.example.org/reserver');urls=build('https://mingle-verification.example.org',[record],td);self.assertEqual(len(urls),1);page=(Path(td)/'sorties'/record['slug']/'index.html').read_text();self.assertIn('application/ld+json',page);self.assertIn('noindex,nofollow',page);self.assertNotIn('<loc>',(Path(td)/'sitemap.xml').read_text())
if __name__=='__main__':unittest.main(verbosity=2)
