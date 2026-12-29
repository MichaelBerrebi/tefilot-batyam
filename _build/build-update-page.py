# Builds site/update/ (public field-update form) and site/manage/ (admin review) from the two synagogue directories.
# Run from the files folder (or from site/_build with a "site" junction): python prayer-design/build-update-page.py
import re, json, pathlib, html
S = pathlib.Path('site')
W = 'https://tefilot-counter.tefilot-batyam.workers.dev'

def syns(f):
    h = (S / f).read_text(encoding='utf-8')
    out = []
    for st, num, n in re.findall(r'<li [^>]*data-st="([^"]*)"[^>]*data-num="([^"]*)"[^>]*>\s*<div class="n">(.*?)</div>', h):
        n = html.unescape(re.sub(r'<[^>]+>', '', n)).strip()
        out.append([n, html.unescape(st), '' if num in ('', '0') else num])
    return out

DATA = {'batyam': syns('batei-knesset/index.html'), 'holon': syns('holon/batei-knesset/index.html')}

CSS = '''*{box-sizing:border-box}body{font-family:system-ui,"Segoe UI",Arial,sans-serif;background:#eef2f7;color:#0b1f4d;margin:0;font-size:17px;line-height:1.5}
.top{background:#0b1f4d;color:#fde68a;padding:10px 14px;display:flex;gap:10px;align-items:center;justify-content:space-between}.top a{color:#fde68a;font-weight:700;text-decoration:none}
main{max-width:640px;margin:auto;padding:14px}h1{font-size:23px;margin:6px 0 4px}.sub{color:#3c5266;font-size:15px;margin-bottom:12px}
.box{background:#fff;border-radius:14px;padding:14px;margin-bottom:12px;box-shadow:0 1px 4px rgba(0,0,0,.1)}.box h2{font-size:18px;margin:0 0 8px}
label{display:block;font-weight:700;margin:8px 0 4px}textarea,input[type=text],input[type=url],input[type=tel],input[type=password],select{width:100%;font:inherit;padding:9px 11px;border:1px solid #9fb3c8;border-radius:10px;background:#fff}
textarea{min-height:110px}.tabs{display:flex;gap:6px;flex-wrap:wrap}.tabs button{flex:1;min-width:90px}
button{font:inherit;font-weight:800;border:0;border-radius:22px;padding:9px 16px;cursor:pointer;background:#e3e8ef;color:#0b1f4d}button.on,button.pri{background:#0b1f4d;color:#fde68a}button:disabled{opacity:.5}
.hint{font-size:14px;color:#3c5266}.ok{color:#0a7d32;font-weight:700}.warn{color:#b3540f;font-weight:700}.err{color:#b00020;font-weight:700}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.chips button{padding:5px 12px;font-size:15px}
#prev{max-width:100%;max-height:260px;border-radius:10px;margin-top:8px;display:block}.big{width:100%;font-size:19px;padding:12px}
'''

