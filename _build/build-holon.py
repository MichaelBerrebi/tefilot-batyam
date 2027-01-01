# Builds the Holon pages: site/holon/ (weekday list), site/holon/batei-knesset/ (directory + map), site/holon/minyan/ (finder).
# Run from files/: python prayer-design/holon-data.py && python prayer-design/build-holon.py
import re, json, html, math, pathlib, urllib.parse, datetime
from citynav import city
E=html.escape
H=pathlib.Path('holon'); S=pathlib.Path('site')
syn=json.loads((H/'synagogues.json').read_text(encoding='utf-8'))
MD=json.loads((H/'minyan.json').read_text(encoding='utf-8'))
GM=json.loads((H/'gmaps.json').read_text(encoding='utf-8'))
OSM=[o for o in json.loads((H/'osm-addr.json').read_text(encoding='utf-8')) if o[5]=='place_of_worship' and o[4]]
DISPLAY={'ביהכ"נ הגדול':'בית הכנסת הגדול','חללי מ. ישראל':'חללי מערכות ישראל'}
def nk(s): return re.sub(r'[^\u05d0-\u05ea ]','',s).replace('בית כנסת','').replace('בית הכנסת','').strip()
def dist(a,b): return math.hypot((a[0]-b[0])*111000,(a[1]-b[1])*94400)
def gq(s): return ((s['muni'] or s['st'])+' '+s['num']).strip()+', חולון'
used_osm=set()
# user corrections (exact building, usually an unnamed OSM synagogue icon)
BY_NAME={'אוהל בן שלום':[32.0189892,34.7777598]}
def locate(s):
    if s['name'] in BY_NAME: return BY_NAME[s['name']],0
    g=GM.get(gq(s))
    names=[nk(s['name'])]+[nk(a) for a in s['aka']]
    for i,o in enumerate(OSM):
        on=nk(o[4])
        if any(n and len(n)>=3 and (n==on or n in on.split(' ') or (len(n)>4 and n in on)) for n in names) and (not g or dist(g,o)<250):
            used_osm.add(o[4]); return [o[0],o[1]],0
    if g:
        u=[o for o in UNNAMED if dist(g,o)<50 and SNAP.get(id(o))==s['name']]
        if u: snapped.append(s['name']); return [u[0][0],u[0][1]],0
        return g[:2],(0 if g[2] else 1)
    return None,0
for s in syn: s['name']=DISPLAY.get(s['name'],s['name']); s['aka']=[a for a in s['aka'] if nk(a)!=nk(s['name']) and a!='הגדול']
syn.sort(key=lambda s:nk(s['name']))
# unnamed OSM synagogue icons: each snaps to the single closest Google-located synagogue (<50m)
UNNAMED=[o for o in json.loads((H/'osm-addr.json').read_text(encoding='utf-8')) if o[5]=='place_of_worship' and not o[4]]
SNAP={}; snapped=[]
for o in UNNAMED:
    c=[(dist(GM[gq(s)],o),s['name']) for s in syn if s['name'] not in BY_NAME and GM.get(gq(s))]
    if c: SNAP[id(o)]=min(c)[1]
def key(s): return re.sub(r'[^\u05d0-\u05ea0-9 ]','',s).strip()

# ---------- directory + map (template = Bat Yam page)
items=[]
for s in syn:
    ad=(s['st']+' '+s['num']).strip()
    q=urllib.parse.quote(gq(s))
    link='<a href="https://www.google.com/maps/search/?api=1&query=%s" target="_blank" rel="noopener">📍 %s</a>'%(q,E(ad)) if ad else '<span class="na">כתובת לא ידועה</span>'
    note=('נקרא גם: '+', '.join(s['aka'])) if s['aka'] else ''
    g,ap=locate(s)
    geo=' data-lat="%s" data-lon="%s" data-ap="%d"'%(g[0],g[1],ap) if g else ''
    sch=json.dumps([list(x) for x in s['sch']],ensure_ascii=False)
    m=re.match(r'\d+',s['num'] or '')
    items.append('<li'+geo+(" data-sch='%s'"%E(sch) if s['sch'] else '')+' data-st="%s" data-sn="%s" data-num="%d" data-s="%s"><div class="n">%s</div><div class="a">%s</div>%s</li>'%(
        E(key(s['st']) or 'תתת'),E(s['st'] or 'ללא כתובת'),int(m.group()) if m else 0,E(key(s['name']+' '+' '.join(s['aka'])+' '+ad)),E(s['name']),link,('<div class="x">%s</div>'%E(note) if note else '')))
