# List-style weekday poster: per prayer a ribbon, time blocks in columns, one synagogue per line.
import re, html, pathlib, base64, io, sys, qrcode
E=html.escape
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

source=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'weekdays-shemot.txt')
import rangearrow; rangearrow.ensure(source)
src=rangearrow.strip(source.read_text(encoding='utf-8').replace('\r\n','\n'))
import datetime as _dt
_n=_dt.date.today(); NEXTWK=_n.weekday() in (4,5)  # built on Fri/Sat -> list is for the coming week
NWS=(_n+_dt.timedelta(days=(6-_n.weekday())%7)).isoformat()
updl=next((l for l in src.split('\n') if l.startswith('🔄 *עודכנו בהודעה זו:*')),'')
updl=('<div class="note" style="background:#fff;color:#0b1f4d;border:2px solid #f59e0b;border-radius:8px;padding:5px 9px;margin-top:6px;font-weight:700;font-size:15px">🔄 עודכנו בהודעה זו: '+updl.split(':*',1)[1].strip().replace('<','&lt;')+'</div>') if updl else ''
out='poster-'+source.stem+'-list'

def split_items(t):
    res=[];d=0;cur=''
    for ch in t:
        if ch=='(':d+=1
        if ch==')':d-=1
        if ch==',' and d==0: res.append(cur.strip());cur=''
        else: cur+=ch
    if cur.strip(): res.append(cur.strip())
    return res
def key(s): return base(s.replace('*','').replace('🔄',''))
def item(it):
    upd='🔄' in it or '*' in it
    it=it.replace('🔄','').replace('*','').strip()
    m=re.match(r'^(.*?)\s*\((.*)\)$',it)
    n,x=(m.group(1),m.group(2)) if m else (it,'')
    h='<span class="n%s">%s</span>'%(' u' if upd else '',E(n))
    a=addr(n)
    if a: h+=' <span class="ad">%s</span>'%E(a)
    if x: h+=' <span class="x">(%s)</span>'%E(x)
    return '<li>%s</li>'%h
def block(head,rest,small=False):
    items=sorted(split_items(rest),key=key)
    return '<div class="blk"><div class="bt%s">%s</div><ul>%s</ul></div>'%(' sm' if small else '',head,''.join(item(i) for i in items))
def section(name):
    i=src.index(name); j=src.index('\n\n',i)
    return src[i:j].split('\n')[1:]
def ltr(s): return '<span dir="ltr" style="unicode-bidi:isolate">%s</span>'%E(s)
def parse(lines):
    h=[]; info=[]
    for l in lines:
        l=l.strip()
        if not l: continue
        if l.startswith('ℹ️'):
            info.append(l.replace('ℹ️','').replace('*','').strip()); continue
        m=re.match(r'^\*(.+):\*(?:\s*\((.*)\))?$',l)
        if m:
            h.append('<div class="sub">%s%s</div>'%(E(m.group(1)),' <span class="sz">'+ltr(m.group(2))+'</span>' if m.group(2) else '')); continue
        m=re.match(r'^(\d\d:\d\d(?:–\d\d:\d\d)?(?: / \d\d:\d\d)?)\s*(?:\(([^)]*)\))?:?\s+(.*)$',l)
        if m:
            hd=ltr(m.group(1))+(' <span class="bd">%s</span>'%E(m.group(2)) if m.group(2) else '')
            h.append(block(hd,m.group(3))); continue
        for part in l.lstrip('• ').split(' | '):
            if ': ' in part:
                a,b=part.split(': ',1)
                a=re.sub(r'(\d\d:\d\d(?:–\d\d:\d\d)?)',lambda mm:ltr(mm.group(1)),E(a.replace('*','')))
                h.append(block(a,b,True))
    return h,info

sh_lines=section('🌅 *שחרית*')
i1=sh_lines.index('*בהנץ החמה:*'); i2=sh_lines.index('*בשעות קבועות:*')
netz,_=parse(sh_lines[i1+1:i2])
sh,sh_info=parse(sh_lines[:i1]+sh_lines[i2+1:])
mn,_=parse(section('☀️ *מנחה*'))
ar,_=parse(section('🌙 *ערבית*'))

q=qrcode.QRCode(border=1,box_size=8); q.add_data('https://chat.whatsapp.com/LafdzzRMqi34JExc8g8ijt'); q.make()
buf=io.BytesIO(); q.make_image(fill_color='#1e3a8a',back_color='white').save(buf,format='PNG')
qr='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
def marked(t): return re.sub(r'\*([^*]+)\*',r'<b>\1</b>',E(t))
notes=''.join('<div class="nt">%s</div>'%marked(l.lstrip('• ')) for l in section('📌 *לתשומת לב*'))
zman=[l for l in src.splitlines() if l.startswith(('🌅 נץ:','📜 סוף זמן ק"ש:','☀️ חצות:'))]
parasha=re.search(r'פרשת (\S+)',src.splitlines()[0]).group(1)
date_line=next(l for l in src.splitlines() if l.startswith('📅'))[1:].strip()

