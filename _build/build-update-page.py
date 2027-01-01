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
button{font:inherit;font-weight:800;border:0;border-radius:22px;padding:9px 16px;cursor:pointer;background:#e3e8ef;color:#0b1f4d}button.on,button.pri{background:#0b1f4d;color:#fde68a}button:disabled{opacity:.5}.utabs{display:flex;gap:6px;flex-wrap:wrap}.utabs button{flex:1;min-width:130px}.utb{font-weight:800;border-radius:10px;padding:8px 12px;margin:6px 0;font-size:17px}.utb.c{background:#fde2e2;color:#b00020;border:2px solid #b00020}.utb.t{background:#fff3cd;color:#8a5300;border:2px solid #f4a100}.utb.n{background:#e6f6ea;color:#065f46;border:2px solid #34d399}
.hint{font-size:14px;color:#3c5266}.ok{color:#0a7d32;font-weight:700}.warn{color:#b3540f;font-weight:700}.err{color:#b00020;font-weight:700}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.nodet{display:block;color:#b00020!important;background:#fde8eb;border:2px solid #b00020;border-radius:10px;padding:8px 10px;font-weight:800}.pics{display:flex;gap:8px;flex-wrap:wrap;margin:4px 0 8px}.pbtn{flex:1;min-width:140px;text-align:center;font-size:17px;font-weight:800;padding:12px;border-radius:12px;background:#0b1f4d;color:#fde68a;cursor:pointer;margin:0}.chips button{padding:5px 12px;font-size:15px}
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
<div class="box"><h2>סוג העדכון</h2><div class="utabs" id="ut"><button type="button" data-u="time">⏰ שינוי שעה</button><button type="button" data-u="cancel">❌ מניין לא מתקיים</button><button type="button" data-u="new">➕ מניין חדש</button><button type="button" data-u="gen" class="on">📋 עדכון כללי</button></div><div id="utx" hidden><div id="utb" class="utb"></div><label for="when">לאיזה תאריכים? <span class="hint">(לא חובה)</span></label><input type="text" id="when" placeholder="לדוגמה: היום בלבד / השבוע / עד הודעה חדשה"></div></div>
<div class="box"><h2>מה רוצים לשלוח?</h2>
<div class="tabs"><button data-k="text" class="on">✍️ טקסט</button><button data-k="image">📸 צילום</button><button data-k="link">🔗 קישור</button></div>
<div data-p="text"><label for="text">תוכן העדכון</label><textarea id="text" placeholder="לדוגמה: בבית הכנסת אוהל גד – שחרית בימי חול ב-6:00, מנחה 16:25"></textarea><div class="hint">אפשר גם להדביק כאן הודעה שהועברה בוואטסאפ.</div></div>
<div data-p="image" hidden><label>צילום המודעה</label><div class="pics"><label class="pbtn" for="cam">📸 צילום במצלמה</label><label class="pbtn" for="img">🖼️ בחירה מהגלריה</label></div><input type="file" id="cam" accept="image/*" capture="environment" hidden><input type="file" id="img" accept="image/*" hidden><img id="prev" hidden alt=""><div id="ocrst" class="hint"></div>
<label for="itext">הסבר (לא חובה)</label><input type="text" id="itext" placeholder="לדוגמה: מודעה חדשה מלוח המודעות"></div>
<div data-p="link" hidden><label for="link">קישור</label><input type="url" id="link" dir="ltr" placeholder="https://"><div id="linkst" class="hint"></div>
<label for="ltext">הסבר (לא חובה)</label><input type="text" id="ltext"></div>
</div>
<div class="box"><h2>🕍 בית הכנסת</h2><div id="det" class="hint">בית הכנסת יזוהה אוטומטית לפי התוכן.</div><div class="chips" id="cands"></div>
<div id="pick" hidden><label for="syn">הוספת בית כנסת</label><div style="display:flex;gap:6px"><input type="text" id="syn" list="synl" placeholder="התחילו להקליד שם או רחוב"><button id="add" type="button">➕ הוספה</button></div><datalist id="synl"></datalist><div class="hint">אפשר להוסיף כמה בתי כנסת. לא ברשימה? כתבו את השם והכתובת.</div></div></div>
<div class="box"><h2>פרטים ליצירת קשר <span class="hint">(לא חובה)</span></h2><label for="nm">שם</label><input type="text" id="nm" autocomplete="name"><label for="ct">טלפון</label><input type="tel" id="ct" dir="ltr" autocomplete="tel"><div class="hint">ישמש רק את מנהל העיר, אם יצטרך לברר פרט בעדכון.</div></div>
<button class="pri big" id="send">📤 שליחת העדכון</button><div id="st" style="margin-top:10px;text-align:center"></div>
<p class="hint" style="text-align:center;margin-top:24px">תודה שאתם עוזרים לשמור על זמני התפילות מדויקים 🙏</p>
</main>
<script src="../update/fu.js"></script></body></html>'''

FUJS = r'''const W='__W__',SYN=__DATA__,$=id=>document.getElementById(id);
const city=$('city'),qs=new URLSearchParams(location.search);city.value=qs.get('c')=='holon'||(!qs.get('c')&&localStorage.getItem('fu_city')=='holon')?'holon':'batyam';
let kind='text',img=null,ocr='',linkTxt='',linkTitle='',OCR=null;
const nrm=s=>' '+(s||'').replace(/[\u0591-\u05C7]/g,'').replace(/["'״׳`’]/g,'').replace(/ביהכנ|בית הכנסת|בית כנסת|ביכ /g,' ').replace(/[^\u05d0-\u05ea0-9]+/g,' ').replace(/\s+/g,' ').trim()+' ';
function back(){$('back').href=city.value=='holon'?'../holon/':'../';}
function fillList(){$('synl').innerHTML=SYN[city.value].map(s=>'<option value="'+s[0]+(s[1]?' – '+s[1]+(s[2]?' '+s[2]:''):'')+'">').join('');}
function detect(){
 const t=nrm(kind=='text'?$('text').value:kind=='image'?ocr+' '+$('itext').value:linkTxt+' '+$('ltext').value);
 let c=[];for(const s of SYN[city.value]){const n=nrm(s[0]).trim();if(n.length<3)continue;
  const re=new RegExp(' [ובלמהש]{0,2}'+n.replace(/ /g,' ')+' ');let sc=re.test(t)?n.length+10:0;
  if(s[1]&&s[2]&&t.includes(nrm(s[1]).trim()+' '+s[2]+' '))sc+=8;if(sc&&kind=='link'&&re.test(nrm(linkTitle)))sc+=50;if(sc)c.push([sc,s]);}
 c.sort((a,b)=>b[0]-a[0]);if(c.length>1&&c[0][0]>=50&&c[1][0]<50)c=[c[0]];c=c.filter((x,i)=>!c.slice(0,i).some(y=>nrm(y[1][0]).includes(nrm(x[1][0]))));
 return c.map(x=>x[1]).slice(0,15);}
function label(s){return s[0]+(s[1]?' – '+s[1]+(s[2]?' '+s[2]:''):'');}
let off=new Set(),man=[],sel=[];
function chip(l,on){const b=document.createElement('button');b.textContent=(on?'✔ ':'+ ')+l;if(on)b.className='on';b.onclick=()=>{if(man.includes(l))man=man.filter(x=>x!=l);else if(off.has(l))off.delete(l);else off.add(l);show()};$('cands').appendChild(b)}
function show(){const has=kind=='text'?$('text').value.trim():kind=='image'?img:$('link').value.trim();
 const c=has?detect().map(label):[];$('cands').innerHTML='';
 if(!has&&!man.length){$('det').className='hint';$('det').textContent='בית הכנסת יזוהה אוטומטית לפי התוכן – אפשר גם כמה בתי כנסת בעדכון אחד.';$('pick').hidden=true;sel=[];return}
 sel=c.filter(l=>!off.has(l)).concat(man.filter(l=>!c.includes(l)));
 c.concat(man.filter(l=>!c.includes(l))).forEach(l=>chip(l,sel.includes(l)));$('pick').hidden=false;
 if(sel.length){$('det').className='ok';$('det').textContent=(sel.length==1?'✔ בית הכנסת: ':'✔ העדכון יישלח עבור '+sel.length+' בתי כנסת:')+(c.length?' (לחיצה מבטלת או מחזירה)':'')}
 else{const busy=kind=='image'&&OCR==='busy';$('det').className=busy?'warn':'err nodet';$('det').textContent=busy?'⏳ קורא את הטקסט בתמונה…':(c.length?'⚠️ לא נבחר בית כנסת – ':'⚠️ שם בית הכנסת לא זוהה – ')+'העדכון לא ייקלט עד שתבחרו בית כנסת '+(c.length?'מהאפשרויות למטה':'בשדה למטה')}}
function addSyn(){const v=$('syn').value.trim();if(!v)return;if(!man.includes(v))man.push(v);off.delete(v);$('syn').value='';show()}
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{kind=b.dataset.k;document.querySelectorAll('.tabs button').forEach(x=>x.classList.toggle('on',x==b));document.querySelectorAll('[data-p]').forEach(p=>p.hidden=p.dataset.p!=kind);off.clear();show()});
city.onchange=()=>{localStorage.setItem('fu_city',city.value);back();fillList();off.clear();man=[];show()};
$('add').onclick=addSyn;$('syn').onkeydown=e=>{if(e.key=='Enter'){e.preventDefault();addSyn()}};$('syn').onchange=()=>{if(SYN[city.value].some(s=>label(s)==$('syn').value))addSyn()};
let tm;['text','itext','ltext'].forEach(id=>$(id).oninput=()=>{clearTimeout(tm);tm=setTimeout(show,400)});
function loadScript(u){return new Promise((ok,no)=>{const s=document.createElement('script');s.src=u;s.onload=ok;s.onerror=no;document.head.appendChild(s)})}
async function shrink(f){const bm=await createImageBitmap(f);const k=Math.min(1,1400/Math.max(bm.width,bm.height)),c=document.createElement('canvas');c.width=Math.round(bm.width*k);c.height=Math.round(bm.height*k);c.getContext('2d').drawImage(bm,0,0,c.width,c.height);let q=.82,d;do{d=c.toDataURL('image/jpeg',q);q-=.1}while(d.length>1100000&&q>.3);return d}
$('cam').onchange=$('img').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;img=await shrink(f);$('prev').src=img;$('prev').hidden=false;ocr='';off.clear();OCR='busy';show();
 $('ocrst').textContent='⏳ קורא את הטקסט בתמונה לזיהוי בית הכנסת…';
 try{if(!window.Tesseract)await loadScript('https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js');
  const r=await Promise.race([Tesseract.recognize(img,'heb'),new Promise((_,no)=>setTimeout(()=>no(new Error('timeout')),60000))]);ocr=r.data.text||'';$('ocrst').textContent=''}
 catch(e){$('ocrst').textContent='לא הצלחנו לקרוא את התמונה אוטומטית.'}OCR='done';show()};
$('link').onchange=async()=>{const u=$('link').value.trim();linkTxt='';linkTitle='';if(!/^https?:\/\//i.test(u)){show();return}$('linkst').textContent='⏳ בודק את הקישור…';
 try{const r=await (await fetch(W+'/fu/link?url='+encodeURIComponent(u))).json();linkTitle=r.title||'';linkTxt=linkTitle+' '+(r.text||'');$('linkst').textContent=r.title?'📄 '+r.title:''}catch(e){$('linkst').textContent=''}off.clear();show()};
let ut='gen';const UT={time:['t','⏰ שינוי שעה','כתבו איזה מניין ומה השעה החדשה'],cancel:['c','❌ מניין לא מתקיים','כתבו איזה מניין לא מתקיים (לדוגמה: שחרית 6:00)'],new:['n','➕ מניין חדש','כתבו את התפילה והשעה של המניין החדש']};
document.querySelectorAll('#ut button').forEach(b=>b.onclick=()=>{ut=b.dataset.u;document.querySelectorAll('#ut button').forEach(x=>x.classList.toggle('on',x==b));const u=UT[ut];$('utx').hidden=!u;if(u){$('utb').className='utb '+u[0];$('utb').textContent=u[1];$('text').placeholder=u[2]}});
$('send').onclick=async()=>{const body=kind=='text'?$('text').value.trim():$(kind=='image'?'itext':'ltext').value.trim(),link=kind=='link'?$('link').value.trim():'',wn=$('when').value.trim(),text=(UT[ut]?'【'+UT[ut][1]+(wn?' · '+wn:'')+'】'+(body?String.fromCharCode(10)+body:''):body);
 if(kind=='text'&&!body&&ut!='cancel'||kind=='image'&&!img||kind=='link'&&!/^https?:\/\//i.test(link)){$('st').className='err';$('st').textContent=kind=='link'?'הדביקו קישור תקין':kind=='image'?'בחרו תמונה':'כתבו את העדכון';return}
 addSyn();if(!sel.length){$('pick').hidden=false;$('st').className='err nodet';$('st').textContent='❌ העדכון לא נקלט – שם בית הכנסת לא זוהה. בחרו בית כנסת מהרשימה (או כתבו שם וכתובת) ושלחו שוב.';$('det').scrollIntoView({behavior:'smooth',block:'center'});$('syn').focus();return}
 $('send').disabled=true;$('st').className='hint';$('st').textContent='⏳ שולח…';
 try{const r=await fetch(W+'/fu/submit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({city:city.value,text,link,image:kind=='image'?img:'',ocr:kind=='image'?ocr.slice(0,4000):'',syn:sel.join(' · '),auto:!man.length,name:$('nm').value,contact:$('ct').value})});
  const j=await r.json();if(!j.ok)throw new Error(j.error||r.status);
  document.querySelector('main').innerHTML='<div class="box" style="text-align:center;margin-top:30px"><div style="font-size:48px">🙏</div><h1>תודה רבה!</h1><p>העדכון התקבל ויועבר לאישור מנהל '+(city.value=='holon'?'חולון':'בת ים')+'.</p><p><a href="./?c='+city.value+'">שליחת עדכון נוסף</a> · <a href="'+(city.value=='holon'?'../holon/':'../')+'">חזרה לאתר</a></p><p style="margin-top:14px"><a href="https://chat.whatsapp.com/LafdzzRMqi34JExc8g8ijt" target="_blank" rel="noopener">💬 הצטרפות לקבוצת הוואטסאפ</a> · <a href="https://whatsapp.com/channel/0029VaEn5iG8aKvRUgzsKo2m" target="_blank" rel="noopener">📢 ערוץ העדכונים</a></p></div>'}
 catch(e){$('send').disabled=false;$('st').className='err';$('st').textContent='השליחה נכשלה ('+e.message+') – נסו שוב'}};
if(qs.get('s')){man.push(qs.get('s'));$('det').textContent=''}
back();fillList();show();
'''

SYNUPD = '''<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>עדכון פרטי בית כנסת – זמני תפילות</title><meta property="og:title" content="עדכון פרטי בית כנסת"><meta property="og:description" content="תיקון שם, כתובת או מיקום של בית כנסת, או הוספת בית כנסת חסר">
<link rel="icon" href="../icons/batyam-192.png"><style>__CSS__
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.pics{display:flex;gap:8px;flex-wrap:wrap;margin:4px 0 8px}.pbtn{flex:1;min-width:140px;text-align:center;font-size:17px;font-weight:800;padding:12px;border-radius:12px;background:#0b1f4d;color:#fde68a;cursor:pointer;margin:0}
#prev{max-width:100%;max-height:260px;border-radius:10px;margin-top:6px}</style></head><body>
<div class="top"><a id="back" href="../batei-knesset/">→ חזרה לבתי הכנסת</a><span>🕍 עדכון פרטי בית כנסת</span></div>
<main>
<h1>🕍 עדכון פרטי בית כנסת</h1>
<div class="sub">מצאתם טעות בשם, בכתובת או במיקום במפה? בית כנסת חסר או שנסגר? שלחו כאן – העדכון יגיע למנהל העיר לאישור.</div>
<div class="box"><label for="city">עיר</label><select id="city"><option value="batyam">בת ים</option><option value="holon">חולון</option></select></div>
<div class="box"><h2>סוג העדכון</h2><div class="tabs"><button data-k="fix" class="on">✏️ תיקון פרטים</button><button data-k="new">➕ בית כנסת חסר</button><button data-k="closed">🚫 נסגר / לא פעיל</button></div></div>
<div class="box"><label for="syn" id="synl1">בית הכנסת</label><input type="text" id="syn" list="synl" placeholder="התחילו להקליד שם או רחוב"><datalist id="synl"></datalist>
<div data-f="fix new"><label for="addr" id="addrl">כתובת נכונה (לא חובה)</label><input type="text" id="addr" placeholder="רחוב ומספר"></div>
<div data-f="fix new closed"><label for="text" id="textl">מה צריך לתקן?</label><textarea id="text" placeholder="לדוגמה: השם המלא הוא…, הכניסה מרחוב…, המיקום במפה לא נכון"></textarea></div>
<div data-f="fix new"><label>מיקום במפה (לא חובה)</label><button type="button" id="geo">📍 אני נמצא עכשיו ליד בית הכנסת – שלח מיקום</button><div id="geost" class="hint"></div></div>
<div data-f="fix new closed"><label>תמונה (לא חובה)</label><div class="pics"><label class="pbtn" for="cam">📸 צילום במצלמה</label><label class="pbtn" for="img">🖼️ בחירה מהגלריה</label></div>
<input type="file" id="cam" accept="image/*" capture="environment" hidden><input type="file" id="img" accept="image/*" hidden><img id="prev" hidden alt=""></div></div>
<div class="box"><h2>פרטים ליצירת קשר <span class="hint">(לא חובה)</span></h2><label for="nm">שם</label><input type="text" id="nm" autocomplete="name"><label for="ct">טלפון</label><input type="tel" id="ct" dir="ltr" autocomplete="tel"><div class="hint">ישמש רק את מנהל העיר, אם יצטרך לברר פרט בעדכון.</div></div>
<button class="pri big" id="send">📤 שליחת העדכון</button><div id="st" style="margin-top:10px;text-align:center"></div>
<p class="hint" style="text-align:center;margin-top:18px">רוצים לעדכן <b>זמני תפילות</b>? <a id="tlink" href="../update/">📣 לטופס עדכון זמנים</a></p>
</main>
<script>
const W='__W__',SYN=__DATA__,$=id=>document.getElementById(id),qs=new URLSearchParams(location.search),city=$('city');
city.value=qs.get('c')=='holon'||(!qs.get('c')&&localStorage.getItem('fu_city')=='holon')?'holon':'batyam';
let kind='fix',img=null,geo='';
const label=s=>s[0]+(s[1]?' – '+s[1]+(s[2]?' '+s[2]:''):'');
function upd(){$('synl').innerHTML=SYN[city.value].map(s=>'<option value="'+label(s)+'">').join('');$('back').href=city.value=='holon'?'../holon/batei-knesset/':'../batei-knesset/';
 $('tlink').href='../update/?c='+city.value+($('syn').value&&kind!='new'?'&s='+encodeURIComponent($('syn').value):'');}
function mode(){document.querySelectorAll('[data-f]').forEach(d=>d.hidden=!d.dataset.f.split(' ').includes(kind));
 $('synl1').textContent=kind=='new'?'שם בית הכנסת':'בית הכנסת';$('syn').setAttribute('list',kind=='new'?'':'synl');$('syn').placeholder=kind=='new'?'שם בית הכנסת החסר':'התחילו להקליד שם או רחוב';
 $('addrl').textContent=kind=='new'?'כתובת':'כתובת נכונה (לא חובה)';$('textl').textContent=kind=='fix'?'מה צריך לתקן?':kind=='new'?'פרטים נוספים (נוסח, זמני תפילות, איש קשר)':'פרטים (ממתי? עבר למקום אחר?)';upd()}
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{kind=b.dataset.k;document.querySelectorAll('.tabs button').forEach(x=>x.classList.toggle('on',x==b));mode()});
city.onchange=()=>{localStorage.setItem('fu_city',city.value);upd()};$('syn').oninput=upd;
$('geo').onclick=()=>{if(!navigator.geolocation){$('geost').textContent='המכשיר לא תומך במיקום';return}$('geost').textContent='⏳ מאתר מיקום…';
 navigator.geolocation.getCurrentPosition(p=>{geo=p.coords.latitude.toFixed(6)+','+p.coords.longitude.toFixed(6);$('geost').className='ok';$('geost').textContent='✔ המיקום יצורף (דיוק כ-'+Math.round(p.coords.accuracy)+' מ׳)'},
  ()=>{$('geost').className='err';$('geost').textContent='לא התקבלה הרשאת מיקום'},{enableHighAccuracy:true,timeout:15000})};
async function shrink(f){const bm=await createImageBitmap(f);const k=Math.min(1,1400/Math.max(bm.width,bm.height)),c=document.createElement('canvas');c.width=Math.round(bm.width*k);c.height=Math.round(bm.height*k);c.getContext('2d').drawImage(bm,0,0,c.width,c.height);let q=.82,d;do{d=c.toDataURL('image/jpeg',q);q-=.1}while(d.length>1100000&&q>.3);return d}
$('cam').onchange=$('img').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;img=await shrink(f);$('prev').src=img;$('prev').hidden=false};
$('send').onclick=async()=>{const syn=$('syn').value.trim(),addr=$('addr').value.trim(),t=$('text').value.trim();
 if(!syn){$('st').className='err';$('st').textContent=kind=='new'?'כתבו את שם בית הכנסת':'בחרו את בית הכנסת';$('syn').focus();return}
 if(kind=='fix'&&!t&&!addr&&!geo&&!img){$('st').className='err';$('st').textContent='כתבו מה צריך לתקן';$('text').focus();return}
 if(kind=='new'&&!addr&&!geo){$('st').className='err';$('st').textContent='ציינו כתובת או שלחו מיקום';$('addr').focus();return}
 const T={fix:'✏️ תיקון פרטים',new:'➕ בית כנסת חסר',closed:'🚫 בית הכנסת נסגר / לא פעיל'}[kind];
 const text=[T,addr&&(kind=='new'?'כתובת: ':'כתובת נכונה: ')+addr,geo&&'📍 מיקום: '+geo,t].filter(Boolean).join(String.fromCharCode(10));
 $('send').disabled=true;$('st').className='hint';$('st').textContent='⏳ שולח…';
 try{const r=await fetch(W+'/fu/submit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({kind:'syn',city:city.value,text,link:geo?'https://www.google.com/maps/search/?api=1&query='+geo:'',image:img||'',syn:syn,auto:false,name:$('nm').value,contact:$('ct').value})});
  const j=await r.json();if(!j.ok)throw new Error(j.error||r.status);
  document.querySelector('main').innerHTML='<div class="box" style="text-align:center;margin-top:30px"><div style="font-size:48px">🙏</div><h1>תודה רבה!</h1><p>העדכון התקבל ויועבר לאישור מנהל '+(city.value=='holon'?'חולון':'בת ים')+'.</p><p><a href="./?c='+city.value+'">עדכון נוסף</a> · <a href="'+$('back').href+'">חזרה לבתי הכנסת</a></p></div>'}
 catch(e){$('send').disabled=false;$('st').className='err';$('st').textContent='השליחה נכשלה ('+e.message+') – נסו שוב'}};
if(qs.get('k')=='new')document.querySelector('[data-k=new]').click();else mode();
if(qs.get('s'))$('syn').value=qs.get('s');upd();
</script></body></html>'''

MANAGE = '''<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>ניהול עדכונים מהשטח</title><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="../icons/__ICON__-180.png"><link rel="icon" href="../icons/__ICON__-192.png"><meta name="theme-color" content="#0b1f4d"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="__APPT__"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;500;700;800&display=swap" rel="stylesheet"><style>__CSS__
body,button,input,select,textarea,table{font-family:'Heebo',system-ui,Arial,sans-serif}h1,h2,.syn,.sc b{font-weight:800}
.card{background:#fff;border-radius:14px;padding:12px 14px;margin-bottom:12px;box-shadow:0 1px 4px rgba(0,0,0,.1)}.meta{font-size:14px;color:#3c5266;display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap}
.syn{font-weight:800;font-size:18px;margin:4px 0}.badge{font-size:12px;border-radius:10px;padding:1px 8px;background:#e3e8ef;margin-right:6px;font-weight:700}.badge.a{background:#d9f2e2;color:#0a7d32}
.txt{white-space:pre-wrap;background:#f6f8fb;border-radius:10px;padding:8px 10px;margin:6px 0}.card img{max-width:100%;max-height:420px;border-radius:10px;cursor:zoom-in}
.acts{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}.acts input{flex:1;min-width:160px}details{font-size:14px;color:#3c5266}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}.sc{background:#fff;border-radius:14px;padding:12px;box-shadow:0 1px 4px rgba(0,0,0,.1)}.sc b{display:block;font-size:30px;color:#0d3b66}.sc span{font-size:14px;color:#3c5266}table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.1);font-size:15px}th,td{padding:7px 9px;text-align:right;border-bottom:1px solid #e3e8ef}th{background:#0b1f4d;color:#fde68a}.bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap}a.lk{display:inline-block;text-decoration:none;font-weight:800;border-radius:22px;padding:7px 14px;background:#0b1f4d;color:#fde68a}.pl{background:#eef6ff;border:1px solid #9ec5f0;border-radius:10px;padding:8px 10px;margin-top:8px}.pl textarea{width:100%;margin-top:4px;font-size:16px;line-height:1.5}.apl{background:#fff8e1;border:1px solid #f4c430;border-radius:10px;padding:8px 10px;margin-top:8px;font-size:15px}.apl input,.apl select{margin-top:2px}.cur{background:#f3f4f6;border:1px dashed #9ca3af;border-radius:10px;padding:8px 10px;margin-top:8px;font-size:14.5px;line-height:1.6}.prv{background:#ecfdf5;border:1px solid #34d399;border-radius:10px;padding:8px 10px;margin-top:8px;font-size:15px;line-height:1.6}.prv>div{border-top:1px solid #d1fae5;padding:3px 0}.nl{font-size:14px;color:#065f46;background:#fff;border-radius:6px;padding:1px 6px;margin-top:2px}.cnt{background:#b00020;color:#fff;border-radius:10px;padding:0 7px;font-size:13px;margin-right:4px}.hrs{display:flex;align-items:flex-end;gap:3px;height:150px;background:#fff;border-radius:12px;padding:10px 8px 0;box-shadow:0 1px 4px rgba(0,0,0,.1)}.hrs>div{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;font-size:11px;color:#3c5266}.hrs i{display:block;width:100%;background:#9ec5f0;border-radius:4px 4px 0 0;min-height:2px}.hrs .pk i{background:#0d3b66}.hrs .lo i{background:#f4c430}.hrs b{font-weight:400;font-size:10px;color:#0d3b66;min-height:13px}.hl{display:flex;gap:3px;padding:2px 8px 0}.hl span{flex:1;text-align:center;font-size:11px;color:#3c5266}.hsum{background:#fff;border-radius:12px;padding:8px 12px;margin-top:8px;box-shadow:0 1px 4px rgba(0,0,0,.1);font-size:15px;line-height:1.7}</style></head><body>
<div class="top"><span>🗂️ ניהול עדכונים מהשטח</span><span id="who"></span></div><main id="m"></main>
<script>
const W='__W__',$=id=>document.getElementById(id),m=$('m'),CN={batyam:'בת ים',holon:'חולון'};let BIP=null;addEventListener('beforeinstallprompt',e=>{e.preventDefault();BIP=e});
let FULL=__FULL__,T=localStorage.getItem('fu_tok'),ME=null,ST='new',CF='',SYN=__DATA__,KIND=localStorage.getItem('fu_kind')||'time';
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
async function load(){ME=await api('/fu/admin/me');try{localStorage.setItem('tf_nt','1')}catch(e){}$('who').innerHTML=esc(ME.display)+' · <a href="#" id="out" style="color:#fde68a">יציאה</a>';$('out').onclick=async e=>{e.preventDefault();await api('/fu/admin/logout',{method:'POST'});localStorage.removeItem('fu_tok');T=null;$('who').textContent='';login()};FULL?dash():list()}
const CK={time:'counts',syn:'scounts',shiur:'lcounts'},nNew=k=>((ME[CK[k]]||[]).find(c=>c.status=='new')||{}).n||0;
function parseSyn(x){const L=(x.text||'').split(String.fromCharCode(10)),g=k=>{const l=L.find(l=>l.startsWith(k));return l?l.slice(k.length).trim():''};
 const op=L[0].includes('➕')?'new':L[0].includes('🚫')?'closed':'fix',syn=x.syn||'',geo=g('📍 מיקום:').split(',');
 return {op,name:op=='new'?syn:syn.split(' – ')[0],newname:'',addr:g('כתובת נכונה:')||g('כתובת:'),lat:geo[0]||'',lon:geo[1]||''}}
function synForm(x){const a=parseSyn(x),f=(k,l,v,ph)=>'<label style="display:block;margin-top:4px">'+l+'<input type="text" data-ap="'+k+'" value="'+esc(v)+'" placeholder="'+(ph||'')+'"></label>';
 return '<div class="apl"><b>🔧 מה יתעדכן באתר באישור:</b><label style="display:block;margin-top:4px">פעולה<select data-ap="op"><option value="fix">✏️ תיקון פרטים</option><option value="new">➕ הוספת בית כנסת</option><option value="closed">🚫 הסרה מהרשימה (נסגר)</option></select></label>'+
  f('name','שם בית הכנסת (כמו ברשימה)',a.name)+f('newname','שם חדש (רק אם השם משתנה)','','השאירו ריק אם השם לא משתנה')+f('addr','כתובת',a.addr,'רחוב ומספר')+
  f('geo','מיקום במפה (קו רוחב, קו אורך)',a.lat?a.lat+','+a.lon:'','לדוגמה 32.0201,34.7512')+'<div class="hint">השדות מולאו אוטומטית מהעדכון – אפשר לתקן לפני האישור.</div></div>'}
function readApply(d,x){const v=k=>(d.querySelector('[data-ap="'+k+'"]')||{}).value||'';if(!d.querySelector('[data-ap]'))return parseSyn(x);const g=v('geo').split(',');return {op:v('op'),name:v('name'),newname:v('newname'),addr:v('addr'),lat:g[0]||'',lon:g[1]||''}}
const CUR={};function curTxt(f){if(!(f in CUR))CUR[f]=fetch('../data/'+f+'.txt',{cache:'no-store'}).then(r=>r.ok?r.text():'').catch(()=>'');return CUR[f]}
function psplit(s){const o=[];let d=0,c='';for(const ch of s){if(ch=='(')d++;if(ch==')')d--;if(ch==','&&d==0){o.push(c);c=''}else c+=ch}o.push(c);return o.map(t=>t.trim()).filter(Boolean)}
function curFind(t,names,file){const out=[];let sec='',sub='';for(const raw of t.split(String.fromCharCode(10))){const r=raw.trim(),l=r.replace(/[*]/g,'').replace(/🔄/g,'').replace(/ +/g,' ').trim();if(!l)continue;
 const bm=r.match(/[*]([^*]+)[*]/);if(bm&&!/^[0-9•]/.test(l)&&!/^[א-ת]/.test(r)){const hn=bm[1].trim().replace(/:$/,'');if(hn.length<=40){if(/^([*]|🔸|🕰)/.test(r))sub=hn;else{sec=hn;sub=''}}continue}
 for(const pt of l.split(' | ')){const m=pt.match(/^((?:[0-9]{1,2}:[0-9]{2}[ /]*)+)(.*)$/)||pt.match(/^(•?.{2,60}?:)(?![0-9])(.*)$/);if(!m)continue;
 for(const it of psplit(m[2]))if(names.some(n=>it.includes(n)))out.push({file,sec,sub,time:m[1].replace(/^•/,'').replace(/:$/,'').trim(),item:it,txt:(sec?sec+(sub?' › '+sub:'')+' · ':'')+m[1].replace(/^•/,'').trim()+' '+it})}}return out}
async function curFor(x){const names=[...new Set((x.syn||'').split(' · ').map(n=>n.split(' – ')[0].replace(/[(].*$/,'').trim()).filter(n=>n.length>1))];
 if(!names.length)return '<b>📋 כרגע ברשימה</b><div class="hint">בית הכנסת לא זוהה – אין למה להשוות</div>';
 const [c,sh]=await Promise.all([curTxt('chol'),curTxt('shabbat')]),a=curFind(c,names,'chol'),b=curFind(sh,names,'shabbat'),li=v=>v.length?v.map(o=>esc(o.txt)).join('<br>'):'<span class="hint">לא מופיע</span>';const clm=sh.match(/כניסת שבת: ([0-9]{1,2}:[0-9]{2})/);x._cur=a.concat(b);x._cl=clm?clm[1]:'';
 return '<b>📋 כרגע ברשימה באתר ('+esc(names.join(', '))+') – להשוואה</b><div style="margin-top:4px"><u>ימי חול</u><br>'+li(a)+'</div><div style="margin-top:6px"><u>שבת</u><br>'+li(b)+'</div>'}
const DAYS=['ערב שבת','ליל שבת','מוצאי שבת','שבת','ימי חול'],PR=['קבלת שבת','שיר השירים','שחרית','מנחה','ערבית','מוסף','ותיקין','סליחות'];
function hm(s){const m=(s||'').match(/([0-9]{1,2})[:.]([0-9]{1,2})/);return m?m[1].padStart(2,'0')+':'+m[2].padStart(2,'0'):''}
const mn=t=>{const p=t.split(':');return +p[0]*60+ +p[1]},fm=v=>String(Math.floor(v/60)).padStart(2,'0')+':'+String(v%60).padStart(2,'0');
function curKey(o){if(o.file=='chol')return ['ימי חול',PR.find(p=>o.sec.startsWith(p))||''];const s=o.sec;
 if(s.startsWith('ערב שבת'))return ['ערב שבת',PR.find(p=>o.item.includes(p))||'מנחה'];if(s.includes('מוצאי'))return ['מוצאי שבת','ערבית'];if(s.startsWith('שחרית'))return ['שבת','שחרית'];if(s.startsWith('מנחה'))return ['שבת','מנחה'];return ['','']}
function lineKey(l,cl){let d=DAYS.find(x=>l.startsWith(x))||'';const r=d?l.slice(d.length).replace(/^[ –-]+/,''):l,p=PR.find(x=>r.includes(x))||'';
 if(d=='ליל שבת')d='ערב שבת';if(d=='שבת'&&p=='ערבית')d='מוצאי שבת';if(d=='ערב שבת'&&p=='שחרית')d='שבת';
 let t=hm(r),rel='';const rm=r.match(/([0-9]+) דק[^ ]* לפני הדלקת/);if(!t&&rm&&cl){t=fm(mn(cl)-+rm[1]);rel=' ('+rm[1]+' דק׳ לפני הדלקת נרות '+cl+')'}
 const nt=(r.match(/[(]([^)]+)[)]/)||[])[1]||'';return {d,p,r,t,rel,nt}}
function prv(d,x){const box=d.querySelector('.prv'),ta=d.querySelector('.plt');if(!box||!ta||!x._cur)return;
 const L=ta.value.split(String.fromCharCode(10)).map(l=>l.trim()).filter(Boolean);if(!L.length){box.innerHTML='';return}
 let ch=0,eq=0;const rows=L.map(l=>{const k=lineKey(l,x._cl),lab=esc((k.d||'?')+' · '+(k.p||'?'));
  if(!k.p)return '<div>❓ <b>'+esc(l)+'</b> – לא זוהתה תפילה, תקנו את השורה</div>';
  if(!k.t)return '<div>❓ '+lab+': <b>'+esc(k.r)+'</b> – לא זוהתה שעה</div>';
  let c=x._cur.filter(o=>{const q=curKey(o);return (!k.d||q[0]==k.d)&&q[1]==k.p});
  if(!k.d&&new Set(c.map(o=>curKey(o)[0])).size>1)return '<div>❓ '+lab+' '+k.t+' – לא ברור לאיזה יום (חול/שבת). הוסיפו בתחילת השורה: ימי חול / ערב שבת / שבת / מוצאי שבת</div>';
  if(k.nt&&c.some(o=>o.item.includes(k.nt)))c=c.filter(o=>o.item.includes(k.nt));
  c.sort((a,b)=>Math.abs(mn(hm(a.time)||'00:00')-mn(k.t))-Math.abs(mn(hm(b.time)||'00:00')-mn(k.t)));const o=c[0];
  if(!o){ch++;return '<div>➕ <b>'+lab+'</b>: מניין חדש <b>'+k.t+'</b>'+esc(k.rel)+'<div class="nl">יתווסף לרשימה: <b>'+k.t+'</b> '+esc((x.syn||'').split(' – ')[0])+'</div></div>'}
  const ot=hm(o.time);if(ot==k.t){eq++;return '<div>✅ '+lab+' '+k.t+' – ללא שינוי</div>'}
  ch++;return '<div>✏️ <b>'+lab+'</b>: <s>'+esc(o.time)+'</s> ← <b>'+k.t+'</b>'+esc(k.rel)+'<div class="nl">יופיע ברשימה: <b>'+k.t+'</b> '+esc(o.item)+'</div></div>'});
 box.innerHTML='<b>🔮 כך זה ייראה באתר אחרי העדכון</b> <span class="hint">('+ch+' שינויים · '+eq+' ללא שינוי)</span>'+rows.join('')+'<div class="hint" style="margin-top:4px">← החץ מראה את השינוי: שעה ישנה (מחוקה) ← שעה חדשה. התחזית מתעדכנת כשמתקנים את השורות למעלה.</div>'}
const SHOP={new:'➕ שיעור חדש',fix:'✏️ שינוי בשיעור',closed:'🚫 השיעור בוטל'};
function parseShiur(x){const L=(x.text||'').split(String.fromCharCode(10)),g=k=>(L.find(l=>l.startsWith(k))||'').slice(k.length).trim(),old=g('לפני השינוי:').split(' | ');
 return {op:L[0].includes('🚫')?'closed':L[0].includes('✏️')?'fix':'new',syn:(x.syn||'').split(' – ')[0],title:g('נושא:'),rabbi:g('מעביר:'),days:g('מתי:'),time:g('שעה:'),note:g('הערה:'),ot:old[0]||'',od:old[1]||'',oh:old[2]||''}}
function shiurForm(x){const a=parseShiur(x),f=(k,l,ph)=>'<label style="display:block;margin-top:4px">'+l+'<input type="text" data-sh="'+k+'" value="'+esc(a[k])+'" placeholder="'+(ph||'')+'"></label>';
 if(x.status=='ok')return '';
 return '<div class="apl"><b>🔧 מה יתעדכן בדף השיעורים באישור:</b><label style="display:block;margin-top:4px">פעולה<select data-sh="op">'+Object.entries(SHOP).map(([k,l])=>'<option value="'+k+'"'+(k==a.op?' selected':'')+'>'+l+'</option>').join('')+'</select></label>'+
  f('syn','בית הכנסת')+f('title','נושא')+f('rabbi','מעביר')+f('days','מתי (ימי חול / ליל שבת / שבת / מוצאי שבת)')+f('time','שעה')+f('note','הערה')+
  (a.op=='fix'?'<div class="hint" style="margin-top:6px">השיעור הקודם שיוסר:</div>'+f('ot','נושא קודם')+f('od','מתי קודם')+f('oh','שעה קודמת'):'')+
  '<div class="shp"></div><div class="hint">השדות מולאו מהעדכון – אפשר לתקן לפני האישור.</div></div>'}
function readShiur(d,x){const a=parseShiur(x),v=k=>{const e=d&&d.querySelector('[data-sh="'+k+'"]');return e?e.value.trim():a[k]},o={syn:v('syn'),title:v('title'),rabbi:v('rabbi'),days:v('days'),time:v('time'),note:v('note')},op=v('op');
 if(op=='closed')return [{op:'cancel',...o}];if(op=='fix')return [{op:'cancel',syn:o.syn,title:v('ot')||o.title,days:v('od')||o.days,time:v('oh')},{op:'add',...o}];return [{op:'add',...o}]}
function shiurPrev(ap){return '<div class="prv" style="margin-top:8px"><b>🔮 כך זה ייראה בדף השיעורים:</b>'+ap.map(a=>a.op=='cancel'?'<div>🚫 יוסר: <s>'+esc([a.time,a.title,a.syn].filter(Boolean).join(' · '))+'</s></div>':'<div class="nl" style="font-size:16px"><b style="color:#b3540f">'+esc(a.time||'—')+'</b> <b>'+esc(a.title)+'</b>'+(a.rabbi?' · 👤 '+esc(a.rabbi):'')+' · 🕍 '+esc(a.syn)+' · '+esc(a.days)+(a.note?'<br><span class="hint">'+esc(a.note)+'</span>':'')+'</div>').join('')+'</div>'}
const HMN={Tishri:'תשרי',Heshvan:'חשוון',Kislev:'כסלו',Tevet:'טבת',Shevat:'שבט','Adar I':'אדר א׳','Adar II':'אדר ב׳',Adar:'אדר',Nisan:'ניסן',Iyar:'אייר',Sivan:'סיוון',Tamuz:'תמוז',Av:'אב',Elul:'אלול'};
function gem(n){const L=[[400,'ת'],[300,'ש'],[200,'ר'],[100,'ק'],[90,'צ'],[80,'פ'],[70,'ע'],[60,'ס'],[50,'נ'],[40,'מ'],[30,'ל'],[20,'כ'],[10,'י'],[9,'ט'],[8,'ח'],[7,'ז'],[6,'ו'],[5,'ה'],[4,'ד'],[3,'ג'],[2,'ב'],[1,'א']];let r='';
 while(n>0){if(n==15){r+='טו';break;}if(n==16){r+='טז';break;}for(const [v,c] of L)if(n>=v){r+=c;n-=v;break;}}return r.length>1?r.slice(0,-1)+'״'+r.slice(-1):r+'׳';}
function hdt(d,yr){const P={};new Intl.DateTimeFormat('en-u-ca-hebrew',{timeZone:'Asia/Jerusalem',day:'numeric',month:'long',year:'numeric'}).formatToParts(d).forEach(x=>P[x.type]=x.value);
 const wd='אבגדהוש'[['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].indexOf(new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Jerusalem',weekday:'short'}).format(d))];
 return (wd=='ש'?'שבת':'יום '+wd+'׳')+' '+gem(+P.day)+' '+(HMN[P.month]||P.month)+(yr?' '+gem(+P.year%1000):'')}
function prayLines(t){const NL=String.fromCharCode(10),
 L=(t||'').split(NL).flatMap(l=>l.split('|')).map(l=>l.replace(/([0-2]?[0-9])[:.]([0-5][0-9])[0-9]/g,'$1:$2').replace(/[^א-ת0-9:.,'"״׳()– -]+/g,' ').replace(/ +/g,' ').replace(/^[^א-ת0-9]+|[^א-ת0-9)]+$/g,'').replace(/^[0-9] (?=[א-ת])/,'').replace(/^א(?=(מנחה|שחרית|ערבית|מוסף))/,'').trim()).filter(l=>l.length>2);
 const TM=/(^|[^0-9])([01]?[0-9]|2[0-3])[:.][0-5][0-9]/,P=/שחרית|מנחה|ערבית|קבלת שבת|ותיקין|נץ|הודו|קרבנות|קורבנות|שיר השירים|מניין|מנין|סליחות|תיקון חצות|ברכו/,
  RT=/רבינו תם|ר"ת|ר״ת/,X=/מוסף|קריאת התורה|צאת ה?שבת|יציאת ה?שבת|כניסת ה?שבת|הדלקת נרות|סוף זמן|זריחה|שקיעה|עלות השחר|חצות היום|שיעור|דרשה|סעודה|פלג/,AF=/אח"כ|אח״כ|מיד|לאחר|בהמשך/;
 const out=[];for(let i=0;i<L.length;i++){const l=L[i];if(RT.test(l))continue;const tm=TM.test(l),pr=P.test(l);
  if(pr&&(tm||/[0-9]/.test(l)||AF.test(l)))out.push(l);else if(tm&&!X.test(l)&&i>0&&P.test(L[i-1])&&!/[0-9]/.test(L[i-1])&&!RT.test(L[i-1]))out.push(L[i-1]+' '+l);
  else if(pr&&i+1<L.length&&TM.test(L[i+1])&&!P.test(L[i+1])&&!X.test(L[i+1])&&!RT.test(L[i+1])){out.push(l+' '+L[i+1]);i++;}}
 return [...new Set(out.map(l=>l.replace(/ (וקראת|עונג|תניא|מוסר|שיעור|גמרא|הלכה|דרשה|מו"ר|מו״ר|הרב|תהילים|תהלים).*$/,'').trim()).filter(l=>l.length>2))].join(NL)}
function badges(){const dt=$('dt');if(!dt)return;dt.querySelectorAll('[data-t]').forEach(b=>{const k=TK[b.dataset.t];if(!k)return;let c=b.querySelector('.cnt');const v=nNew(k);if(v){if(!c){c=document.createElement('span');c.className='cnt';b.appendChild(c)}c.textContent=v}else if(c)c.remove()})}
async function list(){badges();const n=s=>((ME[CK[KIND]]||[]).find(c=>c.status==s)||{}).n||0,inDash=!!$('sec'),m=$('sec')||document.getElementById('m');
 m.innerHTML=(inDash?'':'<div class="tabs" style="margin-bottom:10px">'+[['time','📣 זמני תפילות'],['syn','🕍 פרטי בתי כנסת'],['shiur','📚 שיעורים']].map(([k,l])=>'<button data-kd="'+k+'" class="'+(k==KIND?'on':'')+'">'+l+(nNew(k)?'<span class="cnt">'+nNew(k)+'</span>':'')+'</button>').join('')+'</div>')+(KIND=='shiur'?'<div class="hint" style="margin-bottom:8px">שיעורי תורה שנשלחו מהשטח – באישור הם מתעדכנים מיד בדף השיעורים.</div>':'')+(KIND=='syn'?'<div class="hint" style="margin-bottom:8px">תיקוני שם, כתובת ומיקום, בתי כנסת חסרים או שנסגרו – שנשלחו מדף בתי הכנסת.</div>':'')+'<div class="tabs" style="margin-bottom:10px">'+[['new','⏳ ממתינים'],['ok','✔ אושרו'],['no','✖ נדחו']].map(([s,l])=>'<button data-s="'+s+'" class="'+(s==ST?'on':'')+'">'+l+(s=='new'&&n('new')?'<span class="cnt">'+n('new')+'</span>':'')+'</button>').join('')+'</div>'+
  (ME.cities.length>1?'<select id="cf" style="margin-bottom:10px"><option value="">כל הערים</option><option value="batyam">בת ים</option><option value="holon">חולון</option></select>':'')+'<div id="l">טוען…</div>';
 m.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{ST=b.dataset.s;list()});m.querySelectorAll('[data-kd]').forEach(b=>b.onclick=()=>{KIND=b.dataset.kd;localStorage.setItem('fu_kind',KIND);ST='new';list()});if($('cf')){$('cf').value=CF;$('cf').onchange=()=>{CF=$('cf').value;list()}}
 const j=await api('/fu/admin/list?status='+ST+'&kind='+KIND),it=j.items.filter(x=>!CF||x.city==CF);
 $('l').innerHTML=it.length?'':'<div class="box hint" style="text-align:center">אין עדכונים '+(ST=='new'?'ממתינים 🎉':'')+'</div>';
 if(ST=='new'&&it.length>1){const bar=document.createElement('div');bar.className='acts';bar.style.marginBottom='12px';
  bar.innerHTML='<button class="pri" data-all="ok">✔ אישור הכל ('+it.length+')</button><button data-all="no">✖ דחיית הכל ('+it.length+')</button>';
  bar.querySelectorAll('[data-all]').forEach(b=>b.onclick=async()=>{const ok=b.dataset.all=='ok';
   if(!confirm((ok?'לאשר':'לדחות')+' את כל '+it.length+' העדכונים הממתינים'+(CF?' ב'+CN[CF]:'')+'?'))return;
   bar.querySelectorAll('button').forEach(x=>x.disabled=true);let n=0;
   for(const x of it){b.textContent='⏳ '+(++n)+'/'+it.length;await api('/fu/admin/set',{method:'POST',body:JSON.stringify({id:x.id,status:b.dataset.all,note:(ok?'אושר':'נדחה')+' במסגרת פעולה קבוצתית',apply:KIND=='syn'&&ok?parseSyn(x):KIND=='shiur'&&ok?readShiur(null,x):undefined})})}
   ME=await api('/fu/admin/me');list()});
  $('l').appendChild(bar)}
 for(const x of it){const d=document.createElement('div');d.className='card';const dt=new Date(x.ts);
  d.innerHTML='<div class="meta"><span>'+hdt(dt)+' '+dt.toLocaleTimeString('he-IL',{hour:'2-digit',minute:'2-digit'})+' · '+CN[x.city]+'</span><span>'+(x.name||x.contact?'👤 '+esc(x.name)+' '+(x.contact?'<a href="tel:'+esc(x.contact)+'" dir="ltr">'+esc(x.contact)+'</a>':''):'שולח אנונימי')+'</span></div>'+
   '<div class="syn">🕍 '+esc(x.syn||'לא צוין').split(' · ').join('<br>🕍 ')+'<span class="badge'+(x.auto?' a':'')+'">'+(x.auto?'זוהה אוטומטית':'צוין/נוסף ע״י השולח')+'</span></div>'+
   (()=>{const m=/^【(.+?)】/.exec(x.text||''),c=m?(m[1].startsWith('❌')?'c':m[1].startsWith('⏰')?'t':'n'):'',bt=m?(x.text||'').slice(m[0].length).trim():x.text;return (m?'<div class="utb '+c+'">'+esc(m[1])+'</div>':'')+(bt?'<div class="txt">'+esc(bt)+'</div>':'')})()+(x.link?'<div>🔗 <a href="'+esc(x.link)+'" target="_blank" rel="noopener" dir="ltr">'+esc(x.link)+'</a></div>':'')+(x.img?'<div class="im">⏳ טוען תמונה…</div>':'')+
   (x.ocr||x.img||(KIND=='time'&&x.text)?(()=>{const v=x.lines!=null?x.lines:prayLines(x.ocr||x.text);return '<div class="pl"><b>🧠 מה הבנתי '+(x.img||x.ocr?'מהתמונה':'מההודעה')+' – ומה ייכנס לעדכון'+(x.lines==null?' (זיהוי בסיסי)':'')+'</b><textarea class="plt" rows="'+Math.min(10,Math.max(3,v.split(String.fromCharCode(10)).length+1))+'" placeholder="לא זוהו זמני תפילה – אפשר להקליד כאן לפי התמונה">'+esc(v)+'</textarea>'+
  '<div class="acts" style="margin-top:4px"><button data-sv>💾 שמירת התיקון</button>'+(x.img||x.text?'<button data-ai>🤖 קריאה חוזרת</button>':'')+'<button data-clr>🗑️ מחיקת הטקסט</button><span class="hint svd"></span></div><div class="hint">רק שורות עם זמני תפילה מוצגות (בלי רבינו תם, צאת שבת, שיעורים וכו׳). אפשר לתקן, למחוק או להוסיף שורות – השורות האלה ישמשו לעדכון.</div>'+(KIND=='time'&&x.city=='batyam'?'<div class="prv"></div><div class="cur">⏳ בודק מה כתוב כרגע ברשימה…</div>':'')+'</div>'})():'')+
   (x.status!='new'?'<div class="hint">'+(x.status=='ok'?(KIND!='time'?'✔ אושר ועודכן באתר':'✔ אושר'):'✖ נדחה')+' ע״י '+esc(x.byname)+(x.note?' · '+esc(x.note):'')+'</div>':'')+
   (KIND=='syn'&&x.status!='ok'?synForm(x):'')+(KIND=='shiur'?shiurForm(x):'')+'<div class="acts"><input type="text" class="nt" placeholder="הערה (לא חובה)" value="'+esc(x.note)+'">'+(x.status!='ok'?'<button class="pri" data-a="ok">✔ אישור</button>':'')+(x.status!='no'?'<button data-a="no">✖ דחייה</button>':'')+(x.status!='new'?'<button data-a="new">↩ לממתינים</button>':'')+'</div>'+
   (x.city=='holon'&&x.status=='new'&&KIND=='time'?'<div class="hint" style="margin-top:6px">לעדכון הזמנים באתר: <a href="../holon/admin-44a3c8470f/" target="_blank">✏️ עורך חולון</a></div>':'');
  d.querySelectorAll('[data-a]').forEach(b=>b.onclick=async()=>{b.disabled=true;await api('/fu/admin/set',{method:'POST',body:JSON.stringify({id:x.id,status:b.dataset.a,note:d.querySelector('.nt').value,lines:d.querySelector('.plt')?d.querySelector('.plt').value:undefined,apply:KIND=='syn'&&b.dataset.a=='ok'?readApply(d,x):KIND=='shiur'&&b.dataset.a=='ok'?readShiur(d,x):undefined})});ME=await api('/fu/admin/me');list()});
  if(d.querySelector('.plt')){const ta=d.querySelector('.plt'),sv=async()=>{d.querySelector('.svd').textContent='⏳';await api('/fu/admin/set',{method:'POST',body:JSON.stringify({id:x.id,status:x.status,note:d.querySelector('.nt').value,lines:ta.value})});x.lines=ta.value;d.querySelector('.svd').textContent='✔ נשמר'};
   d.querySelector('[data-sv]').onclick=sv;if(d.querySelector('[data-ai]'))d.querySelector('[data-ai]').onclick=async()=>{const s=d.querySelector('.svd');s.textContent='⏳ קורא…';try{const j=await api('/fu/admin/ai',{method:'POST',body:JSON.stringify({id:x.id,store:true})});if(j.lines){ta.value=j.lines;x.lines=j.lines;s.textContent='✔ נקרא ונשמר'}else s.textContent='לא זוהו תפילות'}catch(e){s.textContent='הקריאה נכשלה – נסו שוב'}};d.querySelector('[data-clr]').onclick=()=>{if(confirm('למחוק את הטקסט שזוהה?')){ta.value='';sv()}};ta.oninput=()=>{d.querySelector('.svd').textContent='לא נשמר';if(x._cur)prv(d,x)}}
  $('l').appendChild(d);if(d.querySelector('.cur'))curFor(x).then(h=>{d.querySelector('.cur').innerHTML=h;prv(d,x)});if(KIND=='shiur'){const up=()=>{const p=d.querySelector('.shp');if(p)p.innerHTML=shiurPrev(readShiur(d,x))};d.querySelectorAll('[data-sh]').forEach(i=>i.oninput=i.onchange=up);up()}if(d.querySelector('[data-ap=op]'))d.querySelector('[data-ap=op]').value=parseSyn(x).op;
  if(x.img)api('/fu/admin/img?id='+x.id).then(r=>r.blob()).then(b=>{const u=URL.createObjectURL(b);d.querySelector('.im').innerHTML='<a href="'+u+'" target="_blank"><img src="'+u+'" alt="תמונה שנשלחה"></a>'})}}
﻿const TK={upd:'time',syn:'syn',shiur:'shiur'},TABS=()=>(ME.cities.includes('batyam')?[]:[['guide','🎬 הדרכה']]).concat([['stats','📊 סטטיסטיקה'],['upd','📣 עדכוני זמנים'],['syn','🕍 עדכוני בתי כנסת'],['shiur','📚 עדכוני שיעורים'],['links','🔗 קישורים']]);
function dash(){let cur=localStorage.getItem('dash_tab')||(ME.cities.includes('batyam')?'stats':'guide');if(!TABS().some(t=>t[0]==cur))cur='stats';
 m.innerHTML='<div class="tabs" id="dt" style="margin-bottom:14px">'+TABS().map(([k,l])=>'<button data-t="'+k+'" class="'+(k==cur?'on':'')+'">'+l+(TK[k]&&nNew(TK[k])?'<span class="cnt">'+nNew(TK[k])+'</span>':'')+'</button>').join('')+'</div><div id="sec"></div>';
 m.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{localStorage.setItem('dash_tab',b.dataset.t);dash()});
 ({stats,upd:()=>{KIND='time';ST='new';list()},syn:()=>{KIND='syn';ST='new';list()},shiur:()=>{KIND='shiur';ST='new';list()},links,guide})[cur]()}
function guide(){$('sec').innerHTML='<div class="box" style="text-align:center"><h2>🎬 סרטון הדרכה – לוח הניהול של חולון</h2><video controls playsinline preload="metadata" poster="guide-chen-poster.jpg" src="guide-chen.mp4" style="width:100%;max-width:400px;border-radius:14px;background:#000"></video>'+
 '<div style="text-align:right;margin-top:10px"><b>בקצרה:</b><ol style="margin:6px 0;padding-right:22px"><li><b>📣 עדכוני זמנים</b> – עדכונים שהציבור שלח על מנייני חולון. קוראים, מתקנים את השורות אם צריך, ומאשרים או דוחים.</li><li>אחרי אישור – מעדכנים את השעה ב<b>✏️ עורך חולון</b> (בלשונית קישורים).</li><li><b>🕍 עדכוני בתי כנסת</b> – תיקון שם, כתובת ומיקום. באישור זה מתעדכן באתר מיד.</li><li><b>📚 עדכוני שיעורים</b> – שיעור חדש, שינוי או ביטול. באישור זה מתעדכן בדף השיעורים מיד.</li><li><b>📊 סטטיסטיקה</b> – כמה נכנסו לאתר של חולון.</li></ol></div></div>'}
const PN={'/':'ימי החול','/shabbat/':'שבת','/minyan/':'מצא מניין','/batei-knesset/':'בתי כנסת','/shiurim/':'שיעורים','/holon/':'ימי החול','/holon/minyan/':'מצא מניין','/holon/batei-knesset/':'בתי כנסת','/holon/shiurim/':'שיעורים'},nf=x=>(x||0).toLocaleString('he-IL');
function tbl(h,rows){return '<table><tr>'+h.map(x=>'<th>'+x+'</th>').join('')+'</tr>'+rows.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</table>'}
function hoursHtml(j){const H=Array.from({length:24},(_,h)=>{const x=(j.hours||[]).find(y=>y.hour==h)||{};return x.visits||0}),tot=H.reduce((a,b)=>a+b,0);
 if(!tot)return '<h2>לפי שעה ביום</h2><p class="hint">הספירה לפי שעות התחילה עכשיו – הנתונים יופיעו כאן אחרי הכניסות הראשונות.</p>';
 const mx=Math.max(...H),hh=h=>String(h).padStart(2,'0')+':00',rg=h=>hh(h)+'–'+hh((h+1)%24),ord=H.map((v,h)=>[v,h]);
 const top=ord.slice().sort((a,b)=>b[0]-a[0]).slice(0,3).map(x=>x[1]),low=ord.slice().sort((a,b)=>a[0]-b[0]||a[1]-b[1]).slice(0,3).map(x=>x[1]);
 const cols=H.map((v,h)=>'<div class="'+(top.includes(h)?'pk':low.includes(h)?'lo':'')+'" title="'+rg(h)+': '+nf(v)+' כניסות ('+Math.round(v*100/tot)+'%)"><b>'+(v?nf(v):'')+'</b><i style="height:'+Math.round(v*100/mx)+'%"></i></div>').join('');
 const lbl=H.map((v,h)=>'<span>'+(h%3==0?h:'')+'</span>').join('');
 return '<h2>לפי שעה ביום</h2><div class="hrs" dir="ltr">'+cols+'</div><div class="hl" dir="ltr">'+lbl+'</div>'+
  '<div class="hsum">🔵 <b>הכי הרבה כניסות:</b> '+top.map(h=>'<span dir="ltr">'+rg(h)+'</span> ('+nf(H[h])+')').join(' · ')+'<br>🟡 <b>הכי מעט:</b> '+low.map(h=>'<span dir="ltr">'+rg(h)+'</span> ('+nf(H[h])+')').join(' · ')+'</div>'+
  '<p class="hint">כניסות לפי שעון ישראל, בתקופה שנבחרה'+(j.hoursFirst?' (הספירה לפי שעות החלה ב־'+hdt(new Date(j.hoursFirst+'T12:00:00+02:00'))+')':'')+'.</p>'}
async function stats(){const s=$('sec'),d=localStorage.getItem('dash_d')||'30';
 s.innerHTML='<div class="bar"><label>תקופה: <select id="d" style="width:auto"><option value="1">היום</option><option value="7">7 ימים</option><option value="30">30 יום</option><option value="90">90 יום</option><option value="365">שנה</option></select></label> <button id="rf">🔄 רענון</button></div><div id="so">טוען…</div>';
 $('d').value=d;$('d').onchange=()=>{localStorage.setItem('dash_d',$('d').value);stats()};$('rf').onclick=stats;
 const j=await api('/fu/admin/stats?d='+d),e=j.ever,p=j.period;
 const fd=x=>hdt(new Date(x+'T12:00:00+02:00'));
 const uv=x=>Math.max(x.newv||0,x.ret2||0),pz=v=>Math.max(0,v||0),fq=x=>[['פעם אחת',pz(uv(x)-(x.ret2||0))],['2 עד 3 פעמים',pz((x.ret2||0)-(x.ret4||0))],['4 עד 10 פעמים',pz((x.ret4||0)-(x.ret11||0))],['11 פעמים ומעלה',pz(x.ret11)]];
 const cards=a=>'<div class="cards">'+a.map(([v,l])=>'<div class="sc"><b>'+nf(v)+'</b><span>'+l+'</span></div>').join('')+'</div>';
 $('so').innerHTML='<h2>מאז תחילת הספירה'+(e.first?' ('+fd(e.first)+')':'')+'</h2>'+cards([[uv(e),'נכנסו (מבקרים שונים)'],[e.ret2,'נכנסו יותר מפעם אחת'],[e.visits,'כניסות'],[e.home,'כניסות ממסך הבית']])+
  '<h2>בתקופה שנבחרה</h2>'+cards([[p.visits,'כניסות'],[p.newv,'מבקרים חדשים'],[p.ret2,'חזרו לביקור שני'],[p.pageviews,'צפיות בדפים']])+
  '<h2>לפי יום</h2>'+tbl(['תאריך','כניסות','מבקרים שונים','מתוכם חדשים','צפיות'],j.daily.map(x=>[fd(x.day),nf(x.visits),nf(x.uniq),nf(x.newv),nf(x.pageviews)]))+
  hoursHtml(j)+
  '<h2>כמה פעמים נכנס כל מבקר</h2>'+tbl(['מספר כניסות','מבקרים'],fq(e).map(([l,v])=>[l,nf(v)]))+
  '<h2>לפי דף</h2>'+tbl(['עיר','דף','צפיות'],j.pages.map(x=>[x.city=='holon'?'חולון':'בת ים',PN[x.path]||x.path,nf(x.views)]))+
  '<p class="hint">נשמרים רק מספרים מצטברים – בלי IP ובלי מזהה. כניסות מהדפדפן הזה לא נספרות. מי שנכנס מטלפון וממחשב ייספר כשניים.</p>'}
function links(){const L=!ME.cities.includes('batyam')?[['🌐 האתר – חולון',[['ימי החול','../holon/'],['בתי כנסת','../holon/batei-knesset/'],['מצא מניין','../holon/minyan/'],['📚 שיעורים','../holon/shiurim/']]],
  ['📣 טפסי עדכון (לשליחה לגבאים)',[['זמני תפילות','../update/?c=holon'],['פרטי בית כנסת','../syn-update/?c=holon'],['שיעור תורה','../shiur-update/?c=holon']]],
  ['🛠️ ניהול',[['✏️ עורך זמני חולון','../holon/admin-44a3c8470f/'],['🎬 סרטון הדרכה לאתר','../guide/']]]]:[['🌐 האתר',[['בת ים – ימי החול','../'],['שבת','../shabbat/'],['📚 שיעורים','../shiurim/'],['חולון','../holon/'],['📣 טופס עדכון מהשטח','../update/'],['🕍 טופס עדכון בית כנסת','../syn-update/'],['✍️ טופס עדכון שיעור','../shiur-update/'],['📅 לוחות','../luach/'],['🎬 הדרכה','../guide/']]],
  ['🛠️ ניהול',[['✏️ עורך חולון (חן)','../holon/admin-44a3c8470f/'],['🗂️ לוח הניהול של חן','../manage/']]],
  ['⚙️ שירותים',[['GitHub – קוד האתר','https://github.com/MichaelBerrebi/tefilot-batyam'],['GitHub Actions','https://github.com/MichaelBerrebi/tefilot-batyam/actions'],['Cloudflare – שרת ומסד נתונים','https://dash.cloudflare.com/']]]];
 const ios=/iPhone|iPad|iPod/.test(navigator.userAgent)||(navigator.platform=='MacIntel'&&navigator.maxTouchPoints>1);
 $('sec').innerHTML='<div class="box"><h2>📲 קיצור דרך לטלפון</h2><p style="margin:0 0 6px">כדי לפתוח את לוח הניהול בלחיצה אחת, כמו אפליקציה:</p>'+(BIP?'<button class="pri" id="inst">📲 הוספה למסך הבית</button>':'')+
  '<ul style="margin:6px 0;padding-right:20px"><li><b>אנדרואיד (Chrome):</b> פותחים את הדף הזה בטלפון ← תפריט <b>⋮</b> למעלה ← <b>הוספה למסך הבית</b> (או "התקנת אפליקציה").</li><li><b>אייפון (Safari):</b> פותחים את הדף ב-Safari ← כפתור השיתוף <b>⬆️</b> למטה ← <b>הוסף למסך הבית</b> ← הוסף.</li></ul><div class="hint">הכניסה נשמרת בטלפון – לא צריך להקליד סיסמה בכל פעם. הקישור לדף: <span dir="ltr" style="user-select:all">'+esc(location.href.split('#')[0])+'</span></div></div>'+
  L.map(([h,a])=>'<div class="box"><h2>'+h+'</h2><div class="chips">'+a.map(([l,u])=>'<a class="lk" href="'+u+'" target="_blank" rel="noopener">'+l+'</a>').join('')+'</div></div>').join('');
 if($('inst'))$('inst').onclick=async()=>{BIP.prompt();await BIP.userChoice;BIP=null;links()}}
const h=new URLSearchParams(location.hash.slice(1));if(h.get('u')&&h.get('i'))setup(h.get('u'),h.get('i'));else if(T)load().catch(()=>{});else login();
</script></body></html>'''

data = json.dumps(DATA, ensure_ascii=False)
(S / 'update').mkdir(exist_ok=True); (S / 'manage').mkdir(exist_ok=True)
(S / 'update' / 'index.html').write_text(UPDATE.replace('__CSS__', CSS), encoding='utf-8')
(S / 'syn-update').mkdir(exist_ok=True)
(S / 'syn-update' / 'index.html').write_text(SYNUPD.replace('__CSS__', CSS).replace('__W__', W).replace('__DATA__', data), encoding='utf-8')
(S / 'update' / 'fu.js').write_text(FUJS.replace('__W__', W).replace('__DATA__', data), encoding='utf-8')
(S / 'manage' / 'index.html').write_text(MANAGE.replace('__ICON__', 'holon').replace('__APPT__', 'ניהול חולון').replace('__CSS__', CSS).replace('__W__', W).replace('__DATA__', '0').replace('__FULL__', 'true').replace('ניהול עדכונים מהשטח', 'לוח ניהול – זמני תפילות'), encoding='utf-8')
DASH = 'ctl-9e4b71d0c3a8'  # unlisted owner dashboard (stats + field updates + links); the data itself is protected by the server login
(S / DASH).mkdir(exist_ok=True)
(S / DASH / 'index.html').write_text(MANAGE.replace('__ICON__', 'batyam').replace('__APPT__', 'לוח בקרה').replace('__CSS__', CSS).replace('__W__', W).replace('__DATA__', '0').replace('__FULL__', 'true').replace('ניהול עדכונים מהשטח', 'לוח בקרה – זמני תפילות').replace('🗂️ ', '🛡️ '), encoding='utf-8')
def adm_manifest(d, name, short, icon):
    (S / d / 'manifest.webmanifest').write_text(json.dumps({'name': name, 'short_name': short, 'start_url': './', 'scope': './', 'display': 'standalone', 'background_color': '#0b1f4d', 'theme_color': '#0b1f4d', 'lang': 'he', 'dir': 'rtl',
        'icons': [{'src': f'../icons/{icon}-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': f'../icons/{icon}-512.png', 'sizes': '512x512', 'type': 'image/png'}, {'src': f'../icons/{icon}-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, ensure_ascii=False, indent=1), encoding='utf-8')
adm_manifest('manage', 'לוח ניהול – תפילות חולון', 'ניהול חולון', 'holon')
adm_manifest(DASH, 'לוח בקרה – זמני תפילות', 'לוח בקרה', 'batyam')
print('update + manage built ·', {k: len(v) for k, v in DATA.items()})

# ---------- calendars (לוחות שנה) + "more" hub + tutorial page
# url=None → shown as "coming soon" until a verified link is added.
LUACH = [
    ('🏫', 'אתר ישיבה', 'לוח שנה עברי-לועזי, זמני היום ושבתות לפי עיר', [('לוח שנה', 'https://www.yeshiva.org.il/calendar'), ('זמני שבתות – בת ים', 'https://www.yeshiva.org.il/calendar/shabatot?place=%D7%91%D7%AA%20%D7%99%D7%9D')]),
    ('🕯️', 'לוח אור החיים', 'הלוח שלפיו מחושבים הזמנים באתר (ת"א והסביבה)', [('זמני היום – תל אביב', 'https://maor.orhachaim.org/?cal_city=IL-Tel%20Aviv'), ('לוח שנה', 'https://orhachaim.co.il/%D7%9C%D7%95%D7%97-%D7%A9%D7%A0%D7%94/')]),
    ('📜', 'כסא רחמים', 'לוח השנה של ישיבת כסא רחמים', [('לוח שנה תשפ״ו', 'https://ykr.org.il/%D7%9C%D7%95%D7%97-%D7%A9%D7%A0%D7%94-%D7%AA%D7%A9%D7%A4%D7%95/')]),
    ('🌌', 'חזון שמים', 'זמני היום בהלכה ולוחות שנה', [('לאתר חזון שמים', 'https://sky-view.co.il/')]),
    ('📖', 'עיתים לבינה', 'לוח השנה העברי וזמני היום', [('זמני היום', 'https://itimlabina.co.il/calendar/daily')]),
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
video{display:block;margin:0 auto;width:auto;max-width:100%;max-height:calc(100vh - 70px);max-height:calc(100dvh - 70px);border-radius:14px;background:#000;box-shadow:0 1px 6px rgba(0,0,0,.2)}</style></head><body>
<div class="top"><a href="../" id="back">→ חזרה לאתר</a><span>__T__</span></div><main>__B__</main>
<script>try{if(localStorage.getItem('fu_city')=='holon'||/holon/.test(document.referrer))document.getElementById('back').href='../holon/'}catch(e){}</script></body></html>'''
def page(d, title, body):
    (S / d).mkdir(exist_ok=True)
    (S / d / 'index.html').write_text(PAGE.replace('__CSS__', CSS).replace('__T__', title).replace('__B__', body), encoding='utf-8')

page('luach', '📅 לוחות שנה וזמנים', '<h1>📅 לוחות שנה וזמני היום</h1><div class="sub">קישורים ללוחות המקובלים – לבדיקת זמני היום, שבתות וחגים.</div>' + luach_html())
page('more', '☰ עוד', '<h1>☰ עוד באתר</h1>'
     '<a class="tile" href="../update/">📣 עדכון מהשטח<small>ראיתם מודעה או שינוי בזמני מניין? שלחו טקסט, קישור או תמונה</small></a>'
     '<a class="tile" href="../shiurim/">📚 שיעורי תורה<small>שיעורים, כוללים ודרשות בבתי הכנסת – בחול ובשבת</small></a>'
     '<a class="tile" href="../shiur-update/">✍️ עדכון שיעור תורה<small>שיעור חדש, שינוי בשעה או שיעור שבוטל</small></a>'
     '<a class="tile" href="../syn-update/">🕍 עדכון פרטי בית כנסת<small>תיקון שם, כתובת או מיקום · בית כנסת חסר או שנסגר</small></a>'
     '<a class="tile" href="../luach/">📅 לוחות שנה וזמנים<small>ישיבה, אור החיים, כסא רחמים, חזון שמים, עיתים לבינה</small></a>'
     '<a class="tile" href="../guide/">🎬 סרטון הדרכה<small>איך משתמשים באתר – סרטון קצר עם הסבר קולי</small></a>'
     '<a class="tile" href="https://chat.whatsapp.com/LafdzzRMqi34JExc8g8ijt" target="_blank" rel="noopener">💬 הצטרפות לקבוצת הוואטסאפ<small>עדכוני זמני תפילות ושאלות בקבוצה</small></a>'
     '<a class="tile" href="https://whatsapp.com/channel/0029VaEn5iG8aKvRUgzsKo2m" target="_blank" rel="noopener">📢 ערוץ העדכונים בוואטסאפ<small>קבלת הפרסומים השבועיים ישירות לטלפון</small></a>')
page('guide', '🎬 הדרכה', '<h1>🎬 איך משתמשים באתר</h1><div class="sub">סרטון קצר עם הסבר קולי שמראה את כל האפשרויות באתר 🔊</div>'
     '<video controls playsinline preload="metadata" poster="guide-poster.jpg" src="guide.mp4"></video>'
     '<div class="box" style="margin-top:12px"><h2>בקצרה</h2><ul style="margin:0;padding-right:20px"><li><b>🗓️ ימי החול / 🕯️ שבת</b> – כל המניינים בעיר לפי שעה</li><li><b>🔎 מצא מניין</b> – המניינים הקרובים לפי השעה עכשיו + זמני היום</li><li><b>🕍 בתי כנסת</b> – רשימה ומפה, כולל סינון מניינים קרובים</li><li><b>📍 בחירת עיר</b> – בת ים או חולון</li><li><b>📲 למסך הבית</b> – הוספת האתר כאפליקציה בטלפון</li><li><b>📣 עדכון</b> – שליחת עדכון על זמני מניין</li></ul></div>')
print('luach + more + guide pages built')