UPDATE = '''<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>עדכון מהשטח – זמני תפילות</title><meta property="og:title" content="עדכון מהשטח – זמני תפילות"><meta property="og:description" content="שלחו עדכון על זמני מניין בבית הכנסת – טקסט, קישור או תמונה של המודעה">
<link rel="icon" href="../icons/batyam-192.png"><style>__CSS__</style></head><body>
<div class="top"><a id="back" href="../">→ חזרה לאתר</a><span>📣 עדכון מהשטח</span></div>
<main>
<h1>📣 שלחו עדכון על זמני תפילות</h1>
<div class="sub">ראיתם מודעה חדשה בבית הכנסת, מניין שהשתנה או בוטל? שלחו כאן – טקסט, קישור או צילום של המודעה. העדכון יגיע למנהל העיר לאישור ויתעדכן באתר.</div>
<div class="box"><label for="city">עיר</label><select id="city"><option value="batyam">בת ים</option><option value="holon">חולון</option></select></div>
<div class="box"><h2>מה רוצים לשלוח?</h2>
<div class="tabs"><button data-k="text" class="on">✍️ טקסט</button><button data-k="image">📷 תמונה</button><button data-k="link">🔗 קישור</button></div>
<div data-p="text"><label for="text">תוכן העדכון</label><textarea id="text" placeholder="לדוגמה: בבית הכנסת אוהל גד – שחרית בימי חול ב-6:00, מנחה 16:25"></textarea><div class="hint">אפשר גם להדביק כאן הודעה שהועברה בוואטסאפ.</div></div>
<div data-p="image" hidden><label for="img">צילום המודעה</label><input type="file" id="img" accept="image/*"><img id="prev" hidden alt=""><div id="ocrst" class="hint"></div>
<label for="itext">הסבר (לא חובה)</label><input type="text" id="itext" placeholder="לדוגמה: מודעה חדשה מלוח המודעות"></div>
<div data-p="link" hidden><label for="link">קישור</label><input type="url" id="link" dir="ltr" placeholder="https://"><div id="linkst" class="hint"></div>
<label for="ltext">הסבר (לא חובה)</label><input type="text" id="ltext"></div>
</div>
<div class="box"><h2>🕍 בית הכנסת</h2><div id="det" class="hint">בית הכנסת יזוהה אוטומטית לפי התוכן.</div><div class="chips" id="cands"></div>
<div id="pick" hidden><label for="syn">בחרו את בית הכנסת</label><input type="text" id="syn" list="synl" placeholder="התחילו להקליד שם או רחוב"><datalist id="synl"></datalist><div class="hint">לא ברשימה? כתבו את השם והכתובת.</div></div></div>
<div class="box"><h2>פרטים ליצירת קשר <span class="hint">(לא חובה)</span></h2><label for="nm">שם</label><input type="text" id="nm" autocomplete="name"><label for="ct">טלפון</label><input type="tel" id="ct" dir="ltr" autocomplete="tel"><div class="hint">ישמש רק את מנהל העיר, אם יצטרך לברר פרט בעדכון.</div></div>
<button class="pri big" id="send">📤 שליחת העדכון</button><div id="st" style="margin-top:10px;text-align:center"></div>
<p class="hint" style="text-align:center;margin-top:24px">תודה שאתם עוזרים לשמור על זמני התפילות מדויקים 🙏 · <a href="../manage/">כניסת מנהלים</a></p>
</main>
<script src="../update/fu.js"></script></body></html>'''

