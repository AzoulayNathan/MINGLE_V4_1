"""Export crawlable SEO event pages from explicit, human-validated records only.
This is a production integration scaffold, not wired to the local SQLite demo.
Usage: python build.py --origin https://real-domain --input verified.json --output ./seo-export
Default output is noindex. --publish enables indexability only for validated input.
"""
import argparse, json, re, html
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse
from xml.sax.saxutils import escape as xml_escape

def build(origin, records, output, publish=False):
 origin=origin.rstrip('/');u=urlparse(origin)
 if u.scheme!='https' or not u.hostname or u.path or u.query or u.fragment or u.hostname in ('localhost','example.com') or u.hostname.endswith(('.invalid','.local','.test')):raise ValueError('Origine HTTPS réelle requise.')
 output=Path(output);output.mkdir(parents=True,exist_ok=True); urls=[]; seen=set()
 for e in records:
  if e.get('demo') is not False or e.get('verified') is not True or e.get('status')!='published':continue
  slug=e['slug'];assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug) and slug not in seen;seen.add(slug)
  dt=datetime.fromisoformat(e['start']);end=datetime.fromisoformat(e['end']);assert dt.tzinfo and end.tzinfo and end>dt and dt>datetime.now(timezone.utc)
  assert all(str(e[k]).strip() for k in ('title','description','venue','street','city','postal','image','booking_url'))
  for k in ('image','booking_url'):assert urlparse(e[k]).scheme=='https' and urlparse(e[k]).netloc
  assert isinstance(e['price_cents'],int) and e['price_cents']>=0
  url=origin+'/sorties/'+slug+'/';urls.append(url);schema={'@context':'https://schema.org','@type':'Event','name':e['title'],'description':e['description'],'startDate':e['start'],'endDate':e['end'],'eventStatus':'https://schema.org/EventScheduled','eventAttendanceMode':'https://schema.org/OfflineEventAttendanceMode','location':{'@type':'Place','name':e['venue'],'address':{'@type':'PostalAddress','streetAddress':e['street'],'addressLocality':e['city'],'postalCode':e['postal'],'addressCountry':'FR'}},'image':[e['image']],'organizer':{'@type':'Organization','name':'MINGLE','url':origin},'offers':{'@type':'Offer','url':e['booking_url'],'price':e['price_cents']/100,'priceCurrency':'EUR','availability':'https://schema.org/'+('SoldOut' if e.get('sold_out') else 'InStock')}}
  esc=lambda v:html.escape(str(v),quote=True);j=json.dumps(schema,ensure_ascii=False).replace('<','\\u003c');robots='index,follow' if publish else 'noindex,nofollow';title=esc(e['title']+' à '+e['city']+' | MINGLE');page=f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><meta name="description" content="{esc(e["description"][:155])}"><meta name="robots" content="{robots}"><link rel="canonical" href="{esc(url)}"><meta property="og:title" content="{title}"><meta property="og:image" content="{esc(e["image"])}"><meta property="og:url" content="{esc(url)}"><script type="application/ld+json">{j}</script></head><body><main><h1>{esc(e["title"])}</h1><img src="{esc(e["image"])}" alt="{esc(e["title"])}" width="800"><p>{esc(e["description"])}</p><p>Le {esc(dt.isoformat())} – {esc(end.isoformat())}</p><p>{esc(e["venue"])} · {esc(e["street"])} · {esc(e["postal"])} {esc(e["city"])}</p><p>{e["price_cents"]/100:.2f} € TTC · {"Complet" if e.get("sold_out") else "Disponible"}</p><a href="{esc(e["booking_url"])}">Réserver sur MINGLE</a></main></body></html>'
  dest=output/'sorties'/slug;dest.mkdir(parents=True,exist_ok=True);(dest/'index.html').write_text(page)
 # no stale files: require a fresh output directory operationally.
 (output/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+xml_escape(x)+'</loc></url>' for x in (urls if publish else []))+'</urlset>')
 (output/'robots.txt').write_text(('User-agent: *\nDisallow: /membre\nDisallow: /studio\nDisallow: /demo\nDisallow: /api\nUser-agent: OAI-SearchBot\nDisallow: /membre\nDisallow: /studio\nDisallow: /demo\nDisallow: /api\nSitemap: '+origin+'/sitemap.xml\n') if publish else 'User-agent: *\nDisallow: /\n')
 return urls
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--origin',required=True);p.add_argument('--input',required=True);p.add_argument('--output',required=True);p.add_argument('--publish',action='store_true');a=p.parse_args();out=Path(a.output);assert not out.exists() or not any(out.iterdir()),'Utiliser un dossier de sortie neuf.';print(len(build(a.origin,json.loads(Path(a.input).read_text()),out,a.publish)),'pages validées')
