# Builds site/minyan/index.html: interactive "אני מחפש מניין" finder from the weekday TXT.
import re, json, pathlib, sys
dsrc=open('prayer-design/render-synagogue-directory.py',encoding='utf-8').read().split('\n')
ns={}; exec('\n'.join(dsrc[:dsrc.index(']')+1]),ns)
def base(n): return re.sub(r'\s*\(.*?\)','',n).replace('"','').replace("'",'').strip()
ADDR={}
for n,st,num,note,_ in ns['D']:
    ADDR.setdefault(base(n),(st+' '+num).strip())
ALIAS={'אוהל מרן':'אהל מרן'}
def addr(n):
    b=base(ALIAS.get(n,n))
    if b in ADDR: return ADDR[b]
    for k,v in ADDR.items():
        if b and (k.startswith(b) or b.startswith(k)) and min(len(k),len(b))>=4: return v
    return ''
def split_items(t):
    res=[];d=0;cur=''
    for ch in t:
        if ch=='(':d+=1
        if ch==')':d-=1
        if ch==',' and d==0: res.append(cur.strip());cur=''
        else: cur+=ch
    if cur.strip(): res.append(cur.strip())
    return res

source=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'weekdays-shemot.txt')
import rangearrow
DAYL={'א':0,'ב':1,'ג':2,'ד':3,'ה':4,'ו':5}
DAYW={'ראשון':0,'שני':1,'שלישי':2,'רביעי':3,'חמישי':4,'שישי':5}
def days_of(x):
    # days a minyan runs (0=Sun..5=Fri), from notes like "א'–ה'", "יום ו'", "שני, חמישי", "א', ג', ד'"
    m=re.search(r"([א-ו])'\s*[–-]\s*([א-ו])'",x)
    if m: return list(range(DAYL[m.group(1)],DAYL[m.group(2)]+1))
    m=re.search(r"יום ([א-ו])'",x)
    if m: return [DAYL[m.group(1)]]
    w=[DAYW[k] for k in re.findall(r'(?<![א-ת])(ראשון|שני|שלישי|רביעי|חמישי|שישי)(?![א-ת])',x)]
    if w and 'בימי' not in x: return sorted(set(w))
    l=re.findall(r"(?<![א-ת])([א-ו])'(?=[,\s)–]|$)",x)
    if len(l)>=2: return sorted(set(DAYL[c] for c in l))
    return None
src=rangearrow.strip(source.read_text(encoding='utf-8').replace('\r\n','\n'))
title=re.sub(r'[✨*]','',src.split('\n')[0]).strip()
def relspec(label):
    # minyanim set relative to a zman: recomputed on the page from the daily Or HaChaim times
    m=re.search(r"(?:כ-)?(\d+) דק' לפני הנץ",label)
    if m: return ['netz',-int(m.group(1)),re.sub(r'\s*\(.*\)$','',label).strip()]
    if 'עם הנץ' in label: return ['netz',0,'עם הנץ']
    if 'בצאת הכוכבים' in label: return ['tzet',0,'בצאת הכוכבים']
    m=re.search(r"\(((?:כ-)?(\d+) דק' (לפני|אחרי) השקיעה|כחצי שעה לפני השקיעה)\)",label)
    if m: return ['shkia',(-30 if 'כחצי שעה' in m.group(1) else int(m.group(2))*(-1 if m.group(3)=='לפני' else 1)),m.group(1)]
    return None
def tm(s):
    h,m=s.split(':'); return int(h)*60+int(m)
netz=tm(re.search(r'נץ: (\d\d:\d\d)',src).group(1))

CATS=[('sh_netz','שחרית בנץ'),('sh_fixed','שחרית בשעה קבועה'),('mi_gedola','מנחה גדולה'),
      ('mi_plag','מנחה בפלג המנחה'),('mi_shkia','מנחה סמוך לשקיעה'),('ar_plag','ערבית בפלג המנחה'),
      ('ar_tzet','ערבית בזמנה / בצאת הכוכבים'),('ar_late','ערבית מאוחרת')]