tpl=(S/'batei-knesset'/'index.html').read_text(encoding='utf-8')
nav_bk='<div class="nav">'+city('חולון','../../batei-knesset/','./')+'<a href="../">🗓️ ימי החול</a><a class="on" href="./">🕍 בתי כנסת</a><a href="../minyan/">🔎 מצא מניין</a></div>'
p=re.sub(r'<div class="nav">.*?</div>',nav_bk,tpl,count=1,flags=re.S)
p=re.sub(r'(<ul id="l">).*?(</ul>)',lambda m:m.group(1)+''.join(items)+m.group(2),p,count=1,flags=re.S)
p=re.sub(r'<div class="sub">\d+ בתי כנסת',f'<div class="sub">{len(syn)} בתי כנסת',p)
p=p.replace('<title>בתי הכנסת בבת ים</title>','<title>בתי הכנסת בחולון</title>').replace('🕍 בתי הכנסת בבת ים','🕍 בתי הכנסת בחולון')
p=p.replace("setView([32.017,34.75],15)","setView([32.016,34.78],14)").replace("dataset.z=15;","dataset.z=14;")
p=p.replace('מצאתם טעות או בית כנסת חסר? השתמשו בכפתורי העדכון למעלה','מצאתם טעות או בית כנסת חסר? השתמשו בכפתורי העדכון · מקורות: איגוד הרבנים והקהילות בחולון, אתר עיריית חולון')
assert 'בבת ים' not in p.split('<script>')[0], 'leftover Bat Yam text'
(S/'holon'/'batei-knesset').mkdir(parents=True,exist_ok=True)
(S/'holon'/'batei-knesset'/'index.html').write_text(p,encoding='utf-8')

# ---------- minyan finder (template = Bat Yam page)
tpl=(S/'minyan'/'index.html').read_text(encoding='utf-8')
nav_mn='<div class="topnav">'+city('חולון','../../minyan/','./')+'<a href="../">🗓️ ימי החול</a><a href="../batei-knesset/">🕍 בתי כנסת</a><a class="on" href="./">🔎 מצא מניין</a></div>'
p=re.sub(r'<div class="topnav">.*?</div>',nav_mn,tpl,count=1,flags=re.S)
# finder rule (as in Bat Yam): arvit before 19:00 = "בזמנה", from 19:00 = "ערבית מאוחרת"
import copy
MDF=copy.deepcopy(MD);_late=next((c for c in MDF['cats'] if c['id']=='ar_late'),None)
if _late:
    _early=[i for i in _late['items'] if i['t']<19*60]
    if _early:
        _late['items']=[i for i in _late['items'] if i['t']>=19*60]
        MDF['cats'].insert(MDF['cats'].index(_late),{'id':'ar_tzet','name':'ערבית בזמנה','items':_early})
        MDF['cats']=[c for c in MDF['cats'] if c['items']]
p=re.sub(r'const D=\{.*?\};(?=const DOW=)',lambda m:'const D='+json.dumps(MDF,ensure_ascii=False)+';',p,count=1,flags=re.S)
p=p.replace('<title>אני מחפש מניין – בת ים</title>','<title>אני מחפש מניין – חולון</title>').replace("+' – בת ים</span>","+' – חולון</span>").replace('const LAT=32.017,LON=34.75,','const LAT=32.011,LON=34.78,')
p=p.replace('<div class="foot">','<div class="foot">שחרית – השעה מתייחסת לאמירת ״הודו״ · רוב בתי הכנסת מתפללים מנחה סמוך לשקיעה וערבית בצאת הכוכבים<br>')
assert '– חולון</span>' in p and 'LAT=32.011' in p
(S/'holon'/'minyan').mkdir(parents=True,exist_ok=True)
(S/'holon'/'minyan'/'index.html').write_text(p,encoding='utf-8')

# ---------- weekday list
def groups(cid):
    c=next((c for c in MD['cats'] if c['id']==cid),None)
    if not c: return []
    g=[]
    for i in c['items']:
        if not g or g[-1][0]!=i['label']: g.append((i['label'],[]))
        g[-1][1].append(i)
    return g
def block(title,color,cids,note):
    out=f'<div class="rib" style="--c:{color}"><span>{title}</span></div>'+(f'<div class="nt">{note}</div>' if note else '')
    out+='<div class="cols">'
    for cid in cids:
        for lab,its in groups(cid):
            out+='<div class="g"><div class="gt">%s</div><ul>%s</ul></div>'%(E(lab),''.join('<li><b>%s</b> <span>%s</span></li>'%(E(i['name']),E(i['addr'])) for i in its))
    return out+'</div>'