FUJS = r'''const W='__W__',SYN=__DATA__,$=id=>document.getElementById(id);
const city=$('city'),qs=new URLSearchParams(location.search);city.value=qs.get('c')=='holon'||(!qs.get('c')&&localStorage.getItem('fu_city')=='holon')?'holon':'batyam';
let kind='text',img=null,ocr='',linkTxt='',linkTitle='',chosen='',auto=false,OCR=null;
const nrm=s=>' '+(s||'').replace(/[\u0591-\u05C7]/g,'').replace(/["'״׳`’]/g,'').replace(/ביהכנ|בית הכנסת|בית כנסת|ביכ /g,' ').replace(/[^\u05d0-\u05ea0-9]+/g,' ').replace(/\s+/g,' ').trim()+' ';
function back(){$('back').href=city.value=='holon'?'../holon/':'../';}
function fillList(){$('synl').innerHTML=SYN[city.value].map(s=>'<option value="'+s[0]+(s[1]?' – '+s[1]+(s[2]?' '+s[2]:''):'')+'">').join('');}
function detect(){
 const t=nrm(kind=='text'?$('text').value:kind=='image'?ocr+' '+$('itext').value:linkTxt+' '+$('ltext').value);
 let c=[];for(const s of SYN[city.value]){const n=nrm(s[0]).trim();if(n.length<3)continue;
  const re=new RegExp(' [ובלמהש]{0,2}'+n.replace(/ /g,' ')+' ');let sc=re.test(t)?n.length+10:0;
  if(s[1]&&s[2]&&t.includes(nrm(s[1]).trim()+' '+s[2]+' '))sc+=8;if(sc&&kind=='link'&&re.test(nrm(linkTitle)))sc+=50;if(sc)c.push([sc,s]);}
 c.sort((a,b)=>b[0]-a[0]);if(c.length>1&&c[0][0]>=50&&c[1][0]<50)c=[c[0]];c=c.filter((x,i)=>!c.slice(0,i).some(y=>nrm(y[1][0]).includes(nrm(x[1][0]))));
 return c.map(x=>x[1]).slice(0,6);}
function label(s){return s[0]+(s[1]?' – '+s[1]+(s[2]?' '+s[2]:''):'');}
function show(){const has=kind=='text'?$('text').value.trim():kind=='image'?img:$('link').value.trim();
 const c=has?detect():[];$('cands').innerHTML='';
 if(!has){$('det').className='hint';$('det').textContent='בית הכנסת יזוהה אוטומטית לפי התוכן.';$('pick').hidden=true;return}
 if(chosen&&!auto){$('det').className='ok';$('det').textContent='✔ נבחר: '+chosen;$('pick').hidden=false;return}
 if(c.length==1){chosen=label(c[0]);auto=true;$('det').className='ok';$('det').textContent='✔ זוהה: '+chosen;$('pick').hidden=true;
  const b=document.createElement('button');b.textContent='לא נכון? שינוי';b.onclick=()=>{chosen='';auto=false;$('pick').hidden=false;$('syn').focus();$('det').className='warn';$('det').textContent='בחרו את בית הכנסת:';$('cands').innerHTML=''};$('cands').appendChild(b);return}
 chosen='';auto=false;$('pick').hidden=false;
 if(c.length>1){$('det').className='warn';$('det').textContent='נמצאו כמה בתי כנסת מתאימים – בחרו את הנכון:';
  c.forEach(s=>{const b=document.createElement('button');b.textContent=label(s);b.onclick=()=>{chosen=label(s);auto=true;$('syn').value=chosen;$('det').className='ok';$('det').textContent='✔ נבחר: '+chosen;$('cands').innerHTML=''};$('cands').appendChild(b)})}
 else{$('det').className='warn';$('det').textContent=kind=='image'&&OCR==='busy'?'⏳ קורא את הטקסט בתמונה…':'לא הצלחנו לזהות את בית הכנסת – אנא ציינו אותו:'}}
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{kind=b.dataset.k;document.querySelectorAll('.tabs button').forEach(x=>x.classList.toggle('on',x==b));document.querySelectorAll('[data-p]').forEach(p=>p.hidden=p.dataset.p!=kind);if(auto){chosen='';auto=false}show()});
city.onchange=()=>{localStorage.setItem('fu_city',city.value);back();fillList();chosen='';auto=false;show()};
$('syn').oninput=()=>{chosen=$('syn').value.trim();auto=false;if(chosen){$('det').className='ok';$('det').textContent='✔ נבחר: '+chosen;$('cands').innerHTML=''}};
let tm;['text','itext','ltext'].forEach(id=>$(id).oninput=()=>{clearTimeout(tm);tm=setTimeout(show,400)});
function loadScript(u){return new Promise((ok,no)=>{const s=document.createElement('script');s.src=u;s.onload=ok;s.onerror=no;document.head.appendChild(s)})}
async function shrink(f){const bm=await createImageBitmap(f);const k=Math.min(1,1400/Math.max(bm.width,bm.height)),c=document.createElement('canvas');c.width=Math.round(bm.width*k);c.height=Math.round(bm.height*k);c.getContext('2d').drawImage(bm,0,0,c.width,c.height);let q=.82,d;do{d=c.toDataURL('image/jpeg',q);q-=.1}while(d.length>1100000&&q>.3);return d}
$('img').onchange=async()=>{const f=$('img').files[0];if(!f)return;img=await shrink(f);$('prev').src=img;$('prev').hidden=false;ocr='';chosen='';auto=false;OCR='busy';show();
 $('ocrst').textContent='⏳ קורא את הטקסט בתמונה לזיהוי בית הכנסת…';
 try{if(!window.Tesseract)await loadScript('https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js');
  const r=await Promise.race([Tesseract.recognize(img,'heb'),new Promise((_,no)=>setTimeout(()=>no(new Error('timeout')),60000))]);ocr=r.data.text||'';$('ocrst').textContent=''}
 catch(e){$('ocrst').textContent='לא הצלחנו לקרוא את התמונה אוטומטית.'}OCR='done';show()};
$('link').onchange=async()=>{const u=$('link').value.trim();linkTxt='';linkTitle='';if(!/^https?:\/\//i.test(u)){show();return}$('linkst').textContent='⏳ בודק את הקישור…';
 try{const r=await (await fetch(W+'/fu/link?url='+encodeURIComponent(u))).json();linkTitle=r.title||'';linkTxt=linkTitle+' '+(r.text||'');$('linkst').textContent=r.title?'📄 '+r.title:''}catch(e){$('linkst').textContent=''}chosen='';auto=false;show()};
$('send').onclick=async()=>{const text=kind=='text'?$('text').value.trim():$(kind=='image'?'itext':'ltext').value.trim(),link=kind=='link'?$('link').value.trim():'';
 if(kind=='text'&&!text||kind=='image'&&!img||kind=='link'&&!/^https?:\/\//i.test(link)){$('st').className='err';$('st').textContent=kind=='link'?'הדביקו קישור תקין':kind=='image'?'בחרו תמונה':'כתבו את העדכון';return}
 if(!chosen){$('pick').hidden=false;$('st').className='err';$('st').textContent='אנא ציינו את בית הכנסת';$('syn').focus();return}
 $('send').disabled=true;$('st').className='hint';$('st').textContent='⏳ שולח…';
 try{const r=await fetch(W+'/fu/submit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({city:city.value,text,link,image:kind=='image'?img:'',ocr:kind=='image'?ocr.slice(0,4000):'',syn:chosen,auto,name:$('nm').value,contact:$('ct').value})});
  const j=await r.json();if(!j.ok)throw new Error(j.error||r.status);
  document.querySelector('main').innerHTML='<div class="box" style="text-align:center;margin-top:30px"><div style="font-size:48px">🙏</div><h1>תודה רבה!</h1><p>העדכון התקבל ויועבר לאישור מנהל '+(city.value=='holon'?'חולון':'בת ים')+'.</p><p><a href="./?c='+city.value+'">שליחת עדכון נוסף</a> · <a href="'+(city.value=='holon'?'../holon/':'../')+'">חזרה לאתר</a></p></div>'}
 catch(e){$('send').disabled=false;$('st').className='err';$('st').textContent='השליחה נכשלה ('+e.message+') – נסו שוב'}};
back();fillList();show();
'''

