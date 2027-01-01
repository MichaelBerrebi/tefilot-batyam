# List-style Shabbat poster (same layout as render-weekday-list.py).
import re, html, pathlib, base64, io, sys, qrcode
E=html.escape
dsrc=open('prayer-design/render-synagogue-directory.py',encoding='utf-8').read().split('\n')
ns={}; exec('\n'.join(dsrc[:dsrc.index(']')+1]),ns)
def base(n): return re.sub(r'\s*\(.*?\)','',n).replace('"','').replace("'",'').strip()
ADDR={}
for n,st,num,note,_ in ns['D']:
    ADDR.setdefault(base(n),(st+' '+num).strip())
ALIAS={'אוהל מרן':'אהל מרן','נר יוסף':'אורות התורה'}
def addr(n):
    b=base(ALIAS.get(n,n))
    if b in ADDR: return ADDR[b]
    for k,v in ADDR.items():
        if b and (k.startswith(b) or b.startswith(k)) and min(len(k),len(b))>=4: return v
    return ''

source=pathlib.Path(sys.argv[1])
import rangearrow; rangearrow.ensure(source)
src=rangearrow.strip(source.read_text(encoding='utf-8').replace('\r\n','\n'))
updl=next((l for l in src.split('\n') if l.startswith('🔄 *עודכנו בהודעה זו:*')),'')
updl=('<div class="note" style="background:#fff;color:#0b1f4d;border:2px solid #f59e0b;border-radius:8px;padding:5px 9px;margin-top:6px;font-weight:700;font-size:15px">🔄 עודכנו בהודעה זו: '+updl.split(':*',1)[1].strip().replace('<','&lt;')+'</div>') if updl else ''
L=src.split('\n')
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
def ltr(s): return '<span dir="ltr" style="unicode-bidi:isolate">%s</span>'%E(s)
def ltrs(s): return re.sub(r'(\d\d:\d\d(?:–\d\d:\d\d)?)',lambda m:'<span dir="ltr" style="unicode-bidi:isolate">%s</span>'%m.group(1),E(s))
def block(head,rest,small=False):
    items=sorted(split_items(rest),key=key)
    return '<div class="blk"><div class="bt%s">%s</div><ul>%s</ul></div>'%(' sm' if small else '',head,''.join(item(i) for i in items))
def parse(lines):
    h=[]
    for l in lines:
        l=l.strip()
        if not l or l.startswith('═'): continue
        m=re.match(r'^\S+\s+\*(.+?)\*\s*(?:\((.*)\))?$',l)
        if m and not re.match(r'^\d',l):
            h.append('<div class="sub">%s%s</div>'%(E(m.group(1)),' <span class="sz">'+ltrs(m.group(2))+'</span>' if m.group(2) else '')); continue
        m=re.match(r'^(\d\d:\d\d(?:–\d\d:\d\d)?(?: / \d\d:\d\d)?)\s*(?:\(([^)]*)\))?:?\s+(.*)$',l)
        if m:
            hd=ltr(m.group(1))+(' <span class="bd">%s</span>'%E(m.group(2)) if m.group(2) else '')
            h.append(block(hd,m.group(3))); continue
        for part in l.lstrip('• ').split(' | '):
            if ': ' in part:
                a,b=part.split(': ',1)
                h.append(block(ltrs(a.replace('*','')),b,True))
    return h
def between(a,b):
    i=next(k for k,l in enumerate(L) if l.startswith(a)); j=next(k for k,l in enumerate(L) if k>i and l.startswith(b))
    return L[i],L[i+1:j]
heads=['📖 *ערב שבת*','🌅 *שחרית של שבת*','☀️ *מנחה של שבת*','🌙 *ערבית מוצאי שבת*','🎗️']
secs=[between(heads[k],heads[k+1]) for k in range(4)]
def headnote(h):
    m=re.search(r'\((.*)\)\s*$',h); return ltrs(m.group(1)) if m else ''

# shacharit: netz subsection goes to the side column
sh_head,sh_lines=secs[1]
iN=next(k for k,l in enumerate(sh_lines) if 'הנץ' in l and '*' in l and not re.match(r'^\d',l.strip()))
iF=next(k for k,l in enumerate(sh_lines) if k>iN and re.match(r'^\S+\s+\*',l.strip()) and not re.match(r'^\d',l.strip()))
netz=parse(sh_lines[iN+1:iF]); netz_note=headnote(sh_lines[iN])
sh=parse(sh_lines[iF:])

