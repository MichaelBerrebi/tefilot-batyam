# Weekly time ranges ("16:45–16:48" = Sunday→Friday) get an arrow: ↑ when the times rise during the week, ↓ when they fall.
# Ranges longer than MAXD minutes are durations (e.g. a kollel 20:45–22:15), not weekly drift, and get no arrow.
import re, pathlib
UP, DN, MAXD = '↑', '↓', 15
R = re.compile(r'(?<![\d:])(\d{1,2}):(\d{2})(\s*[–-]\s*)(\d{1,2}):(\d{2})(?![\d:↑↓])')

def _f(m):
    d = (int(m[4]) * 60 + int(m[5])) - (int(m[1]) * 60 + int(m[2]))
    return m[0] if d == 0 or abs(d) > MAXD else m[0] + (UP if d > 0 else DN)

def add(s): return R.sub(_f, s)
def strip(s): return s.replace(UP, '').replace(DN, '')

# In HTML the range sits in an LTR-isolated span: put the arrow inside it (on its left, i.e. after the range in Hebrew reading) and keep it on one line.
HR = re.compile(r'(<span dir="ltr" style=")([^"]*">)(\d{1,2}:\d{2}\s*[–-]\s*\d{1,2}:\d{2})([↑↓]?)(</span>)([↑↓]?)')
def html(s): return HR.sub(lambda m: m[1] + 'white-space:nowrap;' + m[2] + (m[4] or m[6]) + m[3] + m[5], s)

def ensure(path):
    """Add the arrows to a message file in place (idempotent), so the WhatsApp text has them too."""
    p = pathlib.Path(path); s = p.read_text(encoding='utf-8'); t = add(s)
    if t != s: p.write_text(t, encoding='utf-8')