MANAGE = '''<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>ניהול עדכונים מהשטח</title><style>__CSS__
.card{background:#fff;border-radius:14px;padding:12px 14px;margin-bottom:12px;box-shadow:0 1px 4px rgba(0,0,0,.1)}.meta{font-size:14px;color:#3c5266;display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap}
.syn{font-weight:800;font-size:18px;margin:4px 0}.badge{font-size:12px;border-radius:10px;padding:1px 8px;background:#e3e8ef;margin-right:6px;font-weight:700}.badge.a{background:#d9f2e2;color:#0a7d32}
.txt{white-space:pre-wrap;background:#f6f8fb;border-radius:10px;padding:8px 10px;margin:6px 0}.card img{max-width:100%;max-height:420px;border-radius:10px;cursor:zoom-in}
.acts{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}.acts input{flex:1;min-width:160px}details{font-size:14px;color:#3c5266}.cnt{background:#b00020;color:#fff;border-radius:10px;padding:0 7px;font-size:13px;margin-right:4px}</style></head><body>
<div class="top"><span>🗂️ ניהול עדכונים מהשטח</span><span id="who"></span></div><main id="m"></main>
<script>
const W='__W__',$=id=>document.getElementById(id),m=$('m'),CN={batyam:'בת ים',holon:'חולון'};
let T=localStorage.getItem('fu_tok'),ME=null,ST='new',CF='',SYN=__DATA__;
const esc=s=>(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
async function api(p,o={}){const r=await fetch(W+p,{...o,headers:{'Content-Type':'application/json',...(T?{Authorization:'Bearer '+T}:{})}});if(r.status==401){localStorage.removeItem('fu_tok');T=null;login();throw new Error('auth')}return p.includes('/img')?r:r.json()}
function setup(u,inv){m.innerHTML='<div class="box"><h1>ברוכים הבאים 👋</h1><p>זו הכניסה הראשונה שלכם. בחרו סיסמה אישית (לפחות 6 תווים) – בה תשתמשו בכל כניסה מעכשיו.</p><label>סיסמה</label><input type="password" id="p1" autocomplete="new-password"><label>אימות סיסמה</label><input type="password" id="p2" autocomplete="new-password"><br><br><button class="pri" id="go">שמירה וכניסה</button> <span id="e" class="err"></span></div>';
 $('go').onclick=async()=>{if($('p1').value.length<6)return $('e').textContent='לפחות 6 תווים';if($('p1').value!=$('p2').value)return $('e').textContent='הסיסמאות אינן זהות';
  const j=await api('/fu/setup',{method:'POST',body:JSON.stringify({user:u,invite:inv,password:$('p1').value})});if(!j.token)return $('e').textContent=j.error=='invite'?'קישור ההזמנה כבר נוצל או שגוי – היכנסו עם הסיסמה':'שגיאה: '+j.error;
  T=j.token;localStorage.setItem('fu_tok',T);history.replaceState(null,'',location.pathname);load()}}
function login(){m.innerHTML='<div class="box"><h1>כניסת מנהלים</h1><label>משתמש</label><select id="u"><option value="michael">מיכאל ברבי – בת ים</option><option value="chen">חן בדור – חולון</option></select><label>סיסמה</label><input type="password" id="pw" autocomplete="current-password"><br><br><button class="pri" id="go">כניסה</button> <span id="e" class="err"></span><p class="hint">כניסה ראשונה? השתמשו בקישור האישי שקיבלתם כדי לבחור סיסמה.</p></div>';
 const lu=localStorage.getItem('fu_user');if(lu)$('u').value=lu;$('pw').onkeydown=e=>{if(e.key=='Enter')$('go').click()};
 $('go').onclick=async()=>{const j=await api('/fu/login',{method:'POST',body:JSON.stringify({user:$('u').value,password:$('pw').value})});
  if(!j.token)return $('e').textContent=j.error=='setup'?'עדיין לא נבחרה סיסמה – השתמשו בקישור האישי':j.error=='locked'?'יותר מדי ניסיונות – נסו שוב בעוד 10 דקות':'סיסמה שגויה';
  localStorage.setItem('fu_user',$('u').value);T=j.token;localStorage.setItem('fu_tok',T);load()}}
async function load(){ME=await api('/fu/admin/me');$('who').innerHTML=esc(ME.display)+' · <a href="#" id="out" style="color:#fde68a">יציאה</a>';$('out').onclick=async e=>{e.preventDefault();await api('/fu/admin/logout',{method:'POST'});localStorage.removeItem('fu_tok');T=null;$('who').textContent='';login()};list()}
async function list(){const n=s=>(ME.counts.find(c=>c.status==s)||{}).n||0;
 m.innerHTML='<div class="tabs" style="margin-bottom:10px">'+[['new','⏳ ממתינים'],['ok','✔ אושרו'],['no','✖ נדחו']].map(([s,l])=>'<button data-s="'+s+'" class="'+(s==ST?'on':'')+'">'+l+(s=='new'&&n('new')?'<span class="cnt">'+n('new')+'</span>':'')+'</button>').join('')+'</div>'+
  (ME.cities.length>1?'<select id="cf" style="margin-bottom:10px"><option value="">כל הערים</option><option value="batyam">בת ים</option><option value="holon">חולון</option></select>':'')+'<div id="l">טוען…</div>';
 m.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{ST=b.dataset.s;list()});if($('cf')){$('cf').value=CF;$('cf').onchange=()=>{CF=$('cf').value;list()}}
 const j=await api('/fu/admin/list?status='+ST),it=j.items.filter(x=>!CF||x.city==CF);
 $('l').innerHTML=it.length?'':'<div class="box hint" style="text-align:center">אין עדכונים '+(ST=='new'?'ממתינים 🎉':'')+'</div>';
 for(const x of it){const d=document.createElement('div');d.className='card';const dt=new Date(x.ts);
  d.innerHTML='<div class="meta"><span>'+dt.toLocaleDateString('he-IL',{weekday:'short',day:'numeric',month:'numeric'})+' '+dt.toLocaleTimeString('he-IL',{hour:'2-digit',minute:'2-digit'})+' · '+CN[x.city]+'</span><span>'+(x.name||x.contact?'👤 '+esc(x.name)+' '+(x.contact?'<a href="tel:'+esc(x.contact)+'" dir="ltr">'+esc(x.contact)+'</a>':''):'שולח אנונימי')+'</span></div>'+
   '<div class="syn">🕍 '+esc(x.syn||'לא צוין')+'<span class="badge'+(x.auto?' a':'')+'">'+(x.auto?'זוהה אוטומטית':'צוין ע״י השולח')+'</span></div>'+
   (x.text?'<div class="txt">'+esc(x.text)+'</div>':'')+(x.link?'<div>🔗 <a href="'+esc(x.link)+'" target="_blank" rel="noopener" dir="ltr">'+esc(x.link)+'</a></div>':'')+(x.img?'<div class="im">⏳ טוען תמונה…</div>':'')+
   (x.ocr?'<details><summary>טקסט שזוהה בתמונה</summary><div class="txt">'+esc(x.ocr)+'</div></details>':'')+
   (x.status!='new'?'<div class="hint">'+(x.status=='ok'?'✔ אושר':'✖ נדחה')+' ע״י '+esc(x.byname)+(x.note?' · '+esc(x.note):'')+'</div>':'')+
   '<div class="acts"><input type="text" class="nt" placeholder="הערה (לא חובה)" value="'+esc(x.note)+'">'+(x.status!='ok'?'<button class="pri" data-a="ok">✔ אישור</button>':'')+(x.status!='no'?'<button data-a="no">✖ דחייה</button>':'')+(x.status!='new'?'<button data-a="new">↩ לממתינים</button>':'')+'</div>'+
   (x.city=='holon'&&x.status=='new'?'<div class="hint" style="margin-top:6px">לעדכון הזמנים באתר: <a href="../holon/admin-44a3c8470f/" target="_blank">✏️ עורך חולון</a></div>':'');
  d.querySelectorAll('[data-a]').forEach(b=>b.onclick=async()=>{b.disabled=true;await api('/fu/admin/set',{method:'POST',body:JSON.stringify({id:x.id,status:b.dataset.a,note:d.querySelector('.nt').value})});ME=await api('/fu/admin/me');list()});
  $('l').appendChild(d);
  if(x.img)api('/fu/admin/img?id='+x.id).then(r=>r.blob()).then(b=>{const u=URL.createObjectURL(b);d.querySelector('.im').innerHTML='<a href="'+u+'" target="_blank"><img src="'+u+'" alt="תמונה שנשלחה"></a>'})}}
const h=new URLSearchParams(location.hash.slice(1));if(h.get('u')&&h.get('i'))setup(h.get('u'),h.get('i'));else if(T)load().catch(()=>{});else login();
</script></body></html>'''

