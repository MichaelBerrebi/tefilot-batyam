(function(){var C=window.A2HS_CITY,P=location.pathname,R=P.indexOf('/tefilot-batyam/')==0?'/tefilot-batyam/':'/',H=document.head,b=document.getElementById('a2hs');b.parentNode.style.flexWrap='wrap';document.addEventListener('DOMContentLoaded',function(){var nv=b.parentNode;[['📚 שיעורים',(C=='holon'?'holon/':'')+'shiurim/'],['📣 עדכון','update/?c='+C],['☰ עוד','more/']].forEach(function(x){var a=el('a',{href:R+x[1]});if(P==R+x[1])a.className='on';a.textContent=x[0];nv.appendChild(a)})});
function el(t,a){var e=document.createElement(t);for(var k in a)e.setAttribute(k,a[k]);return e}
H.appendChild(el('link',{rel:'manifest',href:R+(C=='holon'?'holon/':'')+'manifest.webmanifest'}));
H.appendChild(el('link',{rel:'apple-touch-icon',href:R+'icons/'+C+'-180.png'}));
H.appendChild(el('link',{rel:'icon',type:'image/png',href:R+'icons/'+C+'-192.png'}));
H.appendChild(el('meta',{name:'theme-color',content:'#0b1f4d'}));
H.appendChild(el('meta',{name:'apple-mobile-web-app-capable',content:'yes'}));
H.appendChild(el('meta',{name:'apple-mobile-web-app-title',content:C=='holon'?'תפילות חולון':'תפילות בת ים'}));
if('serviceWorker' in navigator)navigator.serviceWorker.register(R+'sw.js').catch(function(){});
var ua=navigator.userAgent,ios=/iPhone|iPad|iPod/.test(ua)||(navigator.platform=='MacIntel'&&navigator.maxTouchPoints>1),and=/Android/.test(ua),ev=null;
var SA=matchMedia('(display-mode: standalone)').matches||navigator.standalone;
try{localStorage.removeItem('tf_vid');var KS=C=='holon'?'_holon':'';var NW=sessionStorage.getItem('tf_s'+KS)?0:1;sessionStorage.setItem('tf_s'+KS,'1');var F=0,U=0,RC='';if(NW){var CN=(+localStorage.getItem('tf_c'+KS)||0)+1,TD=new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Jerusalem'});F=CN==1?1:0;U=localStorage.getItem('tf_d'+KS)!=TD?1:0;RC=CN==2||CN==4||CN==11?CN:'';localStorage.setItem('tf_c'+KS,CN>99?99:CN);localStorage.setItem('tf_d'+KS,TD)}if(!localStorage.getItem('tf_nt')&&/github\.io$/.test(location.hostname))fetch('https://tefilot-counter.tefilot-batyam.workers.dev/hit?p='+encodeURIComponent(P.slice(R.length-1))+'&c='+C+'&n='+NW+'&f='+F+'&u='+U+'&r='+RC+'&s='+(SA?1:0),{mode:'no-cors',keepalive:true}).catch(function(){})}catch(e){}
if(SA)return;
addEventListener('beforeinstallprompt',function(e){e.preventDefault();ev=e;b.hidden=false});
addEventListener('appinstalled',function(){b.hidden=true});
if(ios||and)b.hidden=false;
function help(){var o=el('section',{style:'position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:99999;display:flex;align-items:center;justify-content:center;padding:16px'}),c=el('section',{style:'background:#fff;color:#0b1f4d;border-radius:16px;padding:18px 20px;max-width:380px;font-size:17px;line-height:1.6;direction:rtl;text-align:right;box-shadow:0 8px 30px rgba(0,0,0,.3)'});
c.innerHTML=ios?'<b style="font-size:19px">📲 הוספה למסך הבית באייפון</b><ol style="margin:8px 22px 8px 0;padding:0"><li>לחצו על כפתור השיתוף <b>⬆️</b><br><small>בספארי – בתחתית המסך · בכרום – למעלה ליד הכתובת</small></li><li>גללו ובחרו <b>״הוספה למסך הבית״ ➕</b></li><li>לחצו <b>״הוסף״</b> בפינה העליונה</li></ol><small>נפתח מתוך וואטסאפ? קודם פתחו את הקישור בספארי.</small>'
:'<b style="font-size:19px">📲 הוספה למסך הבית</b><ol style="margin:8px 22px 8px 0;padding:0"><li>לחצו על התפריט <b>⋮</b> בפינה העליונה</li><li>בחרו <b>״הוספה למסך הבית״</b> או <b>״התקנת אפליקציה״</b></li><li>אשרו <b>״הוסף״</b></li></ol><small>נפתח מתוך וואטסאפ? קודם לחצו ⋮ ← ״פתיחה ב-Chrome״.</small>';
var x=el('button',{style:'display:block;margin:12px auto 0;font:inherit;font-weight:800;background:#0b1f4d;color:#fde68a;border:0;border-radius:20px;padding:6px 26px;cursor:pointer'});x.textContent='הבנתי';c.appendChild(x);o.appendChild(c);
o.onclick=function(e){if(e.target==o||e.target==x)o.remove()};document.body.appendChild(o)}
b.onclick=function(){if(ev){ev.prompt();ev.userChoice.then(function(r){if(r.outcome=='accepted')b.hidden=true});ev=null}else help()};})();
