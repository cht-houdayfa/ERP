# Per-client setup on a database cloned from grb_erp_template. Parameters come from environment variables.
import os, uuid
E = os.environ.get
name = E('CLIENT_NAME', 'Entreprise')
company = env.company
company.write({'name': name, 'phone': E('PHONE') or False, 'city': E('CITY') or False,
               'street': E('STREET') or False, 'email': E('EMAIL') or False,
               'vat': E('IF_NUM') or False,             # Identifiant Fiscal
               'company_registry': E('ICE') or False})   # ICE (printed by l10n_ma on invoices)
legal = ' · '.join(x for x in (f"ICE: {E('ICE')}" if E('ICE') else '', f"IF: {E('IF_NUM')}" if E('IF_NUM') else '',
                               f"RC: {E('RC')}" if E('RC') else '', f"Patente: {E('PATENTE')}" if E('PATENTE') else '') if x)
if legal and 'report_footer' in company._fields:
    company.report_footer = legal
import re
if re.fullmatch(r'#[0-9a-fA-F]{6}', E('BRAND_COLOR') or ''):   # drives the whole grb_theme skin
    company.primary_color = E('BRAND_COLOR')
company.partner_id.write({'name': name})
env.ref('base.partner_root').write({'name': name})
env.cr.execute("""update ir_ui_menu set name = (select jsonb_object_agg(k, %s::text) from jsonb_object_keys(name) k)
                  where parent_id is null and name::text ilike '%%GRB%%'""", (name,))
icp = env['ir.config_parameter'].sudo()
icp.set_param('database.uuid', str(uuid.uuid4())); icp.set_param('database.secret', str(uuid.uuid4()))
if E('DOMAIN'):
    icp.set_param('web.base.url', 'https://' + E('DOMAIN')); icp.set_param('web.base.url.freeze', 'True')
# a template-cloned DB must never inherit the template's AI key (none is stored there, but be explicit)
icp.search([('key', 'like', 'grb_ai_gate.api_key%')]).unlink(); icp.set_param('grb_ai_gate.enabled', 'False')
admin = env.ref('base.user_admin')
if E('ADMIN_PW'): admin.password = E('ADMIN_PW')
if E('ADMIN_LOGIN'): admin.login = E('ADMIN_LOGIN')
admin.name = E('ADMIN_NAME', 'Gérant')
env.cr.commit()
print('TENANT OK |', name)
