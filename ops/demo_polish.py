# Demo data polish for agrhimou (run via: odoo shell -d <db> --workers=0 < ops/demo_polish.py)
# - CRM opportunities spread across the 4 stages, all linked to a customer company
# - sales/purchase tax printed label "TVA 20%" on invoice lines
# - darker secondary company colour so printed labels stay readable
# Idempotent. Demo values only.
L = env['crm.lead']; P = env['res.partner']
stages = {s.name: s for s in env['crm.stage'].search([])}
plan = {
    'Équipement goutte-à-goutte 25 ha': 'Proposition', 'Contrat annuel engrais – coopérative': 'Qualifié',
    'Aliment bovin – livraison mensuelle': 'Proposition', 'Semences blé – campagne 2027': 'Nouveau',
    'Pépinière : bâches et fertigation': 'Qualifié',
}
extra = [
    ('Irrigation pivot – domaine agrumes', 240000, 'Domaine Sidi Bouzid', 'Gagné', 100),
    ('Palettes bâches serre – 12 000 m²', 64000, 'Serres du Souss', 'Nouveau', 15),
    ('Engrais foliaire – contrat saison', 38000, 'Ferme Ouled Slama', 'Qualifié', 45),
    ('Matériel d’élevage – abreuvoirs', 52000, 'Élevage Atlas', 'Proposition', 65),
    ('Appel d’offres semences certifiées', 110000, 'Coopérative Agdal', 'Nouveau', 10),
]
for name, st in plan.items():
    l = L.search([('name', '=', name)], limit=1)
    if l and stages.get(st):
        l.stage_id = stages[st].id
for name, rev, partner, st, prob in extra:
    if not L.search([('name', '=', name)]):
        l = L.create({'name': name, 'type': 'opportunity', 'expected_revenue': rev,
                      'partner_name': partner, 'stage_id': stages[st].id})
        l.probability = prob
for l in L.search([('partner_id', '=', False), ('partner_name', '!=', False)]):
    p = P.search([('name', '=', l.partner_name)], limit=1) or P.create(
        {'name': l.partner_name, 'is_company': True, 'country_id': env.ref('base.ma').id})
    l.partner_id = p.id
for t in env['account.tax'].search([('name', 'in', ['TVA 20% (vente)', 'TVA 20% (achat)'])]):
    t.invoice_label = 'TVA 20%'
env.company.secondary_color = '#7A5200'
env.registry.clear_cache(); env.registry.signal_changes(); env.cr.commit()
print('demo_polish done')
