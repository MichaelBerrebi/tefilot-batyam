# Share bar under the prayer lists (shown only to the main admin): copy the WhatsApp-formatted text, send it to WhatsApp, download the list as an image.
import json

CSS = '''.share{margin:16px 14px 0;background:#fff;border:2px solid #1e3a8a;border-radius:14px;padding:12px 14px;text-align:center}
.share h3{margin:0 0 8px;color:#1e3a8a;font-size:19px}.share .bt{display:flex;gap:8px;justify-content:center;flex-wrap:wrap}
.share button,.share a{font:inherit;font-weight:800;font-size:17px;padding:10px 18px;border-radius:12px;border:0;cursor:pointer;text-decoration:none;color:#fff;background:#1e3a8a;display:inline-flex;align-items:center;gap:6px}
.share .wa{background:#128c4b}.share .im{background:#7a3e00}.share .ok{margin-top:8px;font-size:14px;color:#0a7d32;min-height:1em}
.share details{margin-top:8px;text-align:right;font-size:14px}.share pre{white-space:pre-wrap;font-family:inherit;background:#f6f8fb;border-radius:10px;padding:8px 10px;max-height:300px;overflow:auto;margin-top:6px}
'''

def bar(text, img, img_name, what):
    t = json.dumps(text.strip(), ensure_ascii=False).replace('</', '<\\/')
    # visible only to the main admin (Michael): logged-in admin token on this browser, verified with the worker
    return ('<div class="share" id="shr" style="display:none"><h3>📤 שיתוף ' + what + '</h3><div class="bt">'
            '<button id="cpy">📋 העתקת ההודעה לוואטסאפ</button>'
            '<a class="wa" id="wa" href="#" target="_blank" rel="noopener">💬 שליחה בוואטסאפ</a>'
            '<a class="im" id="dimg" href="' + img + '" download="' + img_name + '">🖼️ הורדה כתמונה</a></div>'
            '<div class="ok" id="cpok"></div><details><summary>הצגת נוסח ההודעה</summary><pre id="cptx"></pre></details></div>'
            '<script>(()=>{const K=localStorage.getItem("fu_tok");if(K)fetch("https://tefilot-counter.tefilot-batyam.workers.dev/fu/admin/me",{headers:{Authorization:"Bearer "+K}}).then(r=>r.ok?r.json():{}).then(j=>{if(j.user=="michael")document.getElementById("shr").style.display=""}).catch(()=>{});})();'
            '(()=>{const T=' + t + ',$=i=>document.getElementById(i);$("cptx").textContent=T;'
            '$("wa").href="https://api.whatsapp.com/send?text="+encodeURIComponent(T);'
            'const done=m=>{$("cpok").textContent=m;setTimeout(()=>$("cpok").textContent="",4000)};'
            '$("cpy").onclick=async()=>{try{await navigator.clipboard.writeText(T)}catch(e){const a=document.createElement("textarea");a.value=T;document.body.appendChild(a);a.select();document.execCommand("copy");a.remove()}'
            'done("✔ ההודעה הועתקה – הדביקו בוואטסאפ")};'
            'const MOB=/Android|iPhone|iPad/i.test(navigator.userAgent)&&navigator.canShare;let F=null;'
            'if(MOB)fetch($("dimg").href).then(r=>r.blob()).then(b=>{const f=new File([b],"' + img_name + '",{type:b.type});if(navigator.canShare({files:[f]}))F=f}).catch(()=>{});'
            '$("dimg").onclick=e=>{if(!F)return;e.preventDefault();navigator.share({files:[F]}).catch(x=>{if(x.name!="AbortError")location.href=$("dimg").href})};'
            '})()</script>')