SUB={'בהנץ החמה':'sh_netz','בשעות קבועות':'sh_fixed','מנחה גדולה':'mi_gedola','מנחה בפלג המנחה':'mi_plag',
     'מנחה קטנה':'mi_shkia','בפלג המנחה':'ar_plag','אחרי הפלג ולפני השקיעה':'ar_plag',
     'בשקיעה ולאחריה':'ar_tzet','בזמנה':'ar_tzet','ערבית מאוחרת':'ar_late'}
entries={k:[] for k,_ in CATS}
cat=None; last=None
for line in src.split('\n'):
    s=line.strip()
    if s.startswith('📌'): break
    m=re.match(r'^\*([^*]+?):?\*(?:\s*\(.*\))?$',s)
    if m:
        cat=SUB.get(m.group(1).strip().rstrip(':')); last=None; continue
    if not cat or not s or s.startswith('ℹ️'): continue
    for seg in s.lstrip('• ').split(' | '):
        mm=re.match(r'^(\d\d:\d\d(?:\s*[–/]\s*\d\d:\d\d)*(?:\s*\([^)]*\))?):?\s+(.*)$',seg)
        if mm: label,rest=mm.group(1),mm.group(2)
        elif ': ' in seg: label,rest=seg.split(': ',1)
        else: continue
        times=re.findall(r'\d\d:\d\d',label)
        rel=re.match(r"(?:כ-)?(\d+) דק' לפני הנץ",label)
        if rel: t=netz-int(rel.group(1))
        elif 'עם הנץ' in label: t=netz
        elif times: t=tm(times[0])
        elif 'מנחה' in label: t=None
        else: t=last if last is not None else 0
        if t is not None and t<180: t+=1440
        if t is not None: last=t
        # "23:05 / 00:05" = two separate minyanim (a "–" range is the weekly drift of one minyan)
        slots=[(tm(x)+(1440 if tm(x)<180 else 0),x) for x in times] if '/' in label and len(times)>1 else [(t,label.strip())]
        for it,(t,lab) in [(i,sl) for i in split_items(rest) for sl in slots]:
            upd='🔄' in it or '*' in it
            it=it.replace('🔄','').replace('*','').strip()
            m2=re.match(r'^(.*?)\s*\((.*)\)$',it)
            n,x=(m2.group(1),m2.group(2)) if m2 else (it,'')
            e={'t':t,'label':lab,'name':n,'note':x,'addr':addr(n),'upd':upd}
            dd=days_of(x)
            if dd is not None: e['days']=dd
            rl=relspec(label) if len(slots)==1 else None
            if rl: e['rel']=rl
            entries[cat].append(e)
mincha={}
for k in ('mi_gedola','mi_plag','mi_shkia'):
    for e in entries[k]: mincha[base(e['name'])]=e['t']
