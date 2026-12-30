# Builds the Torah-lessons pages (site/shiurim/, site/holon/shiurim/) and the lesson field-update form (site/shiur-update/).
# Seed data: shiurim-batyam.json (+ shiurim-holon.json if present). Approved field updates are merged live from the worker (/fu/shiurim).
# Run from the files folder: python prayer-design/build-shiurim-page.py
import re, json, pathlib, html, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from citynav import city, wk
S = pathlib.Path('site')
W = 'https://tefilot-counter.tefilot-batyam.workers.dev'

def syns(f):
    h = (S / f).read_text(encoding='utf-8')
    out = {}
    for st, num, n in re.findall(r'<li [^>]*data-st="([^"]*)"[^>]*data-num="([^"]*)"[^>]*>\s*<div class="n">(.*?)</div>', h):
        n = html.unescape(re.sub(r'<[^>]+>', '', n)).strip()
        out[n] = (html.unescape(st) + ('' if num in ('', '0') else ' ' + num)).strip()
    return out
SYN = {'batyam': syns('batei-knesset/index.html'), 'holon': syns('holon/batei-knesset/index.html')}
def seed(c):
    f = pathlib.Path(f'shiurim-{c}.json')
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else []

NAVCSS = '.nav{display:flex;gap:8px;justify-content:center;padding:8px;background:#0b1f4d;flex-wrap:wrap}.nav a{color:#fde68a;text-decoration:none;font-weight:800;padding:4px 14px;border-radius:20px;border:1px solid #fde68a55}.nav a.on{background:#f6c945;color:#0b1f4d}'
PAGE = r'''<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>שיעורי תורה – __CN__</title><meta property="og:title" content="שיעורי תורה בבתי הכנסת – __CN__"><meta property="og:description" content="שיעורי תורה, כוללים ודרשות בבתי הכנסת ב__CN__ – בימי החול ובשבת. מתעדכן מהשטח."><meta http-equiv="cache-control" content="no-cache">
<style>*{box-sizing:border-box}body{font-family:system-ui,"Segoe UI",Arial,sans-serif;background:#eef2f7;color:#0b1f4d;margin:0;font-size:17px;line-height:1.5}__NAVCSS__
main{max-width:760px;margin:auto;padding:12px}.hd{background:linear-gradient(135deg,#0b1f4d,#1e3a8a);color:#fff;border-radius:16px;padding:16px;text-align:center}.hd h1{margin:0;font-size:26px;color:#fde68a}.hd p{margin:4px 0 0;font-size:15px}
.fl{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0 8px}.fl button{font:inherit;font-weight:800;border:0;border-radius:20px;padding:6px 13px;background:#fff;color:#0b1f4d;cursor:pointer;box-shadow:0 1px 3px rgba(0,0,0,.12)}.fl button.on{background:#0b1f4d;color:#fde68a}
#q{width:100%;font:inherit;padding:9px 12px;border:1px solid #9fb3c8;border-radius:12px}
h2{margin:16px 4px 6px;font-size:20px;color:#1e3a8a}ul{list-style:none;margin:0;padding:0}
li{background:#fff;border-radius:12px;padding:9px 12px;margin-bottom:7px;display:flex;gap:10px;align-items:flex-start;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.t.tl{font-size:13px;direction:rtl;max-width:72px;line-height:1.3}.t{flex:none;min-width:58px;font-weight:800;color:#b3540f;direction:ltr;text-align:center;font-size:16px}.ti{font-weight:800}.mt{font-size:14.5px;color:#3c5266}.nt{font-size:14px;color:#6b4e00}
.bd{display:inline-block;font-size:12px;font-weight:800;background:#d9f2e2;color:#0a7d32;border-radius:10px;padding:0 7px;margin-right:4px}
li .ed{margin-right:auto;flex:none;text-decoration:none;font-size:13px;font-weight:700;color:#1e3a8a;border:1px solid #9ec5f0;border-radius:14px;padding:2px 8px;white-space:nowrap}
.add{display:block;text-align:center;margin:16px 0;background:#0b1f4d;color:#fde68a;font-weight:800;font-size:18px;padding:12px;border-radius:14px;text-decoration:none}
.emp{text-align:center;background:#fff;border-radius:14px;padding:20px;color:#3c5266}.hint{font-size:14px;color:#3c5266;text-align:center}</style></head><body>
<div class="nav">__NAV__</div>
<main>
<div class="hd"><h1>📚 שיעורי תורה</h1><p>שיעורים, כוללים ודרשות בבתי הכנסת ב__CN__ – בימי החול ובשבת</p></div>
<div class="fl" id="fl"></div>
<input id="q" type="search" placeholder="🔍 חיפוש לפי בית כנסת, נושא או רב">
<div id="l"></div>
<a class="add" href="../__UP__shiur-update/?c=__C__">➕ מכירים שיעור? הוסיפו / עדכנו שיעור</a>
<p class="hint">הזמנים לפי עדכוני בתי הכנסת. שיעורי שבת עשויים להשתנות משבוע לשבוע – כדאי לוודא בבית הכנסת.</p>
</main>
<script>
const W='__W__',C='__C__',SEED=__SEED__,SA=__SYN__,G=['ימי חול','ליל שבת','שבת','מוצאי שבת'],$=id=>document.getElementById(id);
const esc=s=>(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
let F=new URLSearchParams(location.hash.slice(1)).get('d')||'',L=SEED.slice();
const grp=d=>G.find(g=>(d||'').startsWith(g))||'אחר',tm=t=>{const m=(t||'').match(/(\d{1,2}):(\d{2})/);return m?+m[1]*60+ +m[2]:9999};
const addr=n=>SA[n]||SA[Object.keys(SA).find(k=>n.startsWith(k)||k.startsWith(n))]||'';
const same=(a,b)=>a.syn&&b.syn&&(a.syn.startsWith(b.syn)||b.syn.startsWith(a.syn))&&grp(a.days)==grp(b.days)&&(b.time?a.time==b.time:a.title==b.title);
function draw(){const q=$('q').value.trim(),its=L.filter(x=>(!F||grp(x.days)==F)&&(!q||[x.syn,x.title,x.rabbi,x.note].join(' ').includes(q)));
 $('fl').innerHTML=[['','הכל']].concat(G.map(g=>[g,g])).map(([k,l])=>'<button data-d="'+k+'" class="'+(k==F?'on':'')+'">'+l+' ('+L.filter(x=>!k||grp(x.days)==k).length+')</button>').join('');
 $('fl').querySelectorAll('button').forEach(b=>b.onclick=()=>{F=b.dataset.d;history.replaceState(null,'',F?'#d='+F:location.pathname);draw()});
 if(!its.length){$('l').innerHTML='<div class="emp">'+(L.length?'לא נמצאו שיעורים מתאימים':'עדיין אין שיעורים ברשימה של העיר – עזרו לנו להתחיל! 🙏')+'</div>';return}
 $('l').innerHTML=G.concat(['אחר']).map(g=>{const a=its.filter(x=>grp(x.days)==g).sort((x,y)=>tm(x.time)-tm(y.time));if(!a.length)return '';
  return '<h2>'+({'ימי חול':'🗓️','ליל שבת':'🕯️','שבת':'📖','מוצאי שבת':'🌙'}[g]||'📚')+' '+g+'</h2><ul>'+a.map(x=>{const ad=addr(x.syn),
   u='../__UP__shiur-update/?c='+C+'&op=fix&s='+encodeURIComponent(x.syn)+'&t='+encodeURIComponent(x.title)+'&r='+encodeURIComponent(x.rabbi||'')+'&d='+encodeURIComponent(x.days)+'&h='+encodeURIComponent(x.time||'')+'&n='+encodeURIComponent(x.note||'');
   return '<li><span class="t'+(/[א-ת]/.test(x.time||'')?' tl':'')+'">'+esc(x.time||'—')+'</span><div><div class="ti">'+esc(x.title)+(x.live?'<span class="bd">עודכן</span>':'')+'</div><div class="mt">'+(x.rabbi?'👤 '+esc(x.rabbi)+' · ':'')+'🕍 '+esc(x.syn)+(ad?' – '+esc(ad):'')+(x.days!=g?' · '+esc(x.days):'')+'</div>'+(x.note?'<div class="nt">'+esc(x.note)+'</div>':'')+'</div><a class="ed" href="'+u+'">✏️ עדכון</a></li>'}).join('')+'</ul>'}).join('')}
$('q').oninput=draw;draw();
fetch(W+'/fu/shiurim?city='+C).then(r=>r.json()).then(a=>{for(const x of a){if(x.op=='cancel')L=L.filter(s=>!same(s,x));else{L=L.filter(s=>!same(s,x));L.push({...x,live:1})}}draw()}).catch(()=>{});
</script></body></html>'''

