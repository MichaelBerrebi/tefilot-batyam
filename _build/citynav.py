# City switcher shown at the start of every page's nav. Bat Yam is the default city.
# Also adds the anonymous visit counter (aggregate counts only - no ID, no IP) and the "add to home screen" button (a2hs.js: manifest/icons + install prompt on Android, instructions on iPhone).
import pathlib
ST='font:inherit;font-weight:800;font-size:15px;padding:4px 10px;border-radius:20px;border:0;background:#fde68a;color:#0b1f4d;cursor:pointer'
BT='flex:none;white-space:nowrap;font:inherit;font-weight:800;font-size:14px;padding:4px 10px;border-radius:20px;border:1px solid #fde68a;background:#fff;color:#0b1f4d;cursor:pointer'
A2HS=(pathlib.Path(__file__).parent/'a2hs.js').read_text(encoding='utf-8').strip()
def city(cur, batyam, holon):
    opts=[('בת ים',batyam),('חולון',holon)]
    return (    '<select aria-label="בחירת עיר" style="%s" onchange="location.href=this.value+(window.cityState?cityState():\'\')">'%ST+
            ''.join('<option value="%s"%s>📍 %s</option>'%(h,' selected' if n==cur else '',n) for n,h in opts)+'</select>'+
            '<button id="a2hs" hidden style="%s">📲 למסך הבית</button>'%BT+
            '<script>window.A2HS_CITY="%s";'%('holon' if cur=='חולון' else 'batyam')+A2HS+'</script>')

def wk(cur, week, shab):
    # one toggle button instead of separate "weekdays" / "shabbat" buttons: tapping switches to the other list
    on='background:#f6c945;color:#0b1f4d;border-radius:16px;padding:1px 9px'
    off='padding:1px 7px;opacity:.8'
    return ('<a href="%s" title="מעבר בין תפילות השבוע לתפילות השבת" aria-label="%s" style="display:inline-flex;align-items:center;gap:1px;padding:3px 4px">'%(shab if cur=='week' else week,'לתפילות השבת' if cur=='week' else 'לתפילות השבוע')+
            '<span style="%s">🗓️ השבוע</span><span style="font-size:12px;padding:0 2px">⇄</span><span style="%s">🕯️ שבת</span></a>')%(on if cur=='week' else off,on if cur=='shab' else off)