data = json.dumps(DATA, ensure_ascii=False)
(S / 'update').mkdir(exist_ok=True); (S / 'manage').mkdir(exist_ok=True)
(S / 'update' / 'index.html').write_text(UPDATE.replace('__CSS__', CSS), encoding='utf-8')
(S / 'update' / 'fu.js').write_text(FUJS.replace('__W__', W).replace('__DATA__', data), encoding='utf-8')
(S / 'manage' / 'index.html').write_text(MANAGE.replace('__CSS__', CSS).replace('__W__', W).replace('__DATA__', '0'), encoding='utf-8')
print('update + manage built ·', {k: len(v) for k, v in DATA.items()})

# ---------- calendars (לוחות שנה) + "more" hub + tutorial page
# url=None → shown as "coming soon" until a verified link is added.
LUACH = [
    ('🏫', 'אתר ישיבה', 'לוח שנה עברי-לועזי, זמני היום ושבתות לפי עיר', [('לוח שנה', 'https://www.yeshiva.org.il/calendar'), ('זמני שבתות – בת ים', 'https://www.yeshiva.org.il/calendar/shabatot?place=%D7%91%D7%AA%20%D7%99%D7%9D')]),
    ('🕯️', 'לוח אור החיים', 'הלוח שלפיו מחושבים הזמנים באתר (ת"א והסביבה)', [('זמני היום – תל אביב', 'https://maor.orhachaim.org/?cal_city=IL-Tel%20Aviv'), ('לוח שנה', 'https://orhachaim.co.il/%D7%9C%D7%95%D7%97-%D7%A9%D7%A0%D7%94/')]),
    ('📜', 'כבר רחמים', '', None),
    ('🌌', 'חזון שמים', '', None),
    ('📖', 'עיתים לבינה', '', None),
]
def luach_html():
    out = []
    for ic, name, desc, links in LUACH:
        if links:
            btns = ''.join(f'<a class="lk" href="{u}" target="_blank" rel="noopener">{l} ↗</a>' for l, u in links)
            out.append(f'<div class="box"><h2>{ic} {name}</h2><div class="hint">{desc}</div><div class="chips">{btns}</div></div>')
        else:
            out.append(f'<div class="box" style="opacity:.6"><h2>{ic} {name}</h2><div class="hint">הקישור יתווסף בקרוב</div></div>')
    return ''.join(out)