q=qrcode.QRCode(border=1,box_size=8); q.add_data('https://chat.whatsapp.com/LvD2ltZfpfb5WWN2XU1dii'); q.make()
buf=io.BytesIO(); q.make_image(fill_color='#1e3a8a',back_color='white').save(buf,format='PNG')
qr='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
def marked(t): return re.sub(r'\*([^*]+)\*',r'<b>\1</b>',E(t))
title=L[1].replace('*','').replace('🕍','').strip()
stars=[l.lstrip('★').strip() for l in L if l.startswith('★')]
notes=[l for l in L if l.startswith(('ℹ️','❗')) and 'הוסרו מההודעה' not in l]

css=open('prayer-design/render-weekday-list.py',encoding='utf-8').read()
css=css[css.index("css='''")+7:css.index("'''",css.index("css='''")+7)]
css+='.hd .st{font-size:16px;line-height:1.6;margin-top:6px}.nts{grid-template-columns:1fr 1fr}'
def ribbon(name,c): return f'<div class="rib" style="--c:{c}"><div class="lab">{name}</div><div class="ln"></div></div>'
def sec(name,c,head,inner): 
    return ribbon(name,c)+(f'<div class="info" style="margin:0 14px 6px">{headnote(head)}</div>' if headnote(head) else '')+f'<div class="wrap" style="--c:{c}">{inner}</div>'
eve_h,eve=secs[0]; mn_h,mn=secs[2]; ar_h,ar=secs[3]
body=f'''<div class="hd"><div class="k">תושבי בת ים היקרים,</div>
<h1>לפניכם רשימת מנייני התפילות – <b>{E(title)}</b></h1>
<div class="st">{'<br>'.join(ltrs(s) for s in stars)}</div>
<div class="note">שימו לב: בכל קבוצת שעה בתי הכנסת מסודרים לפי סדר א'–ב' · מסומנים בצהוב – עודכנו השבוע</div>{updl}</div>
{sec('ערב שבת','#ea8a00',eve_h,'<div class="cols c4">'+''.join(parse(eve))+'</div>')}
{sec('שחרית של שבת','#0284c7','',f'<div class="side"><h3>🌅 ותיקין – מתחילים לפני הנץ</h3><div class="x" style="margin-bottom:6px">{netz_note}</div>{"".join(netz)}</div><div class="cols">{"".join(sh)}</div>')}
{sec('מנחה של שבת','#059669',mn_h,'<div class="cols c4">'+''.join(parse(mn))+'</div>')}
{sec('ערבית מוצאי שבת','#1e3a8a',ar_h,'<div class="cols c4">'+''.join(parse(ar))+'</div>')}
<div class="nts">{''.join('<div class="nt">%s</div>'%marked(n) for n in notes)}</div>
<div class="bn">📣 <b>מכירים מניין נוסף או מצאתם טעות?</b> <a class="updl" href="../update/?c=batyam">📣 שלחו עדכון באתר</a> – וברוכים תהיו! 🙏</div>
<div class="ft"><div style="flex:1">🎗️ רפואה שלמה בתוך שאר חולי עמו ישראל:<br>הרב חזקיהו דב בן שושנה • אלימלך בן חנה רחל • הודיה רות בת גילה • עמית בת רבקה 🙏<br>תזכו למצוות • <b>שבת שלום!</b></div>
<div class="qrt"><img class="qr" src="{qr}"><br>סרקו להצטרפות<br>לקבוצת התפילות</div></div>'''
body=rangearrow.html(rangearrow.add(body))
draft=next((l.replace('*','').strip() for l in L if l.startswith('⚠️')),'')
if draft:
    body=body.replace('{ribbon_marker}','')
    body=body.replace('<div class="rib"', f'<div class="bn" style="background:#fee2e2;border-color:#ef4444;color:#7f1d1d"><b style="color:#b91c1c">{E(draft)}</b></div><div class="rib"',1)
