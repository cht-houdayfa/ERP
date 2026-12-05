"""Agrhimou demo: realistic fleet (trucks), drivers, maintenance, insurance and calendar events.
Idempotent. Run: docker compose run --rm -T odoo odoo shell -d <db> --workers=0 --no-http < ops/demo_fleet_calendar.py
"""
from datetime import date, datetime, timedelta

today = date(2026, 12, 5)
Brand, Model = env['fleet.vehicle.model.brand'], env['fleet.vehicle.model']
Vehicle = env['fleet.vehicle']


def brand(name):
    return Brand.search([('name', '=ilike', name)], limit=1) or Brand.create({'name': name})


def model(name, b, vtype='car'):
    m = Model.search([('name', '=', name), ('brand_id', '=', b.id)], limit=1)
    return m or Model.create({'name': name, 'brand_id': b.id, 'vehicle_type': vtype})


def emp(name, title):
    e = env['hr.employee'].search([('name', '=', name)], limit=1)
    return e or env['hr.employee'].create({'name': name, 'job_title': title})


rachid = env['hr.employee'].search([('name', '=', 'Rachid Amrani')], limit=1)
youssef = emp('Youssef Alami', 'Chauffeur-livreur')
houda = env['hr.employee'].search([('name', '=', 'Houda Benali')], limit=1)
imane = env['hr.employee'].search([('name', '=', 'Imane Tahiri')], limit=1)
said = env['hr.employee'].search([('name', '=', 'Said Idrissi')], limit=1)


def P(e):
    return e.work_contact_id

FLEET = [
    # plate, brand, model, type, driver, km, fuel, year, value, tag
    ('12345-A-14', 'Isuzu', 'NPR 3,5 t plateau', 'car', P(rachid), 148200, 'diesel', 2021, 385000),
    ('67890-B-14', 'Renault', 'Master benne 3,5 t', 'car', P(youssef), 96400, 'diesel', 2022, 410000),
    ('24680-C-14', 'Mercedes', 'Sprinter fourgon 5 t', 'car', P(said), 61350, 'diesel', 2023, 520000),
    ('13579-D-14', 'Dacia', 'Dokker utilitaire', 'car', P(houda), 38200, 'diesel', 2023, 165000),
    ('86420-E-14', 'Toyota', 'Hilux double cabine', 'car', P(imane), 72900, 'diesel', 2022, 340000),
]
old = {v.license_plate: v for v in Vehicle.search([])}
vehicles = []
for plate, b, m, vt, drv, km, fuel, yr, val in FLEET:
    bb = brand(b)
    mm = model(m, bb, vt)
    v = old.get(plate) or Vehicle.search([('license_plate', '=', plate)], limit=1)
    vals = {'model_id': mm.id, 'license_plate': plate, 'driver_id': drv.id, 'fuel_type': fuel,
            'acquisition_date': date(yr, 3, 15), 'car_value': val, 'color': 'Blanc'}
    if v:
        v.write(vals)
    else:
        v = Vehicle.create(vals)
    vehicles.append((v, km))

# Vehicles are in service: move them to the 'Inscrit' (registered) stage
reg = env['fleet.vehicle.state'].search([('name', 'in', ['Inscrit', 'Registered'])], limit=1)
if reg:
    Vehicle.search([]).write({'state_id': reg.id})

# Odometer history (3 readings per vehicle, spread over the last months)
Odo = env['fleet.vehicle.odometer']
for v, km in vehicles:
    if not Odo.search_count([('vehicle_id', '=', v.id)]):
        for i, (d, k) in enumerate([(today - timedelta(days=150), km - 14000), (today - timedelta(days=70), km - 6500), (today - timedelta(days=5), km)]):
            Odo.create({'vehicle_id': v.id, 'date': d, 'value': k, 'driver_id': v.driver_id.id})

# Service types
ST = env['fleet.service.type']
def stype(name):
    return ST.search([('name', '=', name)], limit=1) or ST.create({'name': name, 'category': 'service'})
vidange, pneus, visite, repar = (stype(n) for n in ('Vidange et filtres', 'Pneumatiques', 'Visite technique', 'Réparation mécanique'))
supplier = env['res.partner'].search([('name', '=', 'Garage Atlas Auto')], limit=1) or env['res.partner'].create({'name': 'Garage Atlas Auto', 'supplier_rank': 1, 'city': 'Kénitra', 'country_id': env.ref('base.ma').id})

