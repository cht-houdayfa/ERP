from odoo import models


class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    def session_info(self):
        res = super().session_info()
        res['grb_ai_enabled'] = self.env['ir.config_parameter'].sudo()._grb_ai_is_active()
        return res
