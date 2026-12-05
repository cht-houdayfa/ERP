"""Optional GENERIC demo pack (company 'Société Démo'): clients, employees, fleet, maintenance, insurance, calendar.
Not part of the template; apply on a demo database only. Idempotent.
  docker compose run --rm -T -e DEMO_NAME="Société Démo" odoo odoo shell -d <db> --workers=0 --no-http < ops/demo_pack_generic.py
"""
import os
from datetime import date, datetime, timedelta

today = date.today()
env.company.write({'name': os.environ.get('DEMO_NAME', 'Société Démo')})
env.company.partner_id.name = env.company.name
ma = env.ref('base.ma')
Partner = env['res.partner']

# --- Clients (generic names) ---
clients = []
for n, city in (('Établissements Alpha', 'Casablanca'), ('Société Bêta Distribution', 'Rabat'), ('Coopérative Gamma', 'Kénitra'),
                ('Atelier Delta', 'Fès'), ('Groupe Oméga Services', 'Tanger'), ('Maison Sigma', 'Marrakech')):
    p = Partner.search([('name', '=', n)], limit=1) or Partner.create(
        {'name': n, 'is_company': True, 'customer_rank': 1, 'city': city, 'country_id': ma.id, 'email': 'contact@%s.example.com' % n.split()[1].lower().replace('ê', 'e').replace('é', 'e')})
    clients.append(p)

# --- Employees ---
def emp(name, title):
    return env['hr.employee'].search([('name', '=', name)], limit=1) or env['hr.employee'].create({'name': name, 'job_title': title})
sara = emp('Sara Bennani', 'Directrice commerciale')
omar = emp('Omar Tazi', 'Chauffeur-livreur')
karim = emp('Karim Idrissi', 'Responsable magasin')
leila = emp('Leila Chraibi', 'Comptable')
yassine = emp('Yassine Fassi', 'Chauffeur-livreur')

# --- Fleet ---
Brand, Model, Vehicle = env['fleet.vehicle.model.brand'], env['fleet.vehicle.model'], env['fleet.vehicle']
def brand(n):
    return Brand.search([('name', '=ilike', n)], limit=1) or Brand.create({'name': n})
def model(n, b):
    return Model.search([('name', '=', n), ('brand_id', '=', b.id)], limit=1) or Model.create({'name': n, 'brand_id': b.id})
FLEET = [('11111-A-6', 'Isuzu', 'NPR 3,5 t plateau', omar, 120400, 2021, 380000),
         ('22222-B-6', 'Renault', 'Master fourgon', yassine, 83900, 2022, 395000),
         ('33333-C-6', 'Dacia', 'Dokker utilitaire', sara, 41200, 2023, 165000)]
reg = env['fleet.vehicle.state'].search([('name', 'in', ['Inscrit', 'Registered'])], limit=1)
vehicles = []
for plate, b, m, drv, km, yr, val in FLEET:
    mm = model(m, brand(b))
    vals = {'model_id': mm.id, 'license_plate': plate, 'driver_id': drv.work_contact_id.id, 'fuel_type': 'diesel',
            'acquisition_date': date(yr, 3, 15), 'car_value': val, 'color': 'Blanc'}
    if reg:
        vals['state_id'] = reg.id
    v = Vehicle.search([('license_plate', '=', plate)], limit=1)
    v.write(vals) if v else None
    v = v or Vehicle.create(vals)
    vehicles.append((v, km))
Odo = env['fleet.vehicle.odometer']
for v, km in vehicles:
    if not Odo.search_count([('vehicle_id', '=', v.id)]):
        for d, k in ((today - timedelta(days=150), km - 14000), (today - timedelta(days=70), km - 6500), (today - timedelta(days=5), km)):
            Odo.create({'vehicle_id': v.id, 'date': d, 'value': k, 'driver_id': v.driver_id.id})
ST = env['fleet.service.type']
def stype(n):
    return ST.search([('name', '=', n)], limit=1) or ST.create({'name': n, 'category': 'service'})
garage = Partner.search([('name', '=', 'Garage Central')], limit=1) or Partner.create({'name': 'Garage Central', 'supplier_rank': 1, 'city': 'Casablanca', 'country_id': ma.id})
Svc = env['fleet.vehicle.log.services']
for idx, n, amount, ago, desc in ((0, 'Vidange et filtres', 1850, 100, 'Vidange + filtres'), (0, 'Pneumatiques', 4200, 60, 'Pneus arrière'),
                                  (1, 'Visite technique', 380, 40, 'Visite technique annuelle'), (2, 'Vidange et filtres', 950, 30, 'Vidange + filtre à air')):
    v, _ = vehicles[idx]
    if not Svc.search_count([('vehicle_id', '=', v.id), ('description', '=', desc)]):
        Svc.create({'vehicle_id': v.id, 'service_type_id': stype(n).id, 'amount': amount, 'date': today - timedelta(days=ago),
                    'description': desc, 'vendor_id': garage.id, 'purchaser_id': v.driver_id.id})
insurer = Partner.search([('name', '=', 'Assurance Atlas')], limit=1) or Partner.create({'name': 'Assurance Atlas', 'is_company': True, 'supplier_rank': 1, 'city': 'Casablanca'})
omn = ST.search([('name', '=', 'Omnium')], limit=1)
Contract = env['fleet.vehicle.log.contract']
for (v, _), days in zip(vehicles, (20, 150, 280)):
    if omn and not Contract.search_count([('vehicle_id', '=', v.id)]):
        Contract.create({'vehicle_id': v.id, 'cost_subtype_id': omn.id, 'insurer_id': insurer.id,
                         'start_date': today + timedelta(days=days) - timedelta(days=365), 'expiration_date': today + timedelta(days=days),
                         'amount': 6500, 'cost_frequency': 'yearly'})

# --- Calendar ---
Cal = env['calendar.event']
admin = env.ref('base.user_admin')
for i, (title, c, dd, hh, dur, loc) in enumerate((
        ('Visite client – %s', clients[0], 1, 9, 2, 'Chez le client'), ('Livraison – %s', clients[1], 2, 8, 3, 'Entrepôt'),
        ('Démonstration produits – %s', clients[2], 3, 10, 2, 'Showroom'), ('Relance devis – %s', clients[3], 4, 14, 1, 'Téléphone'),
        ('Signature contrat – %s', clients[4], 6, 11, 2, 'Siège'), ('Réunion hebdomadaire équipe', None, 2, 17, 1, 'Siège'),
        ('Inventaire physique du magasin', None, 9, 8, 4, 'Entrepôt'))):
    name = title % c.name if c else title
    if Cal.search_count([('name', '=', name)]):
        continue
    start = datetime.combine(today, datetime.min.time()) + timedelta(days=dd, hours=hh)
    Cal.create({'name': name, 'start': start, 'stop': start + timedelta(hours=dur), 'user_id': admin.id,
                'partner_ids': [(6, 0, (admin.partner_id | (c or Partner)).ids)], 'location': loc})
env.cr.commit()
print('DEMO PACK OK |', env.company.name, '| clients', len(clients), '| vehicles', Vehicle.search_count([]), '| events', Cal.search_count([]))