PAGE = '''<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__T__ – זמני תפילות</title><meta property="og:title" content="__T__ – זמני תפילות"><link rel="icon" href="../icons/batyam-192.png"><style>__CSS__
a.lk,a.tile{display:inline-block;text-decoration:none;font-weight:800;border-radius:22px;padding:7px 14px;background:#0b1f4d;color:#fde68a}
a.tile{display:block;border-radius:14px;padding:16px;margin-bottom:10px;font-size:20px;background:#fff;color:#0b1f4d;box-shadow:0 1px 4px rgba(0,0,0,.1)}a.tile small{display:block;font-weight:400;font-size:15px;color:#3c5266}
video{width:100%;border-radius:14px;background:#000;box-shadow:0 1px 6px rgba(0,0,0,.2)}</style></head><body>
<div class="top"><a href="../" id="back">→ חזרה לאתר</a><span>__T__</span></div><main>__B__</main>
<script>try{if(localStorage.getItem('fu_city')=='holon'||/holon/.test(document.referrer))document.getElementById('back').href='../holon/'}catch(e){}</script></body></html>'''
def page(d, title, body):
    (S / d).mkdir(exist_ok=True)
    (S / d / 'index.html').write_text(PAGE.replace('__CSS__', CSS).replace('__T__', title).replace('__B__', body), encoding='utf-8')

