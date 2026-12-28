# City switcher shown at the start of every page's nav. Bat Yam is the default city.
ST='font:inherit;font-weight:800;font-size:15px;padding:4px 10px;border-radius:20px;border:0;background:#fde68a;color:#0b1f4d;cursor:pointer'
def city(cur, batyam, holon):
    opts=[('בת ים',batyam),('חולון',holon)]
    return (    '<select aria-label="בחירת עיר" style="%s" onchange="location.href=this.value+(window.cityState?cityState():\'\')">'%ST+
            ''.join('<option value="%s"%s>📍 %s</option>'%(h,' selected' if n==cur else '',n) for n,h in opts)+'</select>')
