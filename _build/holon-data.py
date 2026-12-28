# Holon data: parses holon/weekdays-holon.txt + municipality list -> holon/synagogues.json, holon/minyan.json
import re, json, pathlib, math, datetime
H=pathlib.Path('holon')
src=(H/'weekdays-holon.txt').read_text(encoding='utf-8')
muni=json.loads((H/'muni.json').read_text(encoding='utf-8'))
LAT,LON=32.011,34.78

def sunrise(d,alt=0.3):
    # NOAA approximation, returns minutes after local midnight (Israel time)
    n=d.timetuple().tm_yday; g=2*math.pi/365*(n-1)
    eq=229.18*(0.000075+0.001868*math.cos(g)-0.032077*math.sin(g)-0.014615*math.cos(2*g)-0.040849*math.sin(2*g))
    dec=0.006918-0.399912*math.cos(g)+0.070257*math.sin(g)-0.006758*math.cos(2*g)+0.000907*math.sin(2*g)-0.002697*math.cos(3*g)+0.00148*math.sin(3*g)
    la=math.radians(LAT); ha=math.degrees(math.acos((math.sin(math.radians(alt))-math.sin(la)*math.sin(dec))/(math.cos(la)*math.cos(dec))))
    off=180 if 3<=d.month<=10 else 120
    return round(720-4*(LON+ha)-eq+off)

def nkey(s): return re.sub(r'[^\u05d0-\u05ea ]','',s.replace('״','').replace('"','').replace("'",'')).strip()
DISPLAY={'ביהכ"נ הגדול':'בית הכנסת הגדול','חללי מ. ישראל':'חללי מערכות ישראל'}
NAME_ALIAS={'אהבה ואחווה':'אהבה ואחוה','צעירי איראן':'צעירי אירן','דברי שלום':'דברי שלום ואמת','קדושי צהל':'קדושי צהל',
 'רבן יוחנן בן זכאי':'ריבז','תורת משה חיים':'תורת משה','חללי מ ישראל':'חללי מערכות ישראל','ביהכנ הגדול':'הגדול'}
STREET_ALIAS={'התחיה':'התחייה','פנחס לבון':'לבון','ר סעדיה גאון':'סעדיה גאון','אלופי צהל':'אלופי צהל','יעבץ':'יעבץ זאב'}
STOP={'הרב','ר','שד','שדרות','כיכר'}
def stoks(st):
    st=nkey(st); st=STREET_ALIAS.get(st,st)
    return {w for w in st.replace('התחייה','התחיה').split() if w not in STOP}
def same_street(a,b):
    A,B=stoks(a),stoks(b)
    return bool(A) and bool(B) and (A<=B or B<=A)

# --- parse schedule
entries=[]; cat=None; t=None
CATN={'תפילת שחרית':'sh','תפילת מנחה גדולה':'mi_gedola','תפילת מנחה':'mi_shkia','תפילת ערבית מאוחרת':'ar_late'}
for line in src.splitlines():
    s=line.strip()
    if not s: continue
    if s.startswith('📌'):
        cat=CATN[nkey(s).strip()]; continue
    m=re.match(r'^\*(נץ החמה|\d\d:\d\d):?\*$',s)
    if m:
        t='netz' if m.group(1)=='נץ החמה' else int(m.group(1)[:2])*60+int(m.group(1)[3:]); continue
    m=re.match(r"^(כולל )?'(.+?)'\s+(.+?)\s+(\d+)\.?$",s)
    if m and cat:
        kolel,nm,st,num=m.groups(); nm=DISPLAY.get(nm,nm)
        tt=t if t=='netz' else (t+1440 if t<180 else t)
        c=cat if cat!='sh' else ('sh_netz' if t=='netz' else 'sh_fixed')
        entries.append({'cat':c,'t':tt,'name':(('כולל ' if kolel else '')+nm),'st':st,'num':num})
print('entries',len(entries))

# --- synagogue master list: text addresses first, then municipality
syn=[]
def find(nm,st,num):
    k=NAME_ALIAS.get(nkey(nm),nkey(nm)).replace('כולל ','')
    for s in syn:
        if s['num']==num and same_street(s['st'],st): return s
    for s in syn:
        if same_street(s['st'],st) and k in {NAME_ALIAS.get(nkey(x),nkey(x)) for x in [s['name']]+s['aka']}: return s
    return None
for e in entries:
    s=find(e['name'],e['st'],e['num'])
    nm=e['name'].replace('כולל ','')
    if not s:
        s={'name':nm,'aka':[],'st':e['st'],'num':e['num'],'sch':[],'muni':''}; syn.append(s)
    elif nkey(nm)!=nkey(s['name']) and NAME_ALIAS.get(nkey(nm))!=nkey(s['name']) and nm not in s['aka'] and not (NAME_ALIAS.get(nkey(nm),'')==NAME_ALIAS.get(nkey(s['name']),'-')):
        s['aka'].append(e['name'])
    e['syn']=syn.index(s)
for mn,st,num in muni:
    nm=re.sub(r'^(בית הכנסת|בית כנסת)\s+','',mn).strip()
    s=find(nm,st,num)
    if s:
        s['muni']=st
        if nkey(nm)!=nkey(s['name']) and nm not in s['aka'] and nkey(nm) not in map(nkey,s['aka']): s['aka'].append(nm)
    else: syn.append({'name':nm,'aka':[],'st':st,'num':num,'sch':[],'muni':st})

netz=sunrise(datetime.date.today())
PN={'sh':'שחרית','mi':'מנחה','ar':'ערבית'}
for e in entries:
    if e['t']=='netz': e['t']=netz; e['label']='בנץ החמה (כ-%02d:%02d)'%(netz//60,netz%60)
    else: e['label']='%02d:%02d'%(e['t']//60%24,e['t']%60)
    syn[e['syn']]['sch'].append([e['t'],PN[e['cat'][:2]]])
for s in syn: s['sch']=sorted({tuple(x) for x in s['sch']})
json.dump(syn,open(H/'synagogues.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)

CATS=[('sh_netz','שחרית בנץ החמה'),('sh_fixed','שחרית בשעה קבועה'),('mi_gedola','מנחה גדולה'),('mi_shkia','מנחה'),('ar_late','ערבית מאוחרת')]
def addr(e):
    s=syn[e['syn']]; return (s['st']+' '+s['num']).strip()
data={'title':'מנייני ימות החול בחולון – מעודכן לשעון החורף תשפ"ז','cats':[]}
for k,v in CATS:
    it=sorted([{'t':e['t'],'label':e['label'],'name':e['name'],'note':'','addr':addr(e),'upd':False} for e in entries if e['cat']==k],key=lambda x:(x['t'],x['name']))
    if it: data['cats'].append({'id':k,'name':v,'items':it})
json.dump(data,open(H/'minyan.json','w',encoding='utf-8'),ensure_ascii=False)
print('synagogues',len(syn),'with schedule',sum(1 for s in syn if s['sch']),'netz',netz)
for s in syn:
    if s['aka']: print(' ',s['name'],'|',s['aka'],'|',s['st'],s['num'])
