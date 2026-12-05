import colorsys
import re

from markupsafe import Markup
from odoo import api, models

_HEX = re.compile(r'^#?([0-9a-fA-F]{6})$')
DEFAULT = '#1F6B3A'


def _rgb(hexcol):
    m = _HEX.match((hexcol or '').strip())
    h = m.group(1) if m else DEFAULT.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lin(c):
    c /= 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = (_lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


class ResCompany(models.Model):
    _inherit = 'res.company'

    @api.model
    def _grb_theme_style(self):
        """Inline <style> driving the whole skin from the company colors."""
        company = self.env.company.sudo()
        rgb = _rgb(company.primary_color)
        hexcol = '#%02X%02X%02X' % rgb
        lum = luminance(rgb)
        on = '#FFFFFF' if contrast(lum, 1.0) >= contrast(lum, 0.0) else '#111111'
        sec = '#%02X%02X%02X' % _rgb(company.secondary_color) if company.secondary_color else hexcol
        return Markup(
            ':root{--grb-primary:%s;--grb-on-primary:%s;--grb-secondary:%s;}'
        ) % (hexcol, on, sec)