page('luach', '📅 לוחות שנה וזמנים', '<h1>📅 לוחות שנה וזמני היום</h1><div class="sub">קישורים ללוחות המקובלים – לבדיקת זמני היום, שבתות וחגים.</div>' + luach_html())
page('more', '☰ עוד', '<h1>☰ עוד באתר</h1>'
     '<a class="tile" href="../update/">📣 עדכון מהשטח<small>ראיתם מודעה או שינוי בזמני מניין? שלחו טקסט, קישור או תמונה</small></a>'
     '<a class="tile" href="../luach/">📅 לוחות שנה וזמנים<small>ישיבה, אור החיים ועוד</small></a>'
     '<a class="tile" href="../guide/">🎬 סרטון הדרכה<small>איך משתמשים באתר – בדקה וחצי</small></a>')
page('guide', '🎬 הדרכה', '<h1>🎬 איך משתמשים באתר</h1><div class="sub">סרטון קצר שמראה את כל האפשרויות באתר.</div>'
     '<video controls playsinline preload="metadata" poster="guide-poster.jpg" src="guide.mp4"></video>'
     '<div class="box" style="margin-top:12px"><h2>בקצרה</h2><ul style="margin:0;padding-right:20px"><li><b>🗓️ ימי החול / 🕯️ שבת</b> – כל המניינים בעיר לפי שעה</li><li><b>🔎 מצא מניין</b> – המניינים הקרובים לפי השעה עכשיו + זמני היום</li><li><b>🕍 בתי כנסת</b> – רשימה ומפה, כולל סינון מניינים קרובים</li><li><b>📍 בחירת עיר</b> – בת ים או חולון</li><li><b>📲 למסך הבית</b> – הוספת האתר כאפליקציה בטלפון</li><li><b>📣 עדכון</b> – שליחת עדכון על זמני מניין</li></ul></div>')
print('luach + more + guide pages built')