now=datetime.datetime.now()
body=('<div class="hd"><h1>🕍 זמני תפילות בחולון – ימות החול</h1><div class="z">מעודכן לשעון החורף תשפ"ז · לפי רשימת איגוד הרבנים והקהילות בחולון</div></div>'+
 block('שחרית','#ea8a00',['sh_netz','sh_fixed'],'שימו לב: השעה מתייחסת לזמן אמירת ״הודו״ (אמירת הקורבנות – כרבע שעה קודם)')+
 block('מנחה גדולה','#0f766e',['mi_gedola','mi_shkia'],'רוב בתי הכנסת מקיימים תפילת מנחה סמוך לשקיעה, וזה משתנה בהתאם לזמן – לכן מובאים כאן רק זמני מנחה גדולה')+
 block('ערבית מאוחרת','#1e3a8a',['ar_late'],'רוב בתי הכנסת מתפללים ערבית בצאת הכוכבים – כאן מובאים רק מנייני ערבית בשעה קבועה החל מ-18:45')+
 '<div class="bn">📣 <b>מכירים מניין נוסף או מצאתם טעות?</b> <a class="updl" href="../update/?c=holon">📣 שלחו עדכון באתר</a> – וברוכים תהיו! 🙏<br>'
 '<a href="https://chat.whatsapp.com/JJSC36Wgy6Y6zkMjp3hkJJ" target="_blank" rel="noopener">הצטרפו לקבוצת ״איגוד הקהילות בחולון״</a> – כל היהדות של חולון בקבוצה אחת</div>')
css='''.updl{display:inline-block;background:#1e3a8a;color:#fff!important;font-weight:800;padding:3px 12px;border-radius:14px;text-decoration:none;margin:0 4px}*{box-sizing:border-box;margin:0;padding:0}html{background:#b8c9d5}body{font-family:"Segoe UI",Arial,sans-serif;max-width:1100px;margin:0 auto;color:#1d2b3a;background:#eef3f7}
.nav{display:flex;gap:8px;justify-content:center;padding:8px;background:#0b1f4d;flex-wrap:wrap}.nav a{color:#fde68a;text-decoration:none;font-weight:800;padding:4px 14px;border-radius:20px;border:1px solid #fde68a55}.nav a.on{background:#f6c945;color:#0b1f4d}
.hd{background:linear-gradient(135deg,#0d3b66,#1e5a8a);color:#fff;padding:18px;text-align:center}.hd h1{font-size:30px}.hd .z{font-size:15px;color:#fde68a;margin-top:4px}
.rib{margin:16px 14px 6px;background:var(--c);color:#fff;border-radius:12px;padding:6px 16px;font-size:26px;font-weight:900}
.nt{margin:0 14px 8px;font-size:14px;color:#3c5266;background:#fff;border-radius:10px;padding:6px 12px}
.cols{column-count:3;column-gap:14px;padding:4px 14px}.g{break-inside:avoid;margin:0 0 12px;background:#fff;border-radius:12px;box-shadow:0 1px 3px rgba(0,0,0,.1);overflow:hidden}
.gt{background:#0d3b66;color:#fde68a;font-weight:800;font-size:19px;padding:5px 12px}ul{list-style:none;padding:4px 12px}li{padding:4px 0;border-bottom:1px solid #e3e9ee;font-size:15.5px}li:last-child{border:0}li span{color:#5a6f82;font-size:13.5px}
.bn{margin:18px 14px;background:#fff4e0;border-right:5px solid #e07a1f;border-radius:12px;padding:12px 14px;font-size:16px;line-height:1.7}.bn a{color:#1d4f80}
.stamp{margin:10px 14px 0;font-size:14px;color:#1e3a8a;background:#e0e7ff;border-radius:10px;padding:6px 12px}
@media(max-width:900px){.cols{column-count:2}}@media(max-width:560px){.cols{column-count:1}.hd h1{font-size:23px}.rib{font-size:22px}}'''
from pyluach import dates as hd
from hebnight import after_sunset
night=after_sunset(now)
h=hd.HebrewDate.from_pydate(now.date()+datetime.timedelta(days=1 if night else 0))
stamp=f'<div class="stamp">🕒 עודכן לאחרונה: <b>{"אור ל" if night else ""}{h.hebrew_day()} {h.month_name(True)} {h.hebrew_year(False,True)} · {now:%H:%M}</b></div>'
body=body.replace('</div></div>','</div></div>'+stamp,1)
nav='<div class="nav">'+city('חולון','../','./')+'<a class="on" href="./">🗓️ ימי החול</a><a href="batei-knesset/">🕍 בתי כנסת</a><a href="minyan/">🔎 מצא מניין</a></div>'
title='זמני תפילות חולון – ימי החול'
head=f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><meta property="og:title" content="{title}"><meta property="og:description" content="מנייני שחרית, מנחה גדולה וערבית מאוחרת בבתי הכנסת בחולון"><meta http-equiv="cache-control" content="no-cache">'
(S/'holon'/'index.html').write_text('<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8">'+head+'<style>'+css+'</style></head><body>'+nav+body+'</body></html>',encoding='utf-8')
nog=[s['name'] for s in syn if not locate(s)[0]]
print('holon pages built ·',len(syn),'synagogues · no geo:',nog,'· OSM matched:',len(used_osm),'· snapped:',sorted(set(snapped)))
