"""Read configuration only, no network or secrets printed."""
from pathlib import Path
import os,sys
root=Path(__file__).resolve().parents[1]
env={}
for name in ['.env','.env.local']:
 p=root/name
 if p.exists():
  for line in p.read_text(encoding='utf-8-sig').splitlines():
   if '=' in line and not line.lstrip().startswith('#'):
    k,v=line.split('=',1);env[k.strip()]=v.strip().strip('"\'')
keys=['SUPABASE_URL','SUPABASE_ANON_KEY','SUPABASE_SERVICE_ROLE_KEY','DATABASE_URL','STRIPE_SECRET_KEY','STRIPE_WEBHOOK_SECRET','RESEND_API_KEY','EMAIL_FROM','PUBLIC_BASE_URL']
missing=[]
for k in keys:
 v=os.environ.get(k,env.get(k,''));present=bool(v);print(k+': '+('présent' if present else 'à renseigner'));missing.extend([] if present else [k])
print('Configuration renseignée uniquement : aucune connexion vérifiée.' if not missing else f'{len(missing)} variables à renseigner. La démo fonctionne sans elles.')
print('Production NON activée par cet outil.')
