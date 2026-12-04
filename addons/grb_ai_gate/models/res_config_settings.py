import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken

from odoo import api, fields, models, _
from odoo.exceptions import UserError
from odoo.tools import config

P = 'grb_ai_gate.'
KEY_PARAM = P + 'api_key_enc'


def _fernet(env):
    """Fernet key derived from a secret that lives outside the database
    (admin_passwd in odoo.conf) + the database name, so a DB dump alone
    cannot reveal the API key."""
    secret = (config['admin_passwd'] or '') + '|grb_ai_gate|' + env.cr.dbname
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(secret.encode()).digest()))


class IrConfigParameter(models.Model):
    _inherit = 'ir.config_parameter'

    @api.model
    def _grb_ai_store_key(self, plain):
        self.sudo().set_param(KEY_PARAM, _fernet(self.env).encrypt(plain.strip().encode()).decode())

    @api.model
    def _grb_ai_get_key(self):
        token = self.sudo().get_param(KEY_PARAM)
        if not token:
            return ''
        try:
            return _fernet(self.env).decrypt(token.encode()).decode()
        except InvalidToken:
            return ''

    @api.model
    def _grb_ai_is_active(self):
        return bool(self.sudo().get_param(P + 'enabled') and self._grb_ai_get_key())


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    grb_ai_enabled = fields.Boolean(string="Assistant IA", config_parameter=P + 'enabled')
    grb_ai_api_key = fields.Char(string="Clé API")  # write-only, never read back
    grb_ai_key_set = fields.Boolean(string="Clé enregistrée")
    grb_ai_base_url = fields.Char(string="URL de l'API", config_parameter=P + 'base_url',
                                  default='https://api.openai.com/v1')
    grb_ai_model = fields.Char(string="Modèle", config_parameter=P + 'model', default='gpt-4o-mini')

    @api.model
    def get_values(self):
        res = super().get_values()
        res['grb_ai_key_set'] = bool(self.env['ir.config_parameter']._grb_ai_get_key())
        res['grb_ai_api_key'] = False  # never sent back to the browser
        return res

    def set_values(self):
        super().set_values()
        icp = self.env['ir.config_parameter'].sudo()
        # purge any plaintext key left by an earlier version
        icp.search([('key', '=', P + 'api_key')]).unlink()
        for rec in self:
            if rec.grb_ai_api_key and rec.grb_ai_api_key.strip():
                icp._grb_ai_store_key(rec.grb_ai_api_key)
            if rec.grb_ai_enabled and not icp._grb_ai_get_key():
                raise UserError(_("Renseignez la clé API avant d'activer l'assistant IA."))