FORM = r'''<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>עדכון שיעור תורה</title><meta property="og:title" content="עדכון שיעור תורה"><meta property="og:description" content="הוספת שיעור תורה, שינוי שעה או ביטול – העדכון יגיע למנהל העיר לאישור">
<link rel="icon" href="../icons/batyam-192.png"><style>__CSS__</style></head><body>
<div class="top"><a id="back" href="../shiurim/">→ חזרה לשיעורים</a><span>📚 עדכון שיעור תורה</span></div>
<main>
<h1>📚 עדכון שיעור תורה</h1>
<div class="sub">שיעור חדש, שינוי בשעה או בנושא, או שיעור שהתבטל? מלאו כאן – העדכון יגיע למנהל העיר לאישור ויופיע בדף השיעורים.</div>
<div class="box"><label for="city">עיר</label><select id="city"><option value="batyam">בת ים</option><option value="holon">חולון</option></select></div>
<div class="box"><h2>סוג העדכון</h2><div class="tabs"><button data-k="new" class="on">➕ שיעור חדש</button><button data-k="fix">✏️ שינוי בשיעור</button><button data-k="closed">🚫 השיעור בוטל</button></div>
<div id="old" class="hint" hidden style="margin-top:8px"></div></div>
<div class="box"><label for="syn">בית הכנסת</label><input type="text" id="syn" list="synl" placeholder="התחילו להקליד שם או רחוב"><datalist id="synl"></datalist>
<label for="ti">נושא השיעור</label><input type="text" id="ti" placeholder="לדוגמה: דף היומי, הלכה, פרשת השבוע">
<label for="rb">מעביר השיעור <span class="hint">(לא חובה)</span></label><input type="text" id="rb" placeholder="לדוגמה: הרב כהן">
<label for="dy">מתי?</label><select id="dy"><option>ימי חול</option><option>ליל שבת</option><option>שבת</option><option>מוצאי שבת</option></select>
<label for="dd">ימים מסוימים <span class="hint">(לא חובה)</span></label><input type="text" id="dd" placeholder="לדוגמה: א׳, ג׳, ה׳">
<label for="hr">שעה</label><input type="text" id="hr" inputmode="numeric" placeholder="לדוגמה: 20:00 או 19:15–20:45" dir="ltr" style="text-align:right">
<label for="nt">הערות <span class="hint">(לא חובה)</span></label><input type="text" id="nt" placeholder="לדוגמה: אחרי ערבית, לנשים, בעזרת נשים"></div>
<div class="box"><h2>פרטים ליצירת קשר <span class="hint">(לא חובה)</span></h2><label for="nm">שם</label><input type="text" id="nm" autocomplete="name"><label for="ct">טלפון</label><input type="tel" id="ct" dir="ltr" autocomplete="tel"><div class="hint">ישמש רק את מנהל העיר, אם יצטרך לברר פרט בעדכון.</div></div>
<button class="pri big" id="send">📤 שליחת העדכון</button><div id="st" style="margin-top:10px;text-align:center"></div>
</main>
<script>
const W='__W__',SYN=__SYN__,$=id=>document.getElementById(id),qs=new URLSearchParams(location.search),city=$('city'),NL=String.fromCharCode(10);
city.value=qs.get('c')=='holon'||(!qs.get('c')&&localStorage.getItem('fu_city')=='holon')?'holon':'batyam';
let kind='new';const O={t:qs.get('t')||'',r:qs.get('r')||'',d:qs.get('d')||'',h:qs.get('h')||'',n:qs.get('n')||''};
function upd(){$('synl').innerHTML=Object.entries(SYN[city.value]).map(([n,a])=>'<option value="'+n+'">'+a+'</option>').join('');$('back').href=city.value=='holon'?'../holon/shiurim/':'../shiurim/'}
function mode(){document.querySelectorAll('.tabs button').forEach(x=>x.classList.toggle('on',x.dataset.k==kind));
 $('old').hidden=!(kind!='new'&&O.t);$('old').textContent='השיעור כפי שמופיע היום: '+[O.t,O.r,O.d,O.h].filter(Boolean).join(' · ');$('send').textContent=kind=='closed'?'📤 שליחת דיווח על ביטול':'📤 שליחת העדכון'}
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{kind=b.dataset.k;mode()});
city.onchange=()=>{localStorage.setItem('fu_city',city.value);upd()};
if(qs.get('s'))$('syn').value=qs.get('s');
if(O.t){$('ti').value=O.t;$('rb').value=O.r;$('hr').value=O.h;$('nt').value=O.n;const g=['ימי חול','ליל שבת','שבת','מוצאי שבת'].find(g=>O.d.startsWith(g));if(g){$('dy').value=g;$('dd').value=O.d.slice(g.length).replace(/^[ (]+|[)]$/g,'')}}
if(qs.get('op')=='fix')kind='fix';upd();mode();
$('send').onclick=async()=>{const syn=$('syn').value.trim(),ti=$('ti').value.trim(),hr=$('hr').value.trim(),days=$('dy').value+($('dd').value.trim()?' ('+$('dd').value.trim()+')':'');
 const er=(m,f)=>{$('st').className='err';$('st').textContent=m;if(f)$(f).focus()};
 if(!syn)return er('בחרו את בית הכנסת','syn');if(!ti)return er('כתבו את נושא השיעור','ti');if(kind!='closed'&&!hr)return er('כתבו את שעת השיעור','hr');
 const T={new:'📚 שיעור חדש',fix:'✏️ שינוי בשיעור',closed:'🚫 השיעור בוטל'}[kind];
 const text=[T,'נושא: '+ti,$('rb').value.trim()&&'מעביר: '+$('rb').value.trim(),'מתי: '+days,hr&&'שעה: '+hr,$('nt').value.trim()&&'הערה: '+$('nt').value.trim(),
  kind!='new'&&O.t&&'לפני השינוי: '+[O.t,O.d,O.h].join(' | ')].filter(Boolean).join(NL);
 $('send').disabled=true;$('st').className='hint';$('st').textContent='⏳ שולח…';
 try{const r=await fetch(W+'/fu/submit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({kind:'shiur',city:city.value,text,syn,auto:false,name:$('nm').value,contact:$('ct').value})});
  const j=await r.json();if(!j.ok)throw new Error(j.error||r.status);
  document.querySelector('main').innerHTML='<div class="box" style="text-align:center;margin-top:30px"><div style="font-size:48px">🙏</div><h1>תודה רבה!</h1><p>העדכון התקבל ויועבר לאישור מנהל '+(city.value=='holon'?'חולון':'בת ים')+'. אחרי האישור הוא יופיע בדף השיעורים.</p><p><a href="./?c='+city.value+'">עדכון נוסף</a> · <a href="'+$('back').href+'">חזרה לשיעורים</a></p></div>'}
 catch(e){$('send').disabled=false;er('השליחה נכשלה ('+e.message+') – נסו שוב')}};
</script></body></html>'''

