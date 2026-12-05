"""Re-colour the standard Odoo spreadsheet dashboards with the company brand colour (headings + KPI tiles).
Idempotent; run on a DB after setting res.company.primary_color:
  docker compose run --rm -T odoo odoo shell -d <db> --workers=0 --no-http < ops/dashboard_brand.py
"""
import base64, colorsys, json, re

hexcol = (env.company.primary_color or '#1F6B3A').lstrip('#')
r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (0, 2, 4))
h, l, s = colorsys.rgb_to_hls(r, g, b)

def hexof(l2, s2=None):
    rr, gg, bb = colorsys.hls_to_rgb(h, l2, s if s2 is None else s2)
    return '#%02X%02X%02X' % (round(rr * 255), round(gg * 255), round(bb * 255))

deep = hexof(min(l, 0.30))            # headings / numbers
soft = hexof(0.955, min(s, 0.45))     # first-row KPI tiles
MAP = {'#01666B': deep, '#EFF6FF': soft, '#E6F2F3': soft}
INTS = {'15726335': str(int(soft.lstrip('#'), 16)), '15660287': str(int(soft.lstrip('#'), 16))}   # data bars (#EFF6FF)
n = 0
for d in env['spreadsheet.dashboard'].search([]):
    raw = d.spreadsheet_binary_data
    txt = raw.decode() if isinstance(raw, bytes) else (raw or '')
    if not txt.lstrip().startswith('{'):
        txt = base64.b64decode(txt).decode()
    new = txt
    for a, b2 in MAP.items():
        new = re.sub(re.escape(a), b2, new, flags=re.I)
    for a, b2 in INTS.items():
        new = re.sub(r'("color": )%s\b' % a, r'\g<1>' + b2, new)
    if new != txt:
        d.spreadsheet_binary_data = base64.b64encode(new.encode())
        n += 1
env.cr.commit()
print('DASHBOARDS RECOLOURED', n, '| deep', deep, '| soft', soft)