for k in entries:
    for e in entries[k]:
        if e['t'] is None:
            e['t']=mincha.get(base(e['name']),0)
            if 'מנחה של' not in e['label']: e['label']='מיד אחרי מנחה של '+'%02d:%02d'%(e['t']//60,e['t']%60)
for k in entries: entries[k].sort(key=lambda e:(e['t'],e['name']))
# ערבית בזמנה – עד 19:00; ערבית מאוחרת – מ-19:00 והלאה
LATE=19*60
pool=entries['ar_tzet']+entries['ar_late']
entries['ar_tzet']=[e for e in pool if e['t']<LATE]
entries['ar_late']=[e for e in pool if e['t']>=LATE]
for k in ('ar_tzet','ar_late'): entries[k].sort(key=lambda e:(e['t'],e['name']))
import datetime, orhachaim
_today=datetime.date.today()
data={'title':title,'z':orhachaim.table(_today-datetime.timedelta(days=1),16),'cats':[{'id':k,'name':v,'items':entries[k]} for k,v in CATS if entries[k]]}

page='''<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>אני מחפש מניין – בת ים</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
html{background:#b8c9d5}
body{font-family:"Segoe UI",Arial,sans-serif;max-width:760px;margin:0 auto;padding:16px;color:#1d2b3a}
h1{font-size:26px;text-align:center;color:#0d3b66;margin:6px 0 2px}
.sub{text-align:center;font-size:14px;color:#3c5266;margin-bottom:14px}
.panel{background:#d7e2ea;border-radius:14px;padding:14px;box-shadow:0 2px 6px rgba(0,0,0,.12)}
select{width:100%;font-size:20px;padding:12px;border-radius:10px;border:2px solid #0d3b66;background:#fff;color:#0d3b66;font-weight:600}
.now{font-size:14px;color:#3c5266;margin-top:8px;text-align:center}
#res{margin-top:14px}
.grp{background:#fff;border-radius:12px;margin-bottom:10px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.1)}
.gt{background:#0d3b66;color:#fff;font-weight:700;font-size:19px;padding:8px 12px;display:flex;justify-content:space-between;align-items:center}
.gt .tag{font-size:13px;background:#f4c430;color:#222;border-radius:20px;padding:2px 10px}
.past{opacity:.5}.past .gt{background:#6b7c8c}
ul{list-style:none;padding:6px 12px}
li{padding:6px 0;border-bottom:1px solid #e3e9ee;font-size:17px}
li:last-child{border-bottom:0}
.n{font-weight:700}.u{background:#fff3a0;border-radius:4px;padding:0 3px}
.ad{color:#5a6f82;font-size:14px}.x{color:#2d4a63;font-size:14px;display:block}
.empty{text-align:center;padding:20px;color:#3c5266}
.nav{display:flex;gap:8px;justify-content:center;margin-top:16px;flex-wrap:wrap}
.nav a{background:#0d3b66;color:#fff;text-decoration:none;padding:8px 14px;border-radius:20px;font-size:15px}
.zm{background:#0d3b66;color:#fff;border-radius:14px;padding:12px 14px;margin-bottom:12px;box-shadow:0 2px 6px rgba(0,0,0,.15)}
.zm .zd{font-size:16px;font-weight:700;color:#fde68a;margin:-2px 0 6px}.zm .zh{font-size:19px;font-weight:800;color:#0d3b66;background:#f4c430;margin:-12px -14px 8px;padding:9px 14px;border-radius:14px 14px 0 0;display:flex;justify-content:space-between;align-items:center}.zm .clk{font-size:26px;font-weight:800;direction:ltr;background:#0d3b66;color:#f4c430;border-radius:8px;padding:0 10px;line-height:1.3}.zm .bl{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}
.zm .zr{display:flex;justify-content:space-between;align-items:center;padding:5px 0;border-top:1px solid rgba(255,255,255,.15);font-size:18px}
.zm .zr:first-of-type{border-top:0}
.zm .zt{display:flex;align-items:baseline;gap:8px;direction:rtl}.zm .ztm{font-weight:700;font-size:21px;color:#f4c430;direction:ltr;min-width:3em;text-align:left}
.zm .zr.done{opacity:.5}.zm .zr.done .ztm{color:#fff}
.zm .za{font-size:14px;font-weight:400;color:#cfe0ee}.zm .zn{font-size:13px;color:#cfe0ee;text-align:center;margin-top:6px}.info{background:#fff4e0;border-right:5px solid #e07a1f;border-radius:12px;padding:12px 14px;margin-top:16px;font-size:16px;line-height:1.6;box-shadow:0 1px 3px rgba(0,0,0,.1)}.info .ih{font-weight:700;font-size:19px;color:#b3540f;margin-bottom:4px}.info p+p{margin-top:6px}.topnav{display:flex;gap:8px;justify-content:center;padding:8px;background:#0b1f4d;flex-wrap:wrap;margin:-16px -16px 12px}.topnav a{color:#fde68a;text-decoration:none;font-weight:800;padding:4px 14px;border-radius:20px;border:1px solid #fde68a55;font-size:15px}.topnav a.on{background:#fde68a;color:#0b1f4d}.foot{text-align:center;font-size:12px;color:#3c5266;margin-top:10px}
</style></head><body>
<div class="topnav">__CITY____WK__<a href="../batei-knesset/">🕍 בתי כנסת</a><a class="on" href="./">🔎 מצא מניין</a></div>
<h1>🕍 אני מחפש מניין</h1>
<div class="sub" id="ttl"></div>
<div class="zm" id="zm"></div>
<div class="panel">
<select id="sel"><option value="">אני מחפש מניין…</option></select>
<div class="now" id="now"></div>
</div>
<div id="res"></div>
<div class="info" id="shovavim"><div class="ih">🔥 השובבי"ם ת"ת</div>
<p>ימי <b>שובבי"ם ת"ת</b> (ראשי תיבות של שמות, וארא, בא, בשלח, יתרו, משפטים, תרומה ותצוה).</p>
<p>רומז לפסוק ״שׁוּבוּ בָּנִים שׁוֹבָבִים״ (ירמיהו ג, כב).</p>
<p>ימים אלו מסוגלים לתשובה ולתיקון פגם היסוד, לכן נוהגים להרבות בהם בתורה, בתפילה ובצדקה.</p>
<p>יש הנוהגים בתעניות ובתיקונים מיוחדים, לפי כוחו ויכולתו.</p></div>
<div class="foot">יש לוודא את הזמנים מול בית הכנסת · הזמנים מתעדכנים לפי ההודעות שמתקבלות</div>
<script>
const D=__DATA__;const DOW=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].indexOf(new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Jerusalem',weekday:'short'}).format(new Date(Date.now()-3*36e5))),TOM=DOW==5?0:(DOW+1)%7,okd=(i,d)=>!i.days||i.days.includes(d),FRI=['sh_netz','sh_fixed','mi_gedola'],its=(c,d)=>(d==6||(d==5&&!FRI.includes(c.id)))?[]:c.items.filter(i=>okd(i,d)),TOMN=DOW==5?'ליום ראשון':'למחר';
const E=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function nowMin(){const p=new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Jerusalem',hour:'2-digit',minute:'2-digit',hour12:false}).format(new Date()).split(':');let m=+p[0]*60+ +p[1];if(m<180)m+=1440;return m;}
const hm=m=>{m%=1440;return String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0')};
function order(){const n=nowMin();return D.cats.filter(c=>its(c,DOW).length||its(c,TOM).length).map(c=>{const a=its(c,DOW),ts=(a.length?a:its(c,TOM)).map(i=>i.t),none=!a.length;return{c,none,start:Math.min(...ts),end:none?-1:Math.max(...ts)}})
 .sort((a,b)=>((a.end<n)-(b.end<n))||(a.start-b.start)).map(x=>({...x,past:x.end<n,live:x.start<=n&&x.end>=n}));}
const ZK=['alot','netz','shkia','tzet','shma_mga','shma_gra','tefila'];
function dkey(off){const n=new Date(),p=new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Jerusalem',hour:'2-digit',hour12:false}).format(n);
 const [y,m,d]=ymdIL(new Date(n.getTime()+((+p<3?-1:0)+(off||0))*864e5));return y+'-'+String(m).padStart(2,'0')+'-'+String(d).padStart(2,'0');}
const tmin=s=>{const [h,m]=s.split(':').map(Number);return h*60+m};
function applyZ(){const z0=(D.z||{})[dkey()],z1=(D.z||{})[dkey(1)],n=nowMin();if(!z0)return;let ch=false;
 for(const c of D.cats){for(const i of c.items){if(!i.rel)continue;const [k,off,txt]=i.rel;let t=tmin(z0[k])+off;
   if(k=='netz'&&t<n&&z1)t=tmin(z1[k])+off;if(t<180)t+=1440;
   const lb=k=='netz'?txt+' ('+hm(t)+')':k=='tzet'?txt+' ('+hm(t)+')':hm(t)+' ('+txt+')';if(i.t!=t||i.label!=lb){i.t=t;i.label=lb;ch=true;}}
  if(ch)c.items.sort((a,b)=>a.t-b.t||a.name.localeCompare(b.name,'he'));}}
function fill(){const sel=document.getElementById('sel'),v=sel.value;sel.length=1;
 for(const o of order()){const op=document.createElement('option');op.value=o.c.id;
  op.textContent=o.c.name+' (\u2066'+hm(o.start)+(o.end>o.start?'–'+hm(o.end):'')+'\u2069)'+(o.live?' · עכשיו':o.past?' · '+TOMN:'');sel.appendChild(op);}
 sel.value=v;nowLine();}
function nowLine(){document.getElementById('now').textContent='השעה עכשיו '+hm(nowMin())+' · הרשימה מסודרת לפי מה שקרוב עכשיו';}
function show(scroll){const id=document.getElementById('sel').value,res=document.getElementById('res');
 if(!id){res.innerHTML='';return;}const c=D.cats.find(x=>x.id==id),n=nowMin();const grp=L=>{const g=[];for(const i of L){let last=g[g.length-1];if(!last||last.label!=i.label){last={label:i.label,t:i.t,items:[]};g.push(last);}last.items.push(i);}return g};
 let g=grp(its(c,DOW));const allPast=g.every(x=>x.t<n);if(allPast)g=grp(its(c,TOM));let nextDone=false;res.innerHTML=g.filter(x=>allPast||x.t>=n).map(x=>{const past=x.t<n&&!allPast;let tag='';if(!past&&!nextDone){tag='<span class="tag">הבא בתור</span>';nextDone=true;}
  return '<div class="grp'+(past?' past':'')+'"><div class="gt"><span>'+E(x.label)+'</span>'+tag+'</div><ul>'+
  x.items.map(i=>'<li><span class="n'+(i.upd?' u':'')+'">'+E(i.name)+'</span>'+(i.addr?' <span class="ad">'+E(i.addr)+'</span>':'')+(i.note?'<span class="x">'+E(i.note)+'</span>':'')+'</li>').join('')+'</ul></div>';}).join('')||'<div class="empty">אין מניינים</div>';
 if(allPast)res.insertAdjacentHTML('afterbegin','<div class="empty">'+(DOW==6?'היום שבת':DOW==5&&!FRI.includes(c.id)?'היום ערב שבת':'כל המניינים בקטגוריה זו כבר התקיימו היום')+' – אלה הזמנים '+TOMN+(DOW>=5?'.<br>זמני התפילות לשבת (כולל מנחה וערבית של ערב שבת) מופיעים בנפרד'+(location.pathname.includes('/holon/')?'':' – <a href="../shabbat/">בעמוד השבת</a>'):'')+'</div>');
 if(scroll)document.querySelector('.panel').scrollIntoView({behavior:'smooth',block:'start'});}
const LAT=32.017,LON=34.75,R=Math.PI/180;
function ymdIL(d){const p=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Jerusalem',year:'numeric',month:'2-digit',day:'2-digit'}).format(d).split('-');return [+p[0],+p[1],+p[2]];}
function sunEv(y,m,d,alt,rise){const J0=Date.UTC(y,m-1,d)/864e5+2440587.5;let t=12;
 for(let k=0;k<3;k++){const T=(J0+t/24-2451545)/36525;const L0=(280.46646+T*(36000.76983+0.0003032*T))%360,M=357.52911+T*(35999.05029-0.0001537*T),e=0.016708634-T*(0.000042037+0.0000001267*T),Mr=M*R;
  const C=Math.sin(Mr)*(1.914602-T*(0.004817+0.000014*T))+Math.sin(2*Mr)*(0.019993-0.000101*T)+Math.sin(3*Mr)*0.000289,om=125.04-1934.136*T,lam=L0+C-0.00569-0.00478*Math.sin(om*R);
  const eps=23+(26+(21.448-T*(46.815+T*(0.00059-T*0.001813)))/60)/60+0.00256*Math.cos(om*R),dec=Math.asin(Math.sin(eps*R)*Math.sin(lam*R)),yy=Math.tan(eps*R/2)**2,L=L0*R;
  const E=4/R*(yy*Math.sin(2*L)-2*e*Math.sin(Mr)+4*e*yy*Math.sin(Mr)*Math.cos(2*L)-0.5*yy*yy*Math.sin(4*L)-1.25*e*e*Math.sin(2*Mr));
  const H=Math.acos((Math.sin(alt*R)-Math.sin(LAT*R)*Math.sin(dec))/(Math.cos(LAT*R)*Math.cos(dec)))/R,noon=720-4*LON-E;t=(rise?noon-4*H:noon+4*H)/60;}
 return new Date(Date.UTC(y,m-1,d)+t*36e5);}
function zmanim(y,m,d){const add=(dt,min)=>new Date(dt.getTime()+min*6e4);
 const r=sunEv(y,m,d,-1.2,true),s=sunEv(y,m,d,-1.2,false),sh=(s-r)/12/6e4;
 const nx=new Date(Date.UTC(y,m-1,d+1)),[y2,m2,d2]=[nx.getUTCFullYear(),nx.getUTCMonth()+1,nx.getUTCDate()];
 const r2=sunEv(y2,m2,d2,-1.2,true),tz=add(s,13.5*sh/60),chz=new Date((r.getTime()+s.getTime())/2);
 return {alot:add(r,-1.2*sh),tallit:sunEv(y,m,d,-11.5,true),netz:sunEv(y,m,d,0.3,true),
  shmaMGA:add(r,2.4*sh),shmaGRA:add(r,3*sh),tefMGA:add(r,3.6*sh),tefGRA:add(r,4*sh),chatzot:chz,gedola:add(chz,Math.max(30,sh/2)),
  ketana:add(r,9.5*sh),plag:add(tz,-1.25*sh),shkia:s,tzet:tz,chatzotLayla:new Date((s.getTime()+r2.getTime())/2),alot2:add(r2,-1.2*(sunEv(y2,m2,d2,-1.2,false)-r2)/12/6e4),alt:altZm(y,m,d)};}
function altZm(y,m,d){const add=(dt,min)=>new Date(dt.getTime()+min*6e4),S=(a,r)=>sunEv(y,m,d,a,r);
 const a90=S(-19.8,true),a72=S(-16.1,true),t72=S(-16.1,false),tz=S(-6.5,false),nz=S(-0.833,true),sk=S(-0.833,false),gra=(sk-nz)/12/6e4,mga=(t72-a72)/12/6e4;
 return {alot:[['',a72],['לחומרא',a90]],netz:[['מישורי',nz]],shmaMGA:[['לחומרא',add(a90,3*(tz-a90)/12/6e4)]],tefMGA:[['',add(a72,4*mga)]],
  ketana:[['',add(sk,-2.5*gra)]],plag:[['',add(sk,-1.25*gra)]],shkia:[['מישורי',sk]],minchaEnd:add(sk,13.5*mga/60),tzet:[['לדינא',tz]]};}
const HM={Tishri:'תשרי',Heshvan:'חשוון',Kislev:'כסלו',Tevet:'טבת',Shevat:'שבט','Adar I':'אדר א׳','Adar II':'אדר ב׳',Adar:'אדר',Nisan:'ניסן',Iyar:'אייר',Sivan:'סיוון',Tamuz:'תמוז',Av:'אב',Elul:'אלול'};
function gem(n){const L=[[400,'ת'],[300,'ש'],[200,'ר'],[100,'ק'],[90,'צ'],[80,'פ'],[70,'ע'],[60,'ס'],[50,'נ'],[40,'מ'],[30,'ל'],[20,'כ'],[10,'י'],[9,'ט'],[8,'ח'],[7,'ז'],[6,'ו'],[5,'ה'],[4,'ד'],[3,'ג'],[2,'ב'],[1,'א']];let r='';
 while(n>0){if(n==15){r+='טו';break;}if(n==16){r+='טז';break;}for(const [v,c] of L)if(n>=v){r+=c;n-=v;break;}}return r.length>1?r.slice(0,-1)+'״'+r.slice(-1):r+'׳';}
function hebDate(now,z){const night=now>=z.shkia,d=new Date(now.getTime()+(night?864e5:0));
 const P={};new Intl.DateTimeFormat('en-u-ca-hebrew',{timeZone:'Asia/Jerusalem',day:'numeric',month:'long',year:'numeric'}).formatToParts(d).forEach(x=>P[x.type]=x.value);
 const wi=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].indexOf(new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Jerusalem',weekday:'short'}).format(d)),wd='אבגדהוש'[wi];
 const s=gem(+P.day)+' '+(HM[P.month]||P.month)+' '+gem(+P.year%1000);
 return (night?'אור ל':(wd=='ש'?'שבת':'יום '+wd+'׳')+', ')+s;}
const fmt=d=>new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Jerusalem',hour:'2-digit',minute:'2-digit',hour12:false}).format(d);
function luachZ(z,y,m,d){const L=(D.z||{})[y+'-'+String(m).padStart(2,'0')+'-'+String(d).padStart(2,'0')];if(!L)return false;
 const adj=(dt,v)=>{const [a,b]=fmt(dt).split(':').map(Number);return new Date(dt.getTime()+(tmin(v)-(a*60+b))*6e4)};
 z.alot=adj(z.alot,L.alot);z.netz=adj(z.netz,L.netz);z.shkia=adj(z.shkia,L.shkia);z.tzet=adj(z.tzet,L.tzet);z.shmaMGA=adj(z.shmaMGA,L.shma_mga);z.shmaGRA=adj(z.shmaGRA,L.shma_gra);z.tefGRA=adj(z.tefGRA,L.tefila);return true;}
function showZm(){if(document.getElementById('sel').options.length>1)nowLine();const now=new Date(),[y,m,d]=ymdIL(now),z=zmanim(y,m,d),LZ=luachZ(z,y,m,d),A=z.alt;let rows,head,note='';
 const nx=new Date(Date.UTC(y,m-1,d+1)),A2=altZm(nx.getUTCFullYear(),nx.getUTCMonth()+1,nx.getUTCDate());
 const tt='זמן טלית ותפילין – ״משיכיר״, כשהשחר מאיר מספיק כדי להבחין';
 if(now<z.alot){const pv=new Date(Date.UTC(y,m-1,d-1)),zp=zmanim(pv.getUTCFullYear(),pv.getUTCMonth()+1,pv.getUTCDate());
  head='זמני הלילה';rows=[['חצות הלילה',zp.chatzotLayla],['עלות השחר',z.alot,A.alot],['זמן טלית ותפילין',z.tallit],['הנץ החמה',z.netz,A.netz]];note=tt;}
 else if(now<z.netz){head='זמני השחר';rows=[['עלות השחר',z.alot,A.alot],['זמן טלית ותפילין',z.tallit],['הנץ החמה',z.netz,A.netz]];note=tt;}
 else if(now<z.tefGRA){head='זמני הבוקר';rows=[['סוף זמן ק"ש – מג"א',z.shmaMGA,A.shmaMGA],['סוף זמן ק"ש – גר"א',z.shmaGRA],['סוף זמן תפילה – מג"א',z.tefMGA,A.tefMGA],['סוף זמן תפילה – גר"א',z.tefGRA]];note='שעה זמנית = 1/12 מאורך היום · גר"א: היום נמדד מהנץ עד השקיעה · מג"א: מעלות השחר (72 דק׳ זמניות לפני הנץ) עד צאת הכוכבים (72 דק׳ זמניות אחרי השקיעה)';}
 else if(now<z.ketana){head='זמני הצהריים';rows=[['חצות היום',z.chatzot],['מנחה גדולה',z.gedola]];}
 else if(now<z.plag){head='זמני מנחה';rows=[['מנחה קטנה',z.ketana,A.ketana],['פלג המנחה',z.plag,A.plag]];}
 else if(now<z.tzet){head='זמני הערב';rows=[['שקיעה',z.shkia,A.shkia],['סוף זמן מנחה בדיעבד',A.minchaEnd],['צאת הכוכבים',z.tzet,A.tzet]];note=LZ?'':'צאת הכוכבים – 13.5 דקות זמניות אחרי השקיעה (היום '+(Math.floor(z.tzet/6e4)-Math.floor(z.shkia/6e4))+' דק׳) · דקה זמנית = 1/60 משעה זמנית';}
 else{head='זמני הלילה';const zn=zmanim(nx.getUTCFullYear(),nx.getUTCMonth()+1,nx.getUTCDate());luachZ(zn,nx.getUTCFullYear(),nx.getUTCMonth()+1,nx.getUTCDate());rows=[['חצות הלילה',z.chatzotLayla],['עלות השחר (מחר)',zn.alot,A2.alot],['הנץ החמה (מחר)',zn.netz,A2.netz]];}
 const altS=(t,al)=>{const v=(al||[]).filter(([l,x])=>fmt(x)!=fmt(t)).map(([l,x])=>(l?l+' ':'')+'<bdi dir="ltr">'+fmt(x)+'</bdi>');return v.length?'<bdi class="za" dir="rtl">('+v.join(' · ')+')</bdi>':'';};
 const MP='לפי נץ ושקיעה מישוריים',LG=new Map([[A.alot,'עלות השחר 16.1 מעלות ולחומרא 19.8 מעלות'],[A2.alot,'עלות השחר 16.1 מעלות ולחומרא 19.8 מעלות'],[A.netz,'נץ מישורי'],
  [A.shmaMGA,'סוף זמן ק"ש מג"א לחומרא – מעלות השחר 19.8 מעלות עד צאת הכוכבים 6.5 מעלות'],[A.tefMGA,'סוף זמן תפילה מג"א – מעלות השחר עד צאת הכוכבים 16.1 מעלות'],
  [A.ketana,'מנחה קטנה ופלג המנחה '+MP],[A.plag,'מנחה קטנה ופלג המנחה '+MP],[A.shkia,'שקיעה מישורית'],[A.tzet,'צאת הכוכבים לדינא 6.5 מעלות']]);
 const leg=[...new Set(rows.map(r=>r[1]===A.minchaEnd?'סוף זמן מנחה בדיעבד – 13.5 דקות זמניות (מג"א) אחרי שקיעה מישורית':(altS(r[1],r[2])?LG.get(r[2]):null)).filter(Boolean))];
 const hasAlt=leg.length;
 document.getElementById('zm').innerHTML='<div class="zh"><span>⏰ '+head+' – בת ים</span><span class="clk">'+fmt(now).replace(':','<span class="bl">:</span>')+'</span></div><div class="zd">📅 '+hebDate(now,z)+'</div>'+
  rows.map(([n,t,al])=>'<div class="zr'+(t<now?' done':'')+'"><span>'+n+'</span><span class="zt">'+altS(t,al)+'<b class="ztm">'+fmt(t)+'</b></span></div>').join('')+
  (note?'<div class="zn">'+note+'</div>':'')+(LZ?'<div class="zn">עלות, נץ, ק״ש, תפילה, שקיעה וצאת הכוכבים – לפי לוח אור החיים (ת״א)</div>':'')+(hasAlt?'<div class="zn">'+(leg.length==1&&leg[0].endsWith(MP)?'(בסוגריים – '+leg[0]+')':'(בסוגריים – חישוב לפי מעלות)<br>'+leg.join('<br>'))+'</div>':'');}
{const [a,b,c]=ymdIL(new Date());if(a*1e4+b*100+c>20270220)document.getElementById('shovavim').remove();}showZm();setInterval(showZm,10000);document.getElementById('ttl').textContent=D.title;
document.getElementById('sel').addEventListener('change',()=>{userPick=true;const v=document.getElementById('sel').value;history.replaceState(null,'',v?'#m='+encodeURIComponent(v):location.pathname+location.search);show(true);});
let userPick=false;applyZ();fill();{const m=/[#&]m=([^&]+)/.exec(location.hash),sel=document.getElementById('sel');if(m){sel.value=decodeURIComponent(m[1]);if(sel.value){userPick=true;show();}}}
function autoNetz(){const sel=document.getElementById('sel');if(userPick)return;
 // default: the category holding the next upcoming minyan; after the last minyan of the day – tomorrow's netz shacharit
 const n=nowMin();let want='',best=1e9;for(const c of D.cats){const nx=Math.min(...its(c,DOW).map(i=>i.t).filter(t=>t>=n));if(nx<best){best=nx;want=c.id;}}
 if(!want)want=D.cats.some(c=>c.id=='sh_netz')?'sh_netz':(D.cats[0]||{}).id||'';
 if(want&&sel.value!=want){sel.value=want;autoSet=true;show();}}
let autoSet=false;autoNetz();
function cityState(){const v=document.getElementById('sel').value;return v?'#m='+encodeURIComponent(v):'';}
setInterval(()=>{applyZ();fill();show();autoNetz();},60000);
</script></body></html>'''
from citynav import city
page=page.replace('__WK__',__import__('citynav').wk(None,'../','../shabbat/')).replace('__CITY__',city('בת ים','./','../holon/minyan/')).replace('__DATA__',json.dumps(data,ensure_ascii=False))
outdir=pathlib.Path('site/minyan'); outdir.mkdir(parents=True,exist_ok=True)
(outdir/'index.html').write_text(page,encoding='utf-8')
for c in data['cats']: print(c['id'],len(c['items']))