Svc = env['fleet.vehicle.log.services']
plan = [(0, vidange, 1850, 100, 'Vidange 10W40 + filtres'), (0, pneus, 4200, 60, '2 pneus arrière'),
        (1, vidange, 1650, 80, 'Vidange + filtre à gasoil'), (1, visite, 380, 40, 'Visite technique annuelle'),
        (2, vidange, 2100, 45, 'Vidange moteur'), (3, vidange, 950, 30, 'Vidange + filtre à air'),
        (4, repar, 3600, 20, 'Remplacement plaquettes et disques'), (4, pneus, 5200, 55, '4 pneus tout terrain')]
for idx, st, amount, ago, desc in plan:
    v, km = vehicles[idx]
    if not Svc.search_count([('vehicle_id', '=', v.id), ('description', '=', desc)]):
        Svc.create({'vehicle_id': v.id, 'service_type_id': st.id, 'amount': amount, 'date': today - timedelta(days=ago),
                    'description': desc, 'vendor_id': supplier.id, 'purchaser_id': v.driver_id.id})

# Insurance contracts (one expiring soon to demo the alert)
Contract = env['fleet.vehicle.log.contract']
omn = env['fleet.service.type'].search([('name', '=', 'Omnium')], limit=1)
insurer = env['res.partner'].search([('name', '=', 'Wafa Assurance')], limit=1) or env['res.partner'].create({'name': 'Wafa Assurance', 'is_company': True, 'supplier_rank': 1, 'city': 'Casablanca'})
exp = [20, 120, 200, 260, 330]
for (v, km), days in zip(vehicles, exp):
    if not Contract.search_count([('vehicle_id', '=', v.id)]):
        Contract.create({'vehicle_id': v.id, 'cost_subtype_id': omn.id, 'insurer_id': insurer.id,
                         'start_date': today + timedelta(days=days) - timedelta(days=365), 'expiration_date': today + timedelta(days=days),
                         'amount': 9800 if v.model_id.name.startswith(('Mercedes', 'Sprinter')) else 6500, 'cost_frequency': 'yearly',
                         'ins_ref': 'WA-%s' % v.license_plate[:5]})

# Calendar events tied to real customers
Cal = env['calendar.event']
users = {u.login: u for u in env['res.users'].search([('login', 'in', ['gerant', 'commercial', 'magasinier'])])}

def cust(frag):
    return env['res.partner'].search([('name', 'ilike', frag)], limit=1)

events = [
    ('Visite de la ferme – Laâroussi', 'Ferme Laâroussi', 'commercial', 1, 9, 2, 'Sidi Slimane'),
    ('Livraison engrais – Coopérative Laitière du Gharb', 'Laitière du Gharb', 'magasinier', 2, 8, 3, 'Entrepôt Kénitra'),
    ('Démonstration goutte-à-goutte – Domaine Bouhlal', 'Bouhlal', 'commercial', 3, 10, 2, 'Souk El Arbaa'),
    ('Relance devis – Exploitation Haddad', 'Haddad', 'commercial', 4, 14, 1, 'Appel téléphonique'),
    ('Signature contrat annuel – Coopérative Al Amal', 'Al Amal', 'gerant', 6, 11, 2, 'Siège Agrhimou'),
    ('Conseil agronomique – Ferme Ouled Slama', 'Ouled Slama', 'commercial', 7, 9, 3, 'Ferme Ouled Slama'),
    ('Réunion hebdomadaire équipe', None, 'gerant', 2, 17, 1, 'Siège Agrhimou'),
    ('Inventaire physique du magasin', None, 'magasinier', 9, 8, 4, 'Entrepôt Kénitra'),
]
for name, frag, login, dd, hh, dur, loc in events:
    if Cal.search_count([('name', '=', name)]):
        continue
    u = users[login]
    parts = u.partner_id
    if frag and cust(frag):
        parts |= cust(frag)
    start = datetime(2026, 12, 5) + timedelta(days=dd, hours=hh)
    Cal.create({'name': name, 'start': start, 'stop': start + timedelta(hours=dur), 'user_id': u.id,
                'partner_ids': [(6, 0, parts.ids)], 'location': loc})

env.cr.commit()
print('FLEET', Vehicle.search_count([]), 'EVENTS', Cal.search_count([]), 'SERVICES', Svc.search_count([]), 'CONTRACTS', Contract.search_count([]))
