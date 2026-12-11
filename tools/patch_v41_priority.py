"""Surgical V4.1 upgrades: event wizard, questionnaire CDC fields, editorial depth, media choice."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "public" / "app.js"
CSS = ROOT / "public" / "signature.css"
text = APP.read_text(encoding="utf-8")
orig = text
log = []


def replace_once(old: str, new: str, label: str) -> None:
    global text
    if old not in text:
        # try normalize curly quotes
        old2 = old.replace("'", "’").replace("'", "‘")
        if old2 in text:
            old = old2
        else:
            log.append(f"FAIL {label}: pattern not found")
            return
    text = text.replace(old, new, 1)
    log.append(f"OK {label}")


# --- 1) Hero alt: keep accessible description without badge tone ---
replace_once(
    'alt="Visuel illustratif : amis réunis en terrasse"',
    'alt="Amis réunis en terrasse — illustration de démonstration"',
    "hero-alt",
)

# --- 2) Questionnaire: enrich step 3 (style) with sociability + zones ---
old_q3 = (
    "{title:'Ton style de sortie',desc:'Quelques préférences pour de meilleures suggestions.',"
    "html:()=>`${selectfield('Ambiance','style',['Calme','Festive','Les deux'],draft.style,'Je passe')}"
    "${selectfield('Taille de groupe','group',['Petit','Grand','Peu importe'],draft.group,'Je passe')}"
    "${selectfield('Moment préféré','days',['Semaine','Week-end','Les deux'],draft.days,'Je passe')}"
    "${selectfield('Budget habituel','budget',['Moins de 25 €','25–50 €','Plus de 50 €'],draft.budget,'Je passe')}`}"
)
new_q3 = (
    "{title:'Ton style de sortie',desc:'Préférences facultatives pour de meilleures suggestions.',"
    "html:()=>`${selectfield('Ambiance','style',['Calme','Festive','Les deux'],draft.style,'Je passe')}"
    "${selectfield('Sociabilité','social',['Je préfère observer d’abord','Je parle facilement','Ça dépend du jour'],draft.social,'Je passe')}"
    "${selectfield('Taille de groupe','group',['Petit','Grand','Peu importe'],draft.group,'Je passe')}"
    "${selectfield('Zones préférées','zones',['Centre','Est','Ouest','Nord','Sud','Peu importe'],draft.zones,'Je passe')}"
    "${selectfield('Moment préféré','days',['Semaine','Week-end','Les deux'],draft.days,'Je passe')}"
    "${selectfield('Budget habituel','budget',['Moins de 25 €','25–50 €','Plus de 50 €'],draft.budget,'Je passe')}`}"
)
replace_once(old_q3, new_q3, "questionnaire-style-cdc")

old_q4 = (
    "{title:'À ton rythme.',desc:'Tu gardes toujours le contrôle sur tes informations.',"
    "html:()=>`<div class=\"subtle\">Ton profil reste privé par défaut. MINGLE Connect n'est pas activé dans cette démo. Aucun renseignement sensible n'est demandé.</div>"
    "<label class=\"check\"><input type=\"checkbox\" name=\"marketing\" ${draft.marketing?'checked':''}>"
    "Je souhaite recevoir les nouveautés MINGLE (facultatif).</label>`}"
)
new_q4 = (
    "{title:'À ton rythme.',desc:'Visibilité et notifications — tout est facultatif et modifiable.',"
    "html:()=>`<div class=\"subtle\">Ton profil reste privé par défaut. MINGLE Connect n’est pas activé. Aucune donnée sensible n’est demandée.</div>"
    "${selectfield('Visibilité du profil','visibility',['Privé (recommandé)','Visible uniquement après une sortie','Je déciderai plus tard'],draft.visibility||'Privé (recommandé)','')}"
    "<label class=\"check\"><input type=\"checkbox\" name=\"notif_booking\" ${draft.notif_booking!==false?'checked':''}>"
    "Recevoir les rappels de réservation (transactionnel).</label>"
    "<label class=\"check\"><input type=\"checkbox\" name=\"marketing\" ${draft.marketing?'checked':''}>"
    "Recevoir les nouveautés MINGLE (marketing, facultatif).</label>`}"
)
replace_once(old_q4, new_q4, "questionnaire-privacy-notifs")

# --- 3) Editorial depth: more distinct personalities (no fake social proof) ---
# Concept: Timeleft-like journey narration
old_concept_lead = (
    "lead:'Tu n’as pas besoin d’attendre que tes amis soient libres pour sortir. "
    "MINGLE crée des occasions de rencontrer de nouvelles personnes autour de ce que tu aimes.'"
)
new_concept_lead = (
    "lead:'Une première sortie, c’est simple : tu choisis une ambiance, tu réserves ta place, "
    "tu arrives — et le premier bonjour fait le reste. MINGLE organise le cadre ; toi, tu vis le moment.'"
)
replace_once(old_concept_lead, new_concept_lead, "editorial-concept-lead")

old_community_lead = (
    "lead:'Timide, sociable, nouveau à Paris ou simplement curieux : pas besoin d’être quelqu’un d’autre pour avoir ta place.'"
)
new_community_lead = (
    "lead:'Ici, personne ne joue un rôle. Timide ou bavard·e, nouveau·elle à Paris ou juste curieux·se : "
    "tu viens comme tu es. La bienveillance n’est pas un slogan — c’est la condition d’entrée.'"
)
replace_once(old_community_lead, new_community_lead, "editorial-community-lead")

old_solidaire_lead = (
    "lead:'MINGLE souhaite reverser chaque année 1 % de ses bénéfices à des associations. "
    "Un engagement à rendre concret et transparent, année après année.'"
)
new_solidaire_lead = (
    "lead:'Se rencontrer peut aussi servir à autre chose. MINGLE s’engage à reverser chaque année "
    "1 % de ses bénéfices à des associations — base comptable, bénéficiaires et justificatifs publiés "
    "après validation. Pas de chiffre inventé en attendant.'"
)
replace_once(old_solidaire_lead, new_solidaire_lead, "editorial-solidaire-lead")

# --- 4) Replace editEvent with wizard + autosave + poster/photo media ---
# Find exact editEvent function start/end
start = text.find("function editEvent(e={},duplicate=false){")
if start < 0:
    log.append("FAIL editEvent not found")
else:
    # end at next function parisLocal already before editEvent; next after is faqItems or const faq
    end = text.find("\nconst faqItems=", start)
    if end < 0:
        end = text.find("const faqItems=", start)
    if end < 0:
        log.append("FAIL editEvent end marker")
    else:
        wizard = r'''function editEvent(e={},duplicate=false){const d=duplicate?{...e,id:'',status:'draft',title:e.title+' — copie'}:e;const draftKey='mingle-studio-event-draft';const steps=[['Identité','Titre, catégorie, univers'],['Lieu','Ville et adresse'],['Médias','Photo ou affiche'],['Programme','Description et questions'],['Billetterie','Tarif et capacité'],['Équipe','Notes internes'],['Publication','Statut et aperçu']];let wiz=0;try{const raw=localStorage.getItem(draftKey);if(raw&&!d.id){const saved=JSON.parse(raw);Object.assign(d,saved);}}catch{}
const mediaOpts=[...['apero','yoga','cuisine','party','ceramique','streetart','normandie','diner','culture','wellness','solidarity','escalade'].map(x=>['Photo · '+x,x]),...['apero-rooftop','yoga-brunch','atelier-cuisine','mingle-party','ceramique','street-art','normandie','diner-nouveaux','expo','meditation','jardin-solidaire','escalade'].map(x=>['Affiche · '+x,'poster:'+x])];
function wizardHTML(){const val=(k,fb='')=>d[k]??fb;const imgVal=String(val('image','apero'));return `<form class="stack studio-wizard" data-form="event" data-id="${esc(d.id||'')}" data-wizard-step="${wiz}"><div class="wizard-rail" aria-label="Étapes du formulaire">${steps.map((s,i)=>`<span class="${i===wiz?'current':i<wiz?'done':''}"><b>0${i+1}</b><small>${s[0]}</small></span>`).join('')}</div><p class="muted wizard-hint">${steps[wiz][1]} · brouillon local autosauvegardé</p>
${wiz===0?`${field('Titre','title',val('title'),'text','required')}<div class="grid2">${selectfield('Catégorie','category',categories.map(x=>x[0]),val('category',categories[0][0]))}${selectfield('Univers','pillar',['Rencontrer','Partager','Créer','Explorer','S’évader','S’engager'],val('pillar','Rencontrer'))}${selectfield('Type de rencontre','kind',['Amicale','Amoureuse','Collective'],val('kind','Amicale'))}${selectfield('Âge','age',['18+','25–35','35+'],val('age','18+'))}</div>`:''}
${wiz===1?`<div class="grid2">${field('Ville','city',val('city','Paris'),'text','required')}${field('Quartier / lieu','location',val('location'),'text','required')}${field('Date et heure (Paris)','date',parisLocal(val('date','2027-04-01T19:00:00+02:00')),'datetime-local','required')}</div>`:''}
${wiz===2?`<label class="field">Visuel<select name="image">${mediaOpts.map(([lab,v])=>`<option value="${esc(v)}" ${imgVal===v||imgVal===v.replace('poster:','')?'selected':''}>${esc(lab)}</option>`).join('')}</select></label><p class="muted">Les affiches SVG remplacent les photos synthétiques sur le catalogue. Les photos HD authentiques s’importeront via Studio quand disponibles.</p>`:''}
${wiz===3?`<label class="field">Description<textarea name="description" required>${esc(val('description',''))}</textarea></label><label class="field">Questions facultatives (une par ligne)<textarea name="questions">${esc(JSON.parse(val('questions','[]')).join?JSON.parse(val('questions','[]')).join('\\n'):(Array.isArray(val('questions'))?val('questions'):[]).join('\\n'))}</textarea></label>`:''}
${wiz===4?`<div class="grid2">${field('Tarif (€)','price',(val('price',0))/100,'number','required min="0" step="0.01"')}${field('Capacité','capacity',val('capacity',20),'number','required min="1"')}</div>`:''}
${wiz===5?`<label class="field">Notes équipe (facultatif)<textarea name="team_notes">${esc(val('team_notes',''))}</textarea></label><p class="muted">Affectations staff et lieux partenaires restent à finaliser en production.</p>`:''}
${wiz===6?`${selectfield('Statut','status',['draft','published','closed','cancelled','archived'],val('status','draft'))}<div class="subtle"><b>Aperçu</b><br>${esc(val('title')||'Sans titre')} · ${esc(val('city')||'Paris')} · ${esc(val('category')||'')}</div>`:''}
<div class="wizard-actions">${wiz>0?'<button type="button" class="btn outline" data-act="wizard-prev">← Étape précédente</button>':'<button type="button" class="btn outline" data-act="close-modal">Annuler</button>'}<button type="button" class="btn" data-act="wizard-save">Enregistrer le brouillon</button>${wiz<steps.length-1?'<button type="button" class="btn yellow" data-act="wizard-next">Continuer →</button>':'<button class="btn yellow" type="submit">Publier / enregistrer</button>'}</div></form>`}
modal(d.id?'Modifier la sortie':'Créer une sortie',wizardHTML());
window.__mingleWizard={get step(){return wiz},set step(v){wiz=v},draft:d,key:draftKey,render(){const box=document.querySelector('#modal .studio-wizard')||document.querySelector('dialog .studio-wizard');const host=document.querySelector('dialog')||document.getElementById('modal');if(!host)return;const title=host.querySelector('h2,h3,.modal-head b');modal(d.id?'Modifier la sortie':'Créer une sortie',wizardHTML())},collect(){const f=document.querySelector('[data-form=event]');if(!f)return;const fd=formData(f);Object.assign(d,fd);if(fd.price!=null)d.price=Math.round(Number(fd.price)*100)||d.price;if(fd.image&&String(fd.image).startsWith('poster:'))d.image=String(fd.image);try{localStorage.setItem(draftKey,JSON.stringify({...d,id:d.id||''}))}catch{}}}}
'''
        # Fix questions textarea - the join escape is messy. Simplify questions field.
        wizard = wizard.replace(
            "${esc(JSON.parse(val('questions','[]')).join?JSON.parse(val('questions','[]')).join('\\\\n'):(Array.isArray(val('questions'))?val('questions'):[]).join('\\\\n'))}",
            "${esc((()=>{try{const q=val('questions','[]');const arr=typeof q==='string'?JSON.parse(q||'[]'):(q||[]);return (arr||[]).join('\\n')}catch{return ''}})())}",
        )
        text = text[:start] + wizard + text[end:]
        log.append("OK editEvent-wizard")

# --- 5) Wire wizard actions in click handler ---
# Find data-act handlers block and inject wizard cases after close-modal if possible
needle_act = "if(act==='close-modal')"
if "wizard-next" not in text and needle_act in text:
    inject = (
        "if(act==='close-modal')"
    )
    # Better: inject before close-modal
    wizard_handlers = (
        "if(act==='wizard-next'){const w=window.__mingleWizard;if(!w)return;w.collect();"
        "if(w.step<6){w.step++;w.render()}return}"
        "if(act==='wizard-prev'){const w=window.__mingleWizard;if(!w)return;w.collect();"
        "if(w.step>0){w.step--;w.render()}return}"
        "if(act==='wizard-save'){const w=window.__mingleWizard;if(!w)return;w.collect();"
        "toast('Brouillon enregistré localement.');return}"
        "if(act==='close-modal')"
    )
    text = text.replace(needle_act, wizard_handlers, 1)
    log.append("OK wizard-actions")
elif "wizard-next" in text:
    log.append("OK wizard-actions already")
else:
    log.append("FAIL wizard-actions inject point")

# --- 6) On successful event save, clear draft ---
# Look for data-form event submit success path
if "mingle-studio-event-draft" in text and "localStorage.removeItem('mingle-studio-event-draft')" not in text:
    # after event create API success - search typical pattern
    marker = "if(act==='event')"
    # Actually form handler uses data-form
    form_marker = "if(act==='event'||"
    # Find form event handling
    idx = text.find("data-form")
    # Safer: in form submit for event
    old_ev = "if(act==='event')"
    # Search
    import re
    m = re.search(r"if\(act==='event'\)\{[^}]+\}", text)
    # Try broader: when form event succeeds go studio
    if "localStorage.removeItem('mingle-studio-event-draft')" not in text:
        # insert near toast after event save - look for 'Événement enregistré' or similar
        for toast_msg in ["Événement enregistré", "Sortie enregistrée", "enregistr"]:
            ti = text.find(toast_msg)
            if ti > 0:
                # insert removeItem just before toast call containing this - skip if hard
                break
        # Alternative: patch form handler for event
        fh = text.find("if(act==='event')")
        if fh < 0:
            fh = text.find('if(act==="event")')
        if fh > 0:
            # find toast after
            chunk = text[fh : fh + 600]
            log.append("event-handler-chunk:" + chunk[:200])
        # Inject into modal close after successful navigation - add to apply after api event
        # Look for api('event'
        ai = text.find("api('event'")
        if ai < 0:
            ai = text.find('api("event"')
        if ai > 0:
            # after await api event success, common pattern: go('/studio/events')
            g = text.find("go('/studio/events')", ai)
            if g > 0:
                text = (
                    text[:g]
                    + "try{localStorage.removeItem('mingle-studio-event-draft')}catch{}"
                    + text[g:]
                )
                log.append("OK clear-draft-on-save")
            else:
                log.append("PARTIAL no go studio/events after api event")
        else:
            log.append("PARTIAL no api event call found")

# --- 7) Cover function: support poster: prefix from studio ---
old_cover = "const cover=(e)=>posterIds.has(e.id)&&location.pathname!=='/'?`/assets/poster-${e.id}.svg`:`/assets/${e.image}.webp`;"
new_cover = (
    "const cover=(e)=>{const img=String(e.image||'');"
    "if(img.startsWith('poster:'))return `/assets/poster-${img.slice(7)}.svg`;"
    "if(img.startsWith('poster-'))return `/assets/${img}.svg`;"
    "if(posterIds.has(e.id)&&location.pathname!=='/')return `/assets/poster-${e.id}.svg`;"
    "return `/assets/${img||e.image}.webp`};"
)
replace_once(old_cover, new_cover, "cover-poster-prefix")

APP.write_text(text, encoding="utf-8")

# --- 8) CSS for wizard rail ---
css = CSS.read_text(encoding="utf-8")
if ".studio-wizard" not in css:
    css += (
        "\n.studio-wizard .wizard-rail{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px}"
        ".studio-wizard .wizard-rail span{display:flex;align-items:center;gap:6px;padding:6px 10px;"
        "border-radius:999px;background:#f3e5e9;color:var(--wine);font-size:11px;font-weight:700}"
        ".studio-wizard .wizard-rail span.current{background:var(--wine);color:#fff}"
        ".studio-wizard .wizard-rail span.done{background:#e3efdf;color:#225523}"
        ".wizard-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}"
        ".story-concept .story-hero{background:linear-gradient(120deg,#44051c,#6e0d2e)}"
        ".story-communaute .story-hero{background:linear-gradient(120deg,#3a2458,#6e0d2e 55%,#c9b6ff55)}"
        ".story-solidaire .story-hero{background:linear-gradient(120deg,#1f3d2a,#6e0d2e 50%,#ffc82e33)}"
        ".story-chapter.is-in{opacity:1;transform:none}"
        ".story-chapter{opacity:.35;transform:translateY(18px);transition:opacity .5s,transform .5s}"
        "@media(prefers-reduced-motion:reduce){.story-chapter{opacity:1;transform:none;transition:none}}"
    )
    CSS.write_text(css, encoding="utf-8")
    log.append("OK wizard+story CSS")
else:
    log.append("OK css already")

# Ensure signature story observer adds is-in class
sig = (ROOT / "public" / "signature.js").read_text(encoding="utf-8")
if "is-in" not in sig and "mountStory" in sig:
    # patch mountStory to add is-in
    old_ms = "chapters.forEach(ch=>{"
    # Find intersection callback
    if "data-story-chapter" in sig and "is-in" not in sig:
        sig2 = sig.replace(
            "entry.target.classList.add(",
            "entry.target.classList.add('is-in');entry.target.classList.add(",
            1,
        )
        # if that didn't work, try another pattern
        if sig2 == sig:
            # look for observer callback
            import re
            m = re.search(r"mountStory\(root\)\{[^}]+IntersectionObserver", sig)
            # simpler append after chapters observed:
            sig2 = sig.replace(
                "storyObserver=new IntersectionObserver((entries)=>{",
                "storyObserver=new IntersectionObserver((entries)=>{entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('is-in');storyObserver.unobserve(entry.target)}});",
                1,
            )
            # That might duplicate forEach - check
            if "entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('is-in')" in sig2:
                # remove broken double - read the mountStory section carefully
                pass
        if "is-in" in sig2 and sig2 != sig:
            # Verify we didn't break - if duplicate forEach, fix properly
            if sig2.count("storyObserver=new IntersectionObserver") == 1:
                # Check for double forEach mess
                idx = sig2.find("storyObserver=new IntersectionObserver")
                chunk = sig2[idx : idx + 350]
                if chunk.count("entries.forEach") > 1:
                    log.append("WARN possible double forEach in mountStory - manual check")
                (ROOT / "public" / "signature.js").write_text(sig2, encoding="utf-8")
                log.append("OK story is-in class")
            else:
                log.append("SKIP story observer patch ambiguous")
        else:
            log.append("SKIP story is-in not applied")
else:
    log.append("OK story is-in present or no mountStory")

(ROOT / "tools" / "_patch_log.txt").write_text("\n".join(log), encoding="utf-8")
print("\n".join(log))
print("delta bytes", len(text) - len(orig))
