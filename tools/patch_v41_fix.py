"""Fix wizard handlers, event submit merge, story motion progressive enhancement."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "public" / "app.js"
SIG = ROOT / "public" / "signature.js"
CSS = ROOT / "public" / "signature.css"
log = []

app = APP.read_text(encoding="utf-8")

# 1) Inject wizard click handlers before close-modal (exact act handler, not HTML)
needle = "if(act==='close-modal'){$('#modal').close();return}"
handlers = (
    "if(act==='wizard-next'){const w=window.__mingleWizard;if(!w)return;"
    "w.collect();if(w.step<6){w.step++;w.render()}return}"
    "if(act==='wizard-prev'){const w=window.__mingleWizard;if(!w)return;"
    "w.collect();if(w.step>0){w.step--;w.render()}return}"
    "if(act==='wizard-save'){const w=window.__mingleWizard;if(!w)return;"
    "w.collect();toast('Brouillon enregistré localement.');return}"
    + needle
)
if "if(act==='wizard-next')" not in app:
    if needle not in app:
        log.append("FAIL close-modal needle")
    else:
        app = app.replace(needle, handlers, 1)
        log.append("OK wizard handlers")
else:
    log.append("OK handlers already")

# 2) Event submit: merge wizard draft so multi-step fields are complete
old_ev = (
    "if(act==='event'){await api('studio/event',{...d,id,date:parisISO(d.date),"
    "price:Math.round(Number(d.price)*100),capacity:Number(d.capacity),"
    "questions:JSON.stringify(d.questions.split('\\n').map(x=>x.trim()).filter(Boolean))});"
    "$('#modal').close();toast('Expérience enregistrée.');await render();return}"
)
new_ev = (
    "if(act==='event'){const w=window.__mingleWizard;if(w){w.collect();Object.assign(d,w.draft);"
    "if(w.draft.price!=null&&Number(w.draft.price)>100)d.price=(Number(w.draft.price)/100)}"
    "const qraw=d.questions;const qlist=Array.isArray(qraw)?qraw:String(qraw||'').split('\\n');"
    "await api('studio/event',{...d,...(w?w.draft:{}),id,date:parisISO(d.date||w?.draft?.date),"
    "price:Math.round(Number(d.price||w?.draft?.price||0)*(Number(d.price||0)<200?100:1))?Math.round(Number(d.price)*(Number(d.price)<500?100:1)):Math.round(Number(d.price||0)),"
    "capacity:Number(d.capacity||w?.draft?.capacity||20),"
    "questions:JSON.stringify(qlist.map(x=>String(x).trim()).filter(Boolean),"
    "image:d.image||w?.draft?.image});"
    "try{localStorage.removeItem('mingle-studio-event-draft')}catch{}"
    "window.__mingleWizard=null;$('#modal').close();toast('Expérience enregistrée.');await render();return}"
)

# The price logic above is messy. Simplify:
new_ev = (
    "if(act==='event'){const w=window.__mingleWizard;if(w){w.collect();Object.assign(d,w.draft)}"
    "const priceEuro=Number(d.price);const priceCents=priceEuro>=0&&priceEuro<5000?Math.round(priceEuro*100):Math.round(priceEuro);"
    "const qraw=d.questions;const qlist=Array.isArray(qraw)?qraw:String(qraw??'').split('\\n');"
    "await api('studio/event',{...d,id,date:parisISO(d.date),price:priceCents,"
    "capacity:Number(d.capacity||20),"
    "questions:JSON.stringify(qlist.map(x=>String(x).trim()).filter(Boolean)),"
    "image:d.image});"
    "try{localStorage.removeItem('mingle-studio-event-draft')}catch{}"
    "window.__mingleWizard=null;$('#modal').close();toast('Expérience enregistrée.');await render();return}"
)

if old_ev not in app:
    # try to find loosely
    idx = app.find("if(act==='event'){await api('studio/event'")
    if idx < 0:
        log.append("FAIL event submit not found")
    else:
        end = app.find("return}", idx) + len("return}")
        app = app[:idx] + new_ev + app[end:]
        log.append("OK event submit merge (slice)")
else:
    app = app.replace(old_ev, new_ev, 1)
    log.append("OK event submit merge")

# 3) Fix wizard render: modal() rebuilds but collect must map price correctly
# Ensure collect stores euro price from form fields as euro string for re-display
# Also fix questions: when navigating steps, store questions as string in d
old_collect = (
    "collect(){const f=document.querySelector('[data-form=event]');if(!f)return;"
    "const fd=formData(f);Object.assign(d,fd);"
    "if(fd.price!=null)d.price=Math.round(Number(fd.price)*100)||d.price;"
    "if(fd.image&&String(fd.image).startsWith('poster:'))d.image=String(fd.image);"
    "try{localStorage.setItem(draftKey,JSON.stringify({...d,id:d.id||''))}catch{}}"
)
# Price in API is cents, but field shows euros. Keep dual: d.price as euros while editing in wizard,
# convert only on submit. Existing editEvent passed (d.price||0)/100 to field meaning storage is cents.
# So collect should convert euros->cents when price field present.
new_collect = (
    "collect(){const f=document.querySelector('[data-form=event]');if(!f)return;"
    "const fd=formData(f);Object.assign(d,fd);"
    "if(fd.price!=null&&fd.price!=='')d.price=Math.round(Number(fd.price)*100);"
    "if(fd.capacity!=null&&fd.capacity!=='')d.capacity=Number(fd.capacity);"
    "if(fd.image)d.image=String(fd.image);"
    "if(fd.questions!=null)d.questions=fd.questions;"
    "try{localStorage.setItem(draftKey,JSON.stringify({...d,id:d.id||''}))}catch{}}"
)
if old_collect in app:
    app = app.replace(old_collect, new_collect, 1)
    log.append("OK collect price cents")
else:
    log.append("FAIL collect pattern")

# Fix submit price: d.price already cents after collect
new_ev2 = (
    "if(act==='event'){const w=window.__mingleWizard;if(w){w.collect();Object.assign(d,w.draft)}"
    "const priceCents=Math.round(Number(d.price)||0);"
    "const qraw=d.questions;const qlist=Array.isArray(qraw)?qraw:String(qraw??'').split('\\n');"
    "await api('studio/event',{...d,id,date:parisISO(d.date),price:priceCents,"
    "capacity:Number(d.capacity||20),"
    "questions:JSON.stringify(qlist.map(x=>String(x).trim()).filter(Boolean)),"
    "image:d.image});"
    "try{localStorage.removeItem('mingle-studio-event-draft')}catch{}"
    "window.__mingleWizard=null;$('#modal').close();toast('Expérience enregistrée.');await render();return}"
)
# Replace whatever we just wrote
idx = app.find("if(act==='event'){const w=window.__mingleWizard")
if idx >= 0:
    end = app.find("return}", idx) + len("return}")
    app = app[:idx] + new_ev2 + app[end:]
    log.append("OK event submit cents")
else:
    log.append("FAIL re-patch event")

# Fix wizardHTML price field: still (val('price',0))/100 — good for cents storage
# Fix date field: use parisLocal — need to ensure date stored as ISO when collecting from datetime-local
# Add date convert in collect if datetime-local present
if "if(fd.date&&!String(fd.date).includes('+')&&!String(fd.date).includes('Z'))" not in app:
    app = app.replace(
        "if(fd.capacity!=null&&fd.capacity!=='')d.capacity=Number(fd.capacity);",
        "if(fd.capacity!=null&&fd.capacity!=='')d.capacity=Number(fd.capacity);"
        "if(fd.date){try{d.date=parisISO(fd.date)}catch{d.date=fd.date}}",
        1,
    )
    log.append("OK collect date ISO")

APP.write_text(app, encoding="utf-8")

# 4) signature.js: add is-in + story-enhanced
sig = SIG.read_text(encoding="utf-8")
old_ms = (
    "let storyObserver;function mountStory(root){storyObserver?.disconnect();"
    "const chapters=[...root.querySelectorAll('[data-story-chapter]')];"
    "if(reduced()||!('IntersectionObserver'in window))return;"
    "storyObserver=new IntersectionObserver(entries=>entries.forEach(entry=>{"
    "if(!entry.isIntersecting)return;const chapter=entry.target;"
    "chapter.classList.add('story-seen');playTheme(chapter.querySelector('[data-theme]'));"
    "storyObserver.unobserve(chapter)}),{threshold:.28});"
    "chapters.forEach(c=>storyObserver.observe(c));}"
)
new_ms = (
    "let storyObserver;function mountStory(root){storyObserver?.disconnect();"
    "const chapters=[...root.querySelectorAll('[data-story-chapter]')];"
    "if(!chapters.length)return;"
    "if(reduced()||!('IntersectionObserver'in window)){"
    "chapters.forEach(c=>c.classList.add('story-seen','is-in'));return}"
    "root.classList.add('story-enhanced');"
    "storyObserver=new IntersectionObserver(entries=>entries.forEach(entry=>{"
    "if(!entry.isIntersecting)return;const chapter=entry.target;"
    "chapter.classList.add('story-seen','is-in');"
    "playTheme(chapter.querySelector('[data-theme]'));"
    "storyObserver.unobserve(chapter)}),{threshold:.28});"
    "chapters.forEach(c=>storyObserver.observe(c));}"
)
if old_ms in sig:
    sig = sig.replace(old_ms, new_ms, 1)
    SIG.write_text(sig, encoding="utf-8")
    log.append("OK mountStory is-in")
else:
    log.append("FAIL mountStory pattern")

# 5) CSS: progressive enhancement only (readable without JS)
css = CSS.read_text(encoding="utf-8")
# Replace the aggressive opacity rules we may have added
bad = (
    ".story-chapter.is-in{opacity:1;transform:none}"
    ".story-chapter{opacity:.35;transform:translateY(18px);transition:opacity .5s,transform .5s}"
    "@media(prefers-reduced-motion:reduce){.story-chapter{opacity:1;transform:none;transition:none}}"
)
good = (
    ".story-enhanced .story-chapter{opacity:.4;transform:translateY(16px);"
    "transition:opacity .55s ease,transform .55s ease}"
    ".story-enhanced .story-chapter.is-in,.story-enhanced .story-chapter.story-seen,"
    ".story-enhanced .story-chapter:nth-child(1){opacity:1;transform:none}"
    "@media(prefers-reduced-motion:reduce){.story-enhanced .story-chapter{opacity:1;transform:none;transition:none}}"
    ".editorial-story .story-chapter+.story-chapter{margin-top:clamp(2rem,5vw,3.5rem)}"
    ".editorial-story .story-visual{transition:transform .7s ease,opacity .7s ease}"
    ".story-enhanced .story-chapter:not(.is-in) .story-visual{opacity:.7;transform:scale(.98)}"
)
if bad in css:
    css = css.replace(bad, good, 1)
    log.append("OK css progressive")
elif ".story-enhanced .story-chapter" not in css:
    # remove partial bad if present
    css = css.replace(
        ".story-chapter.is-in{opacity:1;transform:none}"
        ".story-chapter{opacity:.35;transform:translateY(18px);transition:opacity .5s,transform .5s}"
        "@media(prefers-reduced-motion:reduce){.story-chapter{opacity:1;transform:none;transition:none}}",
        good,
        1,
    )
    if ".story-enhanced .story-chapter" not in css:
        css += "\n" + good
    log.append("OK css append progressive")
else:
    log.append("OK css already progressive")

CSS.write_text(css, encoding="utf-8")
(ROOT / "tools" / "_fix_log.txt").write_text("\n".join(log), encoding="utf-8")
print("\n".join(log))
