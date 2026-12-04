import requests

from odoo import _
from odoo.exceptions import AccessError, UserError
from odoo import http
from odoo.http import request
from odoo.addons.html_editor.controllers.main import HTML_Editor

P = 'grb_ai_gate.'


class GrbAiEditor(HTML_Editor):
    @http.route(["/web_editor/generate_text", "/html_editor/generate_text"], type="json", auth="user")
    def generate_text(self, prompt, conversation_history):
        if not request.env.user._is_internal():
            raise AccessError(_("Only internal users can use AI text generation."))
        icp = request.env['ir.config_parameter'].sudo()
        if not icp._grb_ai_is_active():
            raise UserError(_("L'assistant IA n'est pas configuré (Paramètres > Assistant IA)."))
        base = (icp.get_param(P + 'base_url') or 'https://api.openai.com/v1').rstrip('/')
        messages = [m for m in (conversation_history or []) if m.get('role') in ('system', 'user', 'assistant')]
        if not messages or messages[-1].get('content') != prompt:
            messages.append({'role': 'user', 'content': prompt})
        try:
            r = requests.post(
                base + '/chat/completions', timeout=40,
                headers={'Authorization': 'Bearer ' + icp._grb_ai_get_key()},
                json={'model': icp.get_param(P + 'model') or 'gpt-4o-mini', 'messages': messages})
        except requests.RequestException:
            raise UserError(_("Service IA injoignable."))
        if r.status_code != 200:
            raise UserError(_("Le service IA a refusé la requête (HTTP %s). Vérifiez la clé API et le modèle.", r.status_code))
        try:
            return r.json()['choices'][0]['message']['content']
        except (ValueError, KeyError, IndexError):
            raise UserError(_("Réponse inattendue du service IA."))
