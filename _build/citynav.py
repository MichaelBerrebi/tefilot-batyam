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
