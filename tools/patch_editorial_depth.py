"""Deepen three editorial universes + signup field persistence + demo banner check."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "public" / "app.js"
t = APP.read_text(encoding="utf-8")
log = []

new_specs = r"""editorialSpecs={
concept:{label:'LE CONCEPT',title:'La vie se partage.',sub:'Un premier bonjour. Et tout peut changer.',lead:'Une première sortie, c’est simple : tu choisis une ambiance, tu réserves ta place, tu arrives — et le premier bonjour fait le reste. MINGLE organise le cadre ; toi, tu vis le moment.',art:'concept',cta:'Trouver mon prochain plan',chapters:[['01','Avant de sortir','Choisis ton ambiance.','Un apéro en terrasse, un atelier céramique, une balade photo ou un dîner à table. Tu filtres selon l’envie du moment. Viens seul·e — c’est même l’idée — ou accompagne un ami.','apero','Voir les sorties','/experiences'],['02','Le jour J','Le premier bonjour.','Le lieu, l’heure et ton billet sont dans Mon MINGLE. Sur place, l’accueil lance les présentations sans forcer la conversation. Tu n’as rien à performer : juste être là.','dating','Découvrir les rencontres','/experiences?category=Speed+Dating'],['03','Et après ?','Ce qui reste.','Parfois un numéro. Parfois juste un souvenir. Parfois l’envie de recommencer la semaine suivante. La suite te appartient — MINGLE ne force aucun contact.','game','Créer mon compte','/inscription']],banner:'Pas besoin d’une occasion spéciale.',aside:['Comment se déroule une première sortie ?',[['Tu explores le catalogue.','Ville, date, univers, budget : les filtres réagissent tout de suite.'],['Tu réserves ta place.','Confirmation claire, pas de surprise le jour J.'],['Tu arrives.','Un cadre pensé pour faciliter le premier échange.'],['Tu décides de la suite.','Aucune obligation de garder contact.']]],faq:[['Puis-je venir seul·e ?','Oui. Les formats sont pensés pour faciliter les échanges, surtout quand on arrive sans connaître personne.'],['Est-ce uniquement pour les célibataires ?','Non. Les sorties amicales et collectives sont aussi au cœur de MINGLE.'],['Faut-il un compte pour découvrir ?','Tu peux parcourir le catalogue librement. Le compte sert à réserver et à retrouver tes billets.']]},
communaute:{label:'LA COMMUNAUTÉ',title:'Viens comme tu es.',sub:'Des gens différents. Une envie commune : sortir.',lead:'Ici, personne ne joue un rôle. Timide ou bavard·e, nouveau·elle à Paris ou juste curieux·se : tu viens comme tu es. La bienveillance n’est pas un slogan — c’est la condition d’entrée.',art:'community',cta:'Voir les prochains plans',chapters:[['01','Le premier pas','Une place à table.','Petit groupe ou soirée plus large : tu choisis le format qui te met à l’aise. Le point commun, ce n’est pas d’être déjà ami·e — c’est d’avoir envie de partager un moment.','food','Trouver un dîner','/experiences?category=Brunchs+%26+D%C3%AEners'],['02','On bouge ensemble','Des passions en commun.','Sport, culture, ateliers : l’activité donne une raison naturelle de commencer à parler. Moins de « alors, tu fais quoi dans la vie ? », plus de « on recommence ? ».','sport','Voir les activités','/experiences'],['03','La suite','Garder le contact, à ton choix.','MINGLE Connect est prévu pour prolonger les rencontres uniquement avec l’accord des personnes. Cette fonctionnalité sociale n’est pas encore ouverte — aucune promesse d’usage dès maintenant.','dating','Découvrir Mon MINGLE','/app']],banner:'La vraie vie commence par un bonjour.',aside:['Charte de bienveillance',[['Respect','Écoute, langage correct, pas de pression.'],['Consentement','Pas de contact forcé, avant ni après.'],['Inclusion','Chacun·e arrive avec son rythme et son histoire.'],['Aide','Un souci ? L’équipe est joignable via Contact.']]],faq:[['Comment MINGLE protège ma vie privée ?','Le profil reste privé par défaut. Le futur espace social nécessitera un consentement distinct.'],['Et si je ne suis pas à l’aise ?','Choisis les formats qui te correspondent et contacte l’équipe si besoin. Tu n’es jamais obligé·e de rester.'],['Y a-t-il une modération ?','Les règles de bienveillance s’appliquent aux sorties. Les outils de signalement sociaux arriveront avec Connect.']]},
solidaire:{label:'MINGLE SOLIDAIRE',title:'Ensemble, on peut faire plus.',sub:'Se rencontrer. Donner un peu de son temps. Agir ensemble.',lead:'Se rencontrer peut aussi servir à autre chose. MINGLE s’engage à reverser chaque année 1 % de ses bénéfices à des associations — base comptable, bénéficiaires et justificatifs publiés après validation. Pas de chiffre inventé en attendant.',art:'solidarity',cta:'Voir les sorties solidaires',chapters:[['01','Notre engagement','1 % des bénéfices.','La base de calcul (bénéfice comptable), les associations et le calendrier de versement seront validés avant les premiers dons. Aucun montant n’est affiché tant qu’il n’est pas réel.','solidarity','Comprendre l’engagement','#engagement'],['02','Passer à l’action','Une sortie peut aussi être utile.','Formats solidaires, ateliers collectifs et initiatives locales : on se rencontre autour d’un geste concret, pas autour d’un discours.','art','Explorer les sorties solidaires','/experiences?category=Solidaire'],['03','Rendre des comptes','Des actes, pas des promesses.','Bénéficiaires, montants et justificatifs seront publiés lorsque les versements auront eu lieu. Aucun bilan n’est encore disponible — et nous ne simulerons pas de preuve sociale.','game','Proposer un partenariat','/contact']],banner:'De petites actions. De vrais changements.',aside:['Comment contribuer aujourd’hui ?',[['Participer','Réserve une sortie marquée Solidaire dans le catalogue.'],['Proposer','Association, lieu, projet : écris via Contact.'],['Suivre','Le bilan annuel sera publié ici dès qu’il existera.'],['Transparence','Pas de chiffre marketing en attendant les comptes validés.']]],faq:[['Quand les dons seront-ils publiés ?','Un bilan annuel sera publié après validation des montants et des versements.'],['Comment proposer une association ?','Contacte l’équipe MINGLE via la page Contact pour présenter ton projet.'],['Les sorties solidaires sont-elles gratuites ?','Certaines le sont, d’autres ont un tarif. Le détail figure sur chaque fiche sortie.']]}}
"""

# Replace editorialSpecs object
j = t.find("editorialSpecs=")
if j < 0:
    log.append("FAIL no editorialSpecs")
else:
    start = t.find("{", j)
    depth = 0
    end = None
    for n, ch in enumerate(t[start:], start):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end = n + 1
                break
    if end is None:
        log.append("FAIL specs end")
    else:
        t = t[:j] + new_specs + t[end:]
        log.append("OK editorialSpecs deepened")

# Enrich editorialV4 to render aside blocks with distinct personality
old_fn_start = "function editorialV4(page,base){"
# Find and replace the plans section intro + insert aside before plans
old_aside_anchor = (
    '<section id="plans" class="section container">'
    '<div class="section-head"><h2>${page===\'solidaire\'?\'Agir ensemble.\':\'Et si on sortait ?\'}</h2>'
)
new_aside_anchor = (
    '${x.aside?`<section class="story-aside container" data-story-chapter>'
    '<div class="story-aside-card"><h2>${x.aside[0]}</h2>'
    '<ol class="story-aside-list">${x.aside[1].map(([a,b])=>`<li><b>${a}</b><span>${b}</span></li>`).join(\'\')}</ol>'
    '</div></section>`:\'\'}'
    '<section id="plans" class="section container">'
    '<div class="section-head"><h2>${page===\'solidaire\'?\'Agir ensemble.\':page===\'communaute\'?\'Des sorties pour se rejoindre.\':\'Et si on sortait ?\'}</h2>'
)
if old_aside_anchor in t:
    t = t.replace(old_aside_anchor, new_aside_anchor, 1)
    log.append("OK aside render")
else:
    log.append("FAIL aside anchor")

# Signup: persist new optional fields when advancing from privacy step
old_signup = "if(act==='signup'){if(step<5){Object.assign(draft,d);if(step===4)draft.marketing=!!d.marketing;step++;saveDraft();signup()}"
new_signup = (
    "if(act==='signup'){if(step<5){Object.assign(draft,d);"
    "if(step===3){draft.style=d.style;draft.social=d.social;draft.group=d.group;draft.zones=d.zones;draft.days=d.days;draft.budget=d.budget}"
    "if(step===4){draft.marketing=!!d.marketing;draft.notif_booking=!!d.notif_booking;draft.visibility=d.visibility||draft.visibility}"
    "step++;saveDraft();signup()}"
)
if old_signup in t:
    t = t.replace(old_signup, new_signup, 1)
    log.append("OK signup field persist")
else:
    log.append("FAIL signup pattern")

APP.write_text(t, encoding="utf-8")

# CSS for aside blocks — distinct per universe
css_path = ROOT / "public" / "signature.css"
css = css_path.read_text(encoding="utf-8")
block = """
.story-aside{margin:clamp(2rem,5vw,3.5rem) auto}
.story-aside-card{padding:clamp(1.4rem,3vw,2.2rem);border-radius:28px;background:rgba(247,240,230,.92);border:1px solid rgba(110,13,46,.12)}
.story-concept .story-aside-card{border-left:6px solid #ffc82e}
.story-communaute .story-aside-card{border-left:6px solid #c9b6ff;background:linear-gradient(135deg,#f7f0e6,#efe6ff)}
.story-solidaire .story-aside-card{border-left:6px solid #ff5b4d;background:linear-gradient(135deg,#f7f0e6,#e8f2e6)}
.story-aside-list{list-style:none;margin:1rem 0 0;padding:0;display:grid;gap:12px}
.story-aside-list li{display:grid;gap:4px;padding:10px 0;border-top:1px solid rgba(110,13,46,.1)}
.story-aside-list li b{font-family:Recoleta,Georgia,serif;color:var(--wine);font-size:1.05rem}
.story-aside-list li span{color:#4a3a3a;line-height:1.45}
.story-v5 .story-chapter.reverse{flex-direction:row-reverse}
@media(max-width:760px){.story-v5 .story-chapter,.story-v5 .story-chapter.reverse{flex-direction:column}}
"""
if ".story-aside-card" not in css:
    css += block
    css_path.write_text(css, encoding="utf-8")
    log.append("OK aside css")
else:
    log.append("OK aside css exists")

(ROOT / "tools" / "_editorial_log.txt").write_text("\n".join(log), encoding="utf-8")
print("\n".join(log))