if '--web' in sys.argv:
    wbody=body.replace('<div class="k">תושבי בת ים היקרים,</div>','').replace('לפניכם רשימת מנייני התפילות – ','')
    import datetime
    from pyluach import dates as hd
    DAYS=["יום ב'","יום ג'","יום ד'","יום ה'","יום ו'","שבת","יום א'"]
    from hebnight import after_sunset
    nowdt=datetime.datetime.now(); night=after_sunset(nowdt)
    h=hd.HebrewDate.from_pydate(nowdt.date()+datetime.timedelta(days=1) if night else nowdt.date())
    hs=h.hebrew_day()+' '+h.month_name(True)+' '+h.hebrew_year(False,True)
    now=('אור ל'+hs if night else DAYS[nowdt.weekday()]+', '+hs)+' · '+nowdt.strftime('%H:%M')
    nav='<div class="nav">'+__import__('citynav').city('בת ים','./','../holon/')+''+__import__('citynav').wk('shab','../','./')+'<a href="../batei-knesset/">🕍 בתי כנסת</a><a href="../minyan/">🔎 מצא מניין</a></div>'
    stamp=f'<div class="stamp">🕒 עודכן לאחרונה: <b>{E(now)}</b> · הדף מתעדכן באופן שוטף</div>'
    # day zmanim for Shabbat: published luach values (Or HaChaim, TA) where the list has them, the rest computed for Bat Yam
    from hebnight import zmanim
    src=rangearrow.strip(source.read_text(encoding='utf-8'))
    md=re.search(r'(\d{1,2})[–-](\d{1,2})\.(\d{1,2})\.(\d{4})',src)
    sat=datetime.date(int(md.group(4)),int(md.group(3)),int(md.group(2))) if md else nowdt.date()+datetime.timedelta(days=(5-nowdt.weekday())%7)
    Z={k:v.strftime('%H:%M') for k,v in zmanim(sat).items()}
    def pub(rx,k):
        m=re.search(rx,src)
        if m: Z[k]=m.group(1)
    pub(r'כניסת שבת: (\d{1,2}:\d{2})','in'); pub(r'צאת שבת: (\d{1,2}:\d{2})','out'); pub(r'ר"ת: (\d{1,2}:\d{2})','rt')
    pub(r'עלות השחר: (\d{1,2}:\d{2})','alot'); pub(r'הנץ החמה: (\d{1,2}:\d{2})','netz'); pub(r'מג"א (\d{1,2}:\d{2})','shmaMGA'); pub(r'גר"א (\d{1,2}:\d{2})','shmaGRA'); pub(r'סוף זמן תפילה: (\d{1,2}:\d{2})','tefGRA')
    hs=hd.HebrewDate.from_pydate(sat)
    rows=[('🕯️ כניסת שבת',Z.get('in')),('🌌 עלות השחר',Z['alot']),('🌅 הנץ החמה',Z['netz']),('📜 סוף זמן ק"ש – מג"א',Z['shmaMGA']),('📜 סוף זמן ק"ש – גר"א',Z['shmaGRA']),
          ('🙏 סוף זמן תפילה – גר"א',Z['tefGRA']),('☀️ חצות היום',Z['chatzot']),('🕐 מנחה גדולה',Z['gedola']),('🕞 מנחה קטנה',Z['ketana']),('🌤️ פלג המנחה',Z['plag']),
          ('🌇 שקיעה',Z['shkia']),('🚪 צאת השבת',Z.get('out')),('⏱️ רבינו תם',Z.get('rt'))]
    zbox=('<div class="zm"><b>⏰ זמני היום – שבת '+E(hs.hebrew_day()+' '+hs.month_name(True))+'</b><div class="zg">'+
          ''.join('<span>%s <b dir="ltr">%s</b></span>'%(l,v) for l,v in rows if v)+'</div><div class="zn">כניסה, צאת, עלות, נץ, ק"ש ותפילה – לוח אור החיים (ת"א) · שאר הזמנים – חישוב לבת ים</div></div>')
    stamp+=zbox
    dl='<div class="dl"><a href="shabbat-a4.pdf" download="זמני-תפילות-שבת-בת-ים.pdf">🖨️ להורדה והדפסה על דף A4 (PDF)</a></div>'
    import sharebar
    wbody=nav+wbody.replace('<div class="rib"',stamp+'<div class="rib"',1).replace('<div class="ft">',dl+sharebar.bar(source.read_text(encoding='utf-8'),'tefilot-shabbat.jpg','זמני-תפילות-שבת-בת-ים.jpg','זמני השבת')+'<div class="ft">',1)
    wcss=css.replace('body{width:1280px;','body{max-width:1280px;margin:0 auto;')+'''html{background:#b8c9d5}
.nav{display:flex;gap:8px;justify-content:center;padding:8px;background:#0b1f4d}.nav a{color:#fde68a;text-decoration:none;font-weight:800;padding:4px 14px;border-radius:20px;border:1px solid #fde68a55}.nav a.on{background:#f6c945;color:#0b1f4d}
.stamp{margin:10px 14px 0;font-size:14px;color:#1e3a8a;background:#e0e7ff;border-radius:10px;padding:6px 12px}
.zm{margin:10px 14px 0;background:#fff7e0;border:2px solid #f4c430;border-radius:12px;padding:8px 12px;color:#0b1f4d}.zm>b{font-size:17px}.zg{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:2px 14px;margin-top:4px;font-size:15px}.zg span{display:flex;justify-content:space-between;border-bottom:1px dotted #e5c56a}.zn{font-size:12.5px;color:#6b4e00;margin-top:4px}
'''+sharebar.CSS+'''.dl{margin:12px 14px 0;text-align:center}.dl a{display:inline-block;background:#1e3a8a;color:#fff;font-weight:800;font-size:18px;padding:10px 22px;border-radius:12px;text-decoration:none}
@media(max-width:900px){.cols,.cols.c4{column-count:2}.wrap{flex-direction:column}.side{width:auto}.nts{grid-template-columns:1fr}.hd h1{font-size:26px}.rib .lab{font-size:22px}}
@media(max-width:560px){.cols,.cols.c4{column-count:1}body{font-size:15px}.hd{padding:14px}.ft{flex-direction:column}}
'''
    t=f'זמני תפילות בת ים – {title}'
    head=f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(t)}</title><meta property="og:title" content="{E(t)}"><meta property="og:description" content="מנייני ערב שבת, שחרית, מנחה וערבית מוצ&quot;ש בבתי הכנסת בבת ים – מתעדכן שוטף."><meta http-equiv="cache-control" content="no-cache">'
    site=pathlib.Path('site')/'shabbat'; site.mkdir(parents=True,exist_ok=True)
    (site.parent/'data').mkdir(exist_ok=True); (site.parent/'data'/'shabbat.txt').write_text(source.read_text(encoding='utf-8'),encoding='utf-8')
    (site/'index.html').write_text('<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8">'+head+'<style>'+wcss+'</style></head><body>'+wbody+'</body></html>',encoding='utf-8')
    # A4 print version: compact, no addresses / banners, scaled to one page
    pcss=css+'''@page{size:A4;margin:5mm}
body{width:1100px;font-size:13px;line-height:1.22;background:#fff}
.ad,.bn,.ft,.nts{display:none!important}
.hd{padding:8px 16px}.hd h1{font-size:26px}.hd .k,.hd .note{display:none}.hd .st{font-size:12.5px;line-height:1.35}
.rib{margin:6px 0 4px}.rib .lab{font-size:19px;padding:3px 24px}
.cols{column-count:4;padding:6px 10px}.cols.c4{column-count:5}.side{width:220px;padding:6px 8px}
.blk{margin-bottom:5px}.bt{font-size:14px}.sub{font-size:13px;margin:2px 0 3px}.info{font-size:11.5px;padding:2px 8px}
li{padding:0}.x{font-size:.78em}
.pf{margin:6px 14px 0;text-align:center;font-size:12px;color:#334155}
'''
    pbody=wbody.replace('<div class="ft">','<div class="pf">🌐 זמנים מעודכנים: michaelberrebi.github.io/tefilot-batyam · עודכן: '+E(now)+' · תזכו למצוות • שבת שלום!</div><div class="ft">',1)
    pf=pathlib.Path(out+'-a4.html'); pf.write_text('<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8"><style>'+pcss+'</style></head><body>'+pbody+'</body></html>',encoding='utf-8')
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge'); pg=b.new_page(viewport={'width':1100,'height':800},device_scale_factor=3)
        pg.goto(pf.resolve().as_uri()); png=pathlib.Path(out+'-a4.png'); pg.screenshot(path=str(png),full_page=True)
        b.close()
    im=Image.open(png).convert('RGB')
    W,H=2480,3508; m=60  # A4 @300dpi, 5mm margin
    k=min((W-2*m)/im.width,(H-2*m)/im.height); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    pagei=Image.new('RGB',(W,H),'white'); pagei.paste(im,((W-im.width)//2,m))
    pagei.save(site/'shabbat-a4.pdf','PDF',resolution=300)
    pagei.resize((1654,2339),Image.LANCZOS).save(site/'tefilot-shabbat.jpg','JPEG',quality=85,optimize=True)
    print('site/shabbat/ index.html + shabbat-a4.pdf', now, 'fit',round(k,3)); sys.exit()
open(out+'.html','w',encoding='utf-8').write('<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8"><style>'+css+'</style></head><body>'+body+'</body></html>')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge')
    pg=b.new_page(viewport={'width':1280,'height':800},device_scale_factor=1.6)
    pg.goto(pathlib.Path(out+'.html').resolve().as_uri())
    pg.screenshot(path=out+'.png',full_page=True)
    b.close()
print(out)
