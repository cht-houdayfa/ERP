# Generic ERP template setup (run once on grb_erp_template, odoo shell). No client data, no restaurant data.
company = env.company
company.write({'name': 'Entreprise (modèle)', 'country_id': env.ref('base.ma').id})
# Pricelists in MAD (the base template ships a USD default which turns every document into "$").
env['product.pricelist'].with_context(active_test=False).search([]).write(
    {'currency_id': company.currency_id.id, 'name': 'Tarif public'})
# Standard Moroccan VAT 20%, prices excluding tax (the café template switches 10% 89 to tax-included).
Tax = env['account.tax'].with_context(active_test=False)
for t in Tax.search([('company_id', '=', company.id), ('type_tax_use', '=', 'sale'), ('price_include_override', '!=', False)]):
    t.price_include_override = False
for use, name in (('sale', 'TVA 20% (vente)'), ('purchase', 'TVA 20% (achat)')):
    t = Tax.search([('company_id', '=', company.id), ('type_tax_use', '=', use), ('amount', '=', 20),
                    ('name', 'in', ['20% 80', '20% 80 ', '20%', '20% (AV)'])], limit=1) or \
        Tax.search([('company_id', '=', company.id), ('type_tax_use', '=', use), ('amount', '=', 20)], limit=1)
    if t:
        t.write({'name': name, 'active': True})
# Printed tax label + readable (dark) secondary colour for invoice labels; default brand colour.
for t in Tax.search([('company_id', '=', company.id), ('name', 'in', ['TVA 20% (vente)', 'TVA 20% (achat)'])]):
    t.invoice_label = 'TVA 20%'
company.secondary_color = '#7A5200'
company.primary_color = '#1D4ED8'          # neutral default; each tenant overrides it (provision-erp.sh --color)
# Fleet: generic service types (no vehicles, no client data)
ST = env['fleet.service.type']
for n in ('Vidange et filtres', 'Pneumatiques', 'Visite technique', 'Réparation mécanique'):
    if not ST.search_count([('name', '=', n)]):
        ST.create({'name': n, 'category': 'service'})
# No SMS popup on deliveries and no SMS gateway out of the box.
for f in ('stock_move_sms_validation', 'stock_confirmation_sms'):
    if f in env['res.company']._fields:
        company[f] = False
env.cr.commit()
print('ERP TEMPLATE OK')