src = (pathlib.Path(__file__).parent / 'build-update-page.py').read_text(encoding='utf-8')
CSS = re.search(r"CSS = '''(.*?)'''", src, re.S).group(1)

for c, cn, up, out in [('batyam', 'בת ים', '', S / 'shiurim'), ('holon', 'חולון', '../', S / 'holon' / 'shiurim')]:
    if c == 'batyam':
        nav = city(cn, './', '../holon/shiurim/') + wk(None, '../', '../shabbat/') + '<a href="../batei-knesset/">🕍 בתי כנסת</a><a href="../minyan/">🔎 מצא מניין</a>'
    else:
        nav = city(cn, '../../shiurim/', './') + '<a href="../">🗓️ ימי החול</a><a href="../batei-knesset/">🕍 בתי כנסת</a><a href="../minyan/">🔎 מצא מניין</a>'
    out.mkdir(parents=True, exist_ok=True)
    p = PAGE.replace('__NAVCSS__', NAVCSS).replace('__NAV__', nav).replace('__CN__', cn).replace('__C__', c).replace('__UP__', up).replace('__W__', W)
    p = p.replace('__SEED__', json.dumps(seed(c), ensure_ascii=False)).replace('__SYN__', json.dumps(SYN[c], ensure_ascii=False))
    (out / 'index.html').write_text(p, encoding='utf-8')
(S / 'shiur-update').mkdir(exist_ok=True)
(S / 'shiur-update' / 'index.html').write_text(FORM.replace('__CSS__', CSS).replace('__W__', W).replace('__SYN__', json.dumps(SYN, ensure_ascii=False)), encoding='utf-8')
print('shiurim pages built ·', {c: len(seed(c)) for c in SYN})