css='''.updl{display:inline-block;background:#1e3a8a;color:#fff!important;font-weight:800;padding:3px 12px;border-radius:14px;text-decoration:none;margin:0 4px}*{box-sizing:border-box;margin:0;padding:0}
body{width:1280px;font-family:'Segoe UI','Arial Hebrew',Arial,sans-serif;background:#b8c9d5;color:#1f2937;font-size:14px;line-height:1.35}
.hd{background:linear-gradient(135deg,#0b1f4d,#1e3a8a 60%,#2b4fb0);color:#fff;padding:18px 28px 14px;border-bottom:4px solid #d4a017}
.hd .k{font-size:22px;font-weight:700;opacity:.95}
.hd h1{font-size:38px;font-weight:900;line-height:1.15}
.hd h1 b{color:#f6c945}
.hd .h2{font-size:21px;font-weight:700;margin-top:4px}
.hd .z{font-size:13.5px;opacity:.9;margin-top:6px;line-height:1.5}
.hd .note{font-size:14px;color:#fde68a;margin-top:4px;font-weight:600}
.rib{display:flex;align-items:center;margin:16px 0 8px}
.rib .lab{background:var(--c);color:#fff;font-size:28px;font-weight:900;padding:6px 34px 6px 40px;border-radius:0 0 0 40px;box-shadow:0 2px 4px rgba(0,0,0,.2)}
.rib .ln{flex:1;height:5px;background:repeating-linear-gradient(90deg,var(--c) 0 10px,transparent 10px 16px);margin:0 10px;opacity:.6}
.wrap{display:flex;gap:12px;padding:0 14px}
.side{flex:none;width:270px;background:#d7e2ea;border-radius:12px;border-top:5px solid var(--c);padding:10px 12px;box-shadow:0 1px 3px rgba(0,0,0,.12)}
.side h3{color:var(--c);font-size:19px;font-weight:900;margin-bottom:4px}
.cols{flex:1;column-count:3;column-gap:16px;background:#d7e2ea;border-radius:12px;padding:10px 14px;box-shadow:0 1px 3px rgba(0,0,0,.12);border-top:5px solid var(--c)}
.cols.c4{column-count:4}
.blk{break-inside:avoid;margin-bottom:10px}
.bt{display:inline-block;font-weight:900;font-size:17px;color:#fff;background:var(--c);border-radius:6px;padding:0 8px;margin-bottom:3px;font-variant-numeric:tabular-nums}
.bt.sm,.side .bt{font-size:13.5px;font-weight:800;background:none;color:var(--c);padding:0;border-bottom:2px solid var(--c);border-radius:0}
.bd{font-size:.72em;font-weight:600;opacity:.9}
ul{list-style:none}
li{padding:1.5px 0;border-bottom:1px dotted #a9bccb}
li:last-child{border-bottom:none}
.n{font-weight:700;color:#111827}
.u{background:#fde047;color:#0b1f4d;font-weight:700;border-radius:4px;padding:0 3px;outline:1.5px solid #ca8a04}
.ad{color:#8a94a6;font-size:.8em}
.x{color:#6b7280;font-size:.82em}
.sub{break-inside:avoid;break-after:avoid;font-weight:900;color:var(--c);font-size:16px;margin:4px 0 6px;padding:2px 8px;background:#c3d3de;border-right:4px solid var(--c);border-radius:4px}
.sz{font-size:.8em;font-weight:600;color:#6b7280}
.info{margin:6px 14px 0;font-size:13px;color:#7a5200;background:#fdf3d6;border:1px solid #ecd48c;border-radius:10px;padding:5px 12px}
.nts{margin:14px 14px 0;background:#d7e2ea;border-radius:12px;border-top:5px solid #7c3aed;box-shadow:0 1px 3px rgba(0,0,0,.12);display:grid;grid-template-columns:2fr 1fr}
.nt{padding:8px 12px;border-left:1px dashed #a9bccb}.nt b{color:#7c3aed}
.bn{margin:12px 14px 0;padding:9px 16px;border-radius:14px;background:linear-gradient(90deg,#fff7e0,#ffe9b3);border:2px solid #f6c945;font-size:15px;color:#5b3d00}
.bn b{color:#b45309}
.ft{margin:12px 14px 12px;background:#0b1f4d;color:#f8f1dc;border-radius:12px;padding:10px 16px;font-size:13.5px;line-height:1.5;display:flex;align-items:center;gap:18px}
.ft b{color:#f6c945;font-size:16px}
.qr{background:#fff;padding:6px;border-radius:10px;width:96px;height:96px}
.qrt{font-size:13px;text-align:center;color:#fde68a}
'''
def ribbon(name,c): return f'<div class="rib" style="--c:{c}"><div class="lab">תפילת {name}</div><div class="ln"></div></div>'
info=''.join('<div class="info">ℹ️ %s</div>'%E(i) for i in sh_info)
body=f'''<div class="hd"><div class="k">תושבי בת ים היקרים,</div>
<h1>לפניכם רשימת מנייני התפילות בימות החול – <b>{('<span class="nwk" data-s="'+NWS+'">לשבוע הבא – </span>') if NEXTWK else ""}שבוע פרשת {E(parasha)}</b></h1>
<div class="h2">📅 {E(date_line)} · מעודכן לשעון החורף</div>
<div class="z">{'<br>'.join(E(z) for z in zman)} · לוח אור החיים – ת"א</div>
<div class="note">שימו לב: בכל קבוצת שעה בתי הכנסת מסודרים לפי סדר א'–ב' · מסומנים בצהוב – עודכנו השבוע</div>{updl}</div>
{ribbon('שחרית','#ea8a00')}
<div class="wrap" style="--c:#ea8a00"><div class="side"><h3>🌅 ותיקין – מתחילים לפני הנץ</h3>{''.join(netz)}</div><div class="cols">{''.join(sh)}</div></div>
{info}
{ribbon('מנחה','#0284c7')}
<div class="wrap" style="--c:#0284c7"><div class="cols c4">{''.join(mn)}</div></div>
{ribbon('ערבית','#1e3a8a')}
<div class="wrap" style="--c:#1e3a8a"><div class="cols c4">{''.join(ar)}</div></div>
<div class="nts">{notes}</div>
<div class="bn">📣 <b>מכירים מניין נוסף או מצאתם טעות?</b> <a class="updl" href="update/?c=batyam">📣 שלחו עדכון באתר</a> – וברוכים תהיו! 🙏</div>
<div class="ft"><div style="flex:1">🎗️ רפואה שלמה בתוך שאר חולי עמו ישראל:<br>הרב חזקיהו דב בן שושנה • אלימלך בן חנה רחל • הודיה רות בת גילה • עמית בת רבקה 🙏<br>תזכו למצוות • <b>שבוע טוב ומבורך!</b></div>
<div class="qrt"><img class="qr" src="{qr}"><br>סרקו להצטרפות<br>לקבוצת התפילות</div></div>'''
body=rangearrow.add(body)
body=re.sub(r'(?<![\d"])(\d{1,2}:\d{2}–\d{1,2}:\d{2})(?![^<]*</span>)',r'<span dir="ltr" style="unicode-bidi:isolate">\1</span>',body)
body=rangearrow.html(body)
if '--web' in sys.argv:
    wbody=body.replace('<div class="k">תושבי בת ים היקרים,</div>','').replace('לפניכם רשימת מנייני התפילות בימות החול – ','ימות החול – ')
    import datetime
    from pyluach import dates as hd
    DAYS=["יום ב'","יום ג'","יום ד'","יום ה'","יום ו'","שבת","יום א'"]
    def heb(dt, with_year=True):
        # after nightfall the Hebrew date already belongs to the next day ("אור ל...")
        from hebnight import after_sunset
        d=dt.date(); night=after_sunset(dt)
        h=hd.HebrewDate.from_pydate(d+datetime.timedelta(days=1) if night else d)
        s=h.hebrew_day()+' '+h.month_name(True)+(' '+h.hebrew_year(False,True) if with_year else '')
        return ('אור ל'+s if night else DAYS[d.weekday()]+', '+s)
    nowdt=datetime.datetime.now()
    now=heb(nowdt)+' · '+nowdt.strftime('%H:%M')
    chg=pathlib.Path(source.stem+'.changes.txt')
    clines=[l.strip() for l in chg.read_text(encoding='utf-8').splitlines() if l.strip()] if chg.exists() else []
    def hebline(l):
        m=re.match(r'^(\d{1,2})\.(\d{1,2})\s*–\s*',l)
        if not m: return l
        day,mon=int(m.group(1)),int(m.group(2)); y=nowdt.year-(1 if mon>nowdt.month+6 else 0)+(1 if mon<nowdt.month-6 else 0)
        h=hd.HebrewDate.from_pydate(datetime.date(y,mon,day))
        return h.hebrew_day()+' '+h.month_name(True)+' – '+l[m.end():]
    clines=[hebline(l) for l in clines]
    chbox=('<div class="chg"><b>🔔 עדכונים אחרונים לשבוע זה</b><ul>%s</ul></div>'%''.join('<li>%s</li>'%marked(l) for l in reversed(clines))) if clines else ''
    stamp=f'<div class="stamp">🕒 עודכן לאחרונה: <b>{E(now)}</b> · הדף מתעדכן באופן שוטף – אין צורך לשמור צילום מסך</div>'
    wbody=wbody.replace('</div></div>\n'+ribbon('שחרית','#ea8a00'),'</div></div>\n'+stamp+chbox+ribbon('שחרית','#ea8a00'),1)
    wcss=css.replace('body{width:1280px;','body{max-width:1280px;margin:0 auto;')+'''html{background:#b8c9d5}
.nav{display:flex;gap:8px;justify-content:center;padding:8px;background:#0b1f4d}.nav a{color:#fde68a;text-decoration:none;font-weight:800;padding:4px 14px;border-radius:20px;border:1px solid #fde68a55}.nav a.on{background:#f6c945;color:#0b1f4d}
.stamp{margin:10px 14px 0;font-size:14px;color:#1e3a8a;background:#e0e7ff;border-radius:10px;padding:6px 12px}
.chg{margin:10px 14px 0;background:#fee2e2;border:2px solid #ef4444;border-radius:12px;padding:8px 14px;color:#7f1d1d;font-size:15px}
.chg ul{list-style:disc;padding-right:20px;margin-top:4px}.chg li{border:none}
@media(max-width:900px){.cols,.cols.c4{column-count:2}.wrap{flex-direction:column}.side{width:auto}.nts{grid-template-columns:1fr}.hd h1{font-size:26px}.rib .lab{font-size:22px}}
@media(max-width:560px){.cols,.cols.c4{column-count:1}body{font-size:15px}.hd{padding:14px}.hd .z{font-size:12.5px}.ft{flex-direction:column}}
'''
    title=f'זמני תפילות בת ים – ימי החול, פרשת {parasha}'
    head=f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title><meta property="og:title" content="{E(title)}"><meta property="og:description" content="מנייני שחרית, מנחה וערבית בבתי הכנסת בבת ים – מתעדכן שוטף. עודכן {now}"><meta http-equiv="cache-control" content="no-cache">'
    site=pathlib.Path('site'); site.mkdir(exist_ok=True)
    (site/'data').mkdir(exist_ok=True); (site/'data'/'chol.txt').write_text(source.read_text(encoding='utf-8'),encoding='utf-8')
    import sharebar
    assert '<div class="ft">' in wbody
    wbody=wbody.replace('<div class="ft">',sharebar.bar(source.read_text(encoding='utf-8'),'tefilot-chol.jpg','זמני-תפילות-ימי-החול-בת-ים.jpg','רשימת ימי החול')+'<div class="ft">',1); wcss+=sharebar.CSS
    # image of the list for WhatsApp (same layout as the poster)
    ph=pathlib.Path(out+'.html'); ph.write_text('<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8"><style>'+css+'</style></head><body>'+body+'</body></html>',encoding='utf-8')
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge'); pg=b.new_page(viewport={'width':1280,'height':800},device_scale_factor=1.25)
        pg.goto(ph.resolve().as_uri()); pg.screenshot(path=out+'.png',full_page=True); b.close()
    Image.open(out+'.png').convert('RGB').save(site/'tefilot-chol.jpg','JPEG',quality=85,optimize=True)
    (site/'index.html').write_text('<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8">'+head+'<style>'+wcss+'</style></head><body>'+('<div class="nav">'+__import__('citynav').city('בת ים','./','holon/')+''+__import__('citynav').wk('week','./','shabbat/')+'<a href="batei-knesset/">🕍 בתי כנסת</a><a href="minyan/">🔎 מצא מניין</a></div>' if (site/'shabbat'/'index.html').exists() else '')+wbody+'<script>document.querySelectorAll(".nwk").forEach(function(e){if(new Date()>=new Date(e.dataset.s+"T00:00:00+02:00"))e.remove()})</script></body></html>',encoding='utf-8')
    print('site/index.html', now); sys.exit()
open(out+'.html','w',encoding='utf-8').write('<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8"><style>'+css+'</style></head><body>'+body+'<script>document.querySelectorAll(".nwk").forEach(function(e){if(new Date()>=new Date(e.dataset.s+"T00:00:00+02:00"))e.remove()})</script></body></html>')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge')
    pg=b.new_page(viewport={'width':1280,'height':800},device_scale_factor=1.6)
    pg.goto(pathlib.Path(out+'.html').resolve().as_uri())
    pg.screenshot(path=out+'.png',full_page=True)
    b.close()
print(out)
