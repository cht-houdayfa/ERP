# Demo ERP "Agrhimou" (Kénitra). Run on a clone of grb_template with sale/purchase/stock/crm installed:
#   docker compose run --rm -T -e <passwords> odoo odoo shell -d agrhimou.grbsys.com --workers=0 < ops/demo_agrhimou_seed.py
# ALL company data, customers, suppliers, ICE/IF/RC/Patente, prices and taxes below are FICTIONAL demo values.
import os, random, uuid, base64, io
from datetime import datetime, timedelta, date
E = os.environ.get
random.seed(20261204)
NOW = datetime.now().replace(microsecond=0)
def dt(days_ago, hour=10): return (NOW - timedelta(days=days_ago)).replace(hour=hour, minute=random.randint(0, 59), second=0)

company = env.company
DOMAIN = 'agrhimou.grbsys.com'
ICE, IFN, RC, PAT = '001845726000071', '40235817', '18452', '25014936'
legal_footer = f"ICE : {ICE} · IF : {IFN} · RC Kénitra : {RC} · Patente : {PAT}"

# ---------- pricelist must be in MAD (template ships a USD default pricelist) ----------
env['product.pricelist'].with_context(active_test=False).search([]).write({'currency_id': env.company.currency_id.id, 'name': 'Tarif public'})
assert env.company.currency_id.name == 'MAD'
# ---------- identity ----------
from PIL import Image, ImageDraw
def make_logo():
    S = 600
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((20, 20, S - 20, S - 20), fill=(31, 107, 58, 255))
    # wheat ear: stem + grains
    d.line((300, 520, 300, 190), fill=(244, 196, 48, 255), width=14)
    for i in range(5):
        y = 200 + i * 55
        d.ellipse((300 - 70, y, 300 - 8, y + 36), fill=(244, 196, 48, 255))
        d.ellipse((300 + 8, y, 300 + 70, y + 36), fill=(244, 196, 48, 255))
    d.ellipse((276, 120, 324, 200), fill=(244, 196, 48, 255))
    b = io.BytesIO(); im.save(b, 'PNG'); return base64.b64encode(b.getvalue())
company.write({
    'name': 'Agrhimou', 'street': 'Zone industrielle, Route de Sidi Yahya', 'city': 'Kénitra', 'zip': '14000',
    'country_id': env.ref('base.ma').id, 'phone': '+212 5 37 00 00 00', 'email': 'contact@agrhimou.example.com',
    'website': 'https://agrhimou.grbsys.com', 'vat': IFN, 'company_registry': ICE,
    'report_footer': legal_footer + ' · Capital 1 000 000 MAD (démo)',
    'logo': make_logo(), 'primary_color': '#1F6B3A', 'secondary_color': '#F4C430',
    'external_report_layout_id': env.ref('web.external_layout_standard').id,
})
company.partner_id.write({'name': 'Agrhimou', 'lang': 'fr_FR', 'tz': 'Africa/Casablanca'})
env.ref('base.partner_root').write({'name': 'Agrhimou'})
env.cr.execute("""update ir_ui_menu set name = (select jsonb_object_agg(k, %s::text) from jsonb_object_keys(name) k)
                  where parent_id is null and name::text ilike '%%GRB%%'""", ('Agrhimou',))
icp = env['ir.config_parameter'].sudo()
icp.set_param('database.uuid', str(uuid.uuid4())); icp.set_param('database.secret', str(uuid.uuid4()))
icp.set_param('web.base.url', 'https://' + DOMAIN); icp.set_param('web.base.url.freeze', 'True')
bank_partner = env['res.partner.bank'].create({'acc_number': '011 780 0000123456789012 34', 'partner_id': company.partner_id.id,
                                               'bank_id': env['res.bank'].create({'name': 'Banque Démo (fictive)'}).id})
env.cr.execute("update res_partner_bank set allow_out_payment = true"); env.invalidate_all()  # no 'untrusted bank account' popup on invoices
# (l10n_ma already prints the customer's ICE on invoices; IF shown as Tax ID)

# ---------- accounting config ----------
sale20 = env['account.tax'].browse(11); sale10 = env['account.tax'].search([('name', '=', '10% 89'), ('type_tax_use', '=', 'sale')], limit=1)
pur20 = env['account.tax'].browse(55)
sale20.name = 'TVA 20% (vente)'; pur20.name = 'TVA 20% (achat)'
sale20.price_include_override = 'tax_excluded'
term30 = env['account.payment.term'].search([('name', '=', '30 Days')], limit=1)
term_imm = env['account.payment.term'].search([('name', '=', 'Immediate Payment')], limit=1)

# ---------- products ----------
cat_root = env['product.category'].create({'name': 'Agrhimou'})
def cat(fr, ar):
    c = env['product.category'].create({'name': fr, 'parent_id': cat_root.id})
    c.with_context(lang='ar_001').name = ar; return c
cats = {k: cat(*v) for k, v in {
    'eng': ('Engrais', 'الأسمدة'), 'sem': ('Semences et plants', 'البذور'), 'phy': ('Protection des cultures', 'حماية النباتات'),
    'irr': ('Irrigation', 'السقي'), 'ali': ('Alimentation animale', 'الأعلاف'), 'mat': ('Matériel et équipement', 'المعدات')}.items()}
# code, fr, ar, cat, price HT, cost, stock-start
P = [
 ('ENG-NPK', 'Engrais NPK 15-15-15 (sac 50 kg)', 'سماد NPK 15-15-15 (كيس 50 كلغ)', 'eng', 285, 218, 600),
 ('ENG-AMM', 'Ammonitrate 33,5 % (sac 50 kg)', 'أمونيتر 33.5% (كيس 50 كلغ)', 'eng', 262, 201, 500),
 ('ENG-URE', 'Urée 46 % (sac 50 kg)', 'يوريا 46% (كيس 50 كلغ)', 'eng', 318, 247, 400),
 ('ENG-SOP', 'Sulfate de potasse (sac 50 kg)', 'سلفات البوتاسيوم (كيس 50 كلغ)', 'eng', 430, 345, 250),
 ('ENG-FOL', 'Engrais foliaire liquide 5 L', 'سماد ورقي سائل 5 لتر', 'eng', 189, 132, 220),
 ('SEM-MAI', 'Semences de maïs hybride (sac 25 kg)', 'بذور الذرة الهجينة (كيس 25 كلغ)', 'sem', 1480, 1150, 120),
 ('SEM-BLE', 'Semences de blé tendre certifiées (sac 50 kg)', 'بذور القمح اللين المعتمدة (كيس 50 كلغ)', 'sem', 495, 398, 300),
 ('SEM-BET', 'Semences de betterave (unité 100 000 graines)', 'بذور الشمندر (وحدة 100 ألف حبة)', 'sem', 920, 705, 90),
 ('SEM-TOM', 'Semences de tomate (boîte 10 g)', 'بذور الطماطم (علبة 10 غ)', 'sem', 155, 98, 260),
 ('PHY-HER', 'Herbicide sélectif céréales 1 L', 'مبيد أعشاب انتقائي للحبوب 1 لتر', 'phy', 168, 112, 340),
 ('PHY-FON', 'Fongicide cuivrique (5 kg)', 'مبيد فطري نحاسي (5 كلغ)', 'phy', 325, 242, 180),
 ('PHY-INS', 'Insecticide polyvalent 1 L', 'مبيد حشري متعدد الاستعمالات 1 لتر', 'phy', 214, 148, 210),
 ('IRR-GAG', 'Gaine goutte-à-goutte 16 mm (rouleau 400 m)', 'أنبوب التنقيط 16 مم (لفة 400 م)', 'irr', 895, 684, 140),
 ('IRR-RAC', 'Raccord PVC 50 mm', 'وصلة PVC 50 مم', 'irr', 19, 10.5, 900),
 ('IRR-POM', 'Pompe de surface 3 CV', 'مضخة سطحية 3 أحصنة', 'irr', 4250, 3320, 28),
 ('IRR-VAN', 'Électrovanne 2 pouces', 'صمام كهربائي 2 بوصة', 'irr', 655, 472, 55),
 ('IRR-FIL', 'Filtre à tamis 2 pouces', 'مصفاة شبكية 2 بوصة', 'irr', 340, 240, 70),
 ('ALI-BOV', 'Aliment bovin lait (sac 40 kg)', 'علف الأبقار الحلوب (كيس 40 كلغ)', 'ali', 212, 170, 700),
 ('ALI-FOI', 'Foin pressé (botte)', 'تبن مضغوط (حزمة)', 'ali', 46, 33, 800),
 ('ALI-MIN', 'Complément minéral (seau 20 kg)', 'مكمل معدني (دلو 20 كلغ)', 'ali', 342, 262, 110),
 ('MAT-SEC', 'Sécateur professionnel', 'مقص تقليم احترافي', 'mat', 125, 82, 160),
 ('MAT-BAC', 'Bâche plastique serre 200 µ (m²)', 'غطاء بلاستيكي للبيوت المحمية 200 ميكرون (م²)', 'mat', 12.5, 7.6, 3000),
 ('MAT-GAN', 'Gants de travail (paire)', 'قفازات عمل (زوج)', 'mat', 26, 14, 500),
 ('MAT-PUL', 'Pulvérisateur à dos 16 L', 'رشاش ظهري 16 لتر', 'mat', 385, 272, 85),
]
prod = {}
for code, fr, ar, c, price, cost, _s in P:
    t = env['product.template'].create({
        'name': fr, 'default_code': code, 'type': 'consu', 'is_storable': True, 'categ_id': cats[c].id,
        'list_price': price, 'standard_price': cost, 'taxes_id': [(6, 0, sale20.ids)], 'supplier_taxes_id': [(6, 0, pur20.ids)],
        'sale_ok': True, 'purchase_ok': True})
    t.with_context(lang='ar_001').name = ar
    prod[code] = t.product_variant_id

# ---------- partners ----------
ma = env.ref('base.ma').id
def partner(name, city, ice, ifn, supplier=False, phone=None, comp=True, street=None, lang='fr_FR'):
    return env['res.partner'].create({
        'name': name, 'is_company': comp, 'city': city, 'country_id': ma, 'company_registry': ice, 'vat': ifn,
        'street': street or 'Route principale', 'phone': phone or '+212 6 %02d %02d %02d %02d' % tuple(random.randint(10, 99) for _ in range(4)),
        'email': name.lower().split(' ')[0].replace("'", '').replace('é', 'e') + '@example.com', 'lang': lang,
        'supplier_rank': 1 if supplier else 0, 'customer_rank': 0 if supplier else 1,
        'property_payment_term_id': (term30.id if (not supplier and random.random() < .6) else False)})
def ice(): return ''.join(str(random.randint(0, 9)) for _ in range(15))
def ifn(): return ''.join(str(random.randint(0, 9)) for _ in range(8))
supp = [partner(n, c, ice(), ifn(), True) for n, c in [
    ('Maghreb Fertil SARL', 'Casablanca'), ('AgroSem Maroc SA', 'Meknès'), ('Phyto Atlas SARL', 'Agadir'),
    ('Hydro Irrig Tanger SARL', 'Tanger'), ('Nutri Élevage Gharb SA', 'Kénitra'), ('Outillage Agricole de Fès', 'Fès')]]
cust = [partner(n, c, ice(), ifn()) for n, c in [
    ('Ferme Ouled Slama', 'Sidi Slimane'), ('Coopérative Al Amal – تعاونية الأمل', 'Sidi Allal Tazi'),
    ('Domaine Bouhlal', 'Souk El Arbaa'), ('SCEA Mechra Bel Ksiri', 'Mechra Bel Ksiri'),
    ('Ferme Laâroussi', 'Sidi Slimane'), ('Coopérative Laitière du Gharb', 'Sidi Kacem'),
    ('Exploitation Haddad', 'Moulay Bousselham'), ('Pépinière Al Khadra', 'Kénitra'),
    ('Agro Primeurs Larache', 'Larache'), ('Ferme Benkirane', 'Ouezzane'),
    ('Coopérative Chourouk – تعاونية الشروق', 'Had Kourt'), ('Ferme Zniber', 'Khémisset'),
    ('Domaine Sebbar', 'Sidi Yahya du Gharb'), ('SARL Agri Rabat-Salé', 'Salé')]]
cust += [partner(n, c, ice() if False else False, False, comp=False) for n, c in [
    ('Mohamed El Idrissi', 'Dar Bel Amri'), ('Abdelkrim Tazi', 'Sidi Allal Tazi'), ('Fatima Zahra Alaoui', 'Kénitra')]]
big = cust[:6]

# ---------- users / employees ----------
admin = env.ref('base.user_admin')
admin.write({'login': 'gerant', 'name': 'Gérant Agrhimou', 'lang': 'fr_FR', 'tz': 'Africa/Casablanca', 'email': 'gerant@agrhimou.example.com'})
if E('GERANT_PW'): admin.password = E('GERANT_PW')
g = lambda x: env.ref(x).id
def mkuser(login, name, pw, lang, groups):
    return env['res.users'].create({'login': login, 'name': name, 'password': pw, 'lang': lang, 'tz': 'Africa/Casablanca',
        'email': f'{login}@agrhimou.example.com', 'groups_id': [(6, 0, [g('base.group_user')] + [g(x) for x in groups])]})
u_com = mkuser('commercial', 'Youssef Commercial', E('COMMERCIAL_PW'), 'ar_001', ['sales_team.group_sale_manager', 'account.group_account_invoice'])
u_mag = mkuser('magasinier', 'Karim Magasinier', E('MAGASINIER_PW'), 'fr_FR', ['stock.group_stock_manager', 'purchase.group_purchase_user'])
for n, j in [('Houda Benali', 'Directrice commerciale'), ('Said Idrissi', 'Responsable magasin'), ('Nadia Fassi', 'Comptable (démo)'),
             ('Rachid Amrani', 'Chauffeur-livreur'), ('Imane Tahiri', 'Conseillère agronome')]:
    env['hr.employee'].create({'name': n, 'job_title': j})

# ---------- stock + history ----------
wh = env['stock.warehouse'].search([('company_id', '=', company.id)], limit=1)
wh.name = 'Entrepôt Kénitra'
bank_j = env['account.journal'].search([('type', '=', 'bank'), ('company_id', '=', company.id)], limit=1)
cash_j = env['account.journal'].search([('type', '=', 'cash'), ('company_id', '=', company.id)], limit=1)

def backdate_pickings(pickings, when):
    for p in pickings:
        env.cr.execute("update stock_picking set date_done=%s, scheduled_date=%s, date=%s where id=%s", (when, when, when, p.id))
        env.cr.execute("update stock_move set date=%s where picking_id=%s", (when, p.id))
        env.cr.execute("update stock_move_line set date=%s where picking_id=%s", (when, p.id))
        env.cr.execute("update stock_valuation_layer set create_date=%s where stock_move_id in (select id from stock_move where picking_id=%s)", (when, p.id))

def receive_or_deliver(order, when):
    pk = order.picking_ids.filtered(lambda p: p.state not in ('done', 'cancel'))
    for p in pk:
        p.action_assign()
        for m in p.move_ids:
            m.quantity = m.product_uom_qty
        p.with_context(skip_backorder=True, skip_sms=True, force_period_date=when.date()).button_validate()
    backdate_pickings(pk, when)

def pay(inv, when, journal=None):
    reg = env['account.payment.register'].with_context(active_model='account.move', active_ids=inv.ids).create({
        'payment_date': when.date(), 'journal_id': (journal or random.choice([bank_j, bank_j, cash_j])).id})
    reg.action_create_payments()

# initial stock via purchase orders (also gives purchase history), 80 → 50 days ago
by_supplier = {0: ['ENG-NPK', 'ENG-AMM', 'ENG-URE', 'ENG-SOP', 'ENG-FOL'], 1: ['SEM-MAI', 'SEM-BLE', 'SEM-BET', 'SEM-TOM'],
               2: ['PHY-HER', 'PHY-FON', 'PHY-INS'], 3: ['IRR-GAG', 'IRR-RAC', 'IRR-POM', 'IRR-VAN', 'IRR-FIL'],
               4: ['ALI-BOV', 'ALI-FOI', 'ALI-MIN'], 5: ['MAT-SEC', 'MAT-BAC', 'MAT-GAN', 'MAT-PUL']}
start = {c: s for c, *_r, s in P}
cost = {c: co for c, _f, _a, _ca, _p, co, _s in P}
def make_po(sup, lines, days_ago, receive=True, bill=True, pay_bill=True, confirm=True):
    when = dt(days_ago)
    po = env['purchase.order'].create({'partner_id': sup.id, 'date_order': when,
        'order_line': [(0, 0, {'product_id': prod[c].id, 'product_qty': q, 'price_unit': cost[c], 'date_planned': when + timedelta(days=3)}) for c, q in lines]})
    if not confirm:
        return po
    po.button_confirm(); po.date_order = when; po.date_approve = when
    w2 = when + timedelta(days=2)
    if receive:
        receive_or_deliver(po, w2)
    if receive and bill:
        po.action_create_invoice(); b = po.invoice_ids[-1]
        b.invoice_date = w2.date(); b.ref = 'FA-%s-%04d' % (sup.id, random.randint(1, 9999)); b.action_post()
        if pay_bill: pay(b, w2 + timedelta(days=random.randint(5, 28)) if (w2 + timedelta(days=20)) < NOW else NOW)
    return po
for i, sup in enumerate(supp):
    make_po(sup, [(c, int(start[c] * 1.15)) for c in by_supplier[i]], 78 - i * 3)
# replenishments (mid period) + current open purchases
make_po(supp[0], [('ENG-NPK', 200), ('ENG-AMM', 150)], 30)
make_po(supp[4], [('ALI-BOV', 250)], 22, pay_bill=False)
make_po(supp[3], [('IRR-GAG', 40), ('IRR-VAN', 20)], 15, pay_bill=False)
make_po(supp[2], [('PHY-HER', 120), ('PHY-FON', 60)], 6, bill=False)           # received, bill awaited
make_po(supp[1], [('SEM-BLE', 200)], 3, receive=False)                         # confirmed, awaiting receipt
make_po(supp[5], [('MAT-PUL', 30), ('MAT-SEC', 60)], 1, confirm=False)         # RFQ draft
make_po(supp[0], [('ENG-URE', 150), ('ENG-SOP', 80)], 1, confirm=False)
env.cr.commit()

# reordering rules (trigger "to order" suggestions)
for c, mn, mx in [('ENG-NPK', 150, 500), ('ENG-URE', 100, 350), ('ALI-BOV', 120, 600), ('IRR-GAG', 30, 120), ('SEM-BLE', 80, 300), ('PHY-INS', 60, 200)]:
    env['stock.warehouse.orderpoint'].create({'product_id': prod[c].id, 'warehouse_id': wh.id, 'location_id': wh.lot_stock_id.id,
                                              'product_min_qty': mn, 'product_max_qty': mx})

# sales history: 70 days
codes = list(prod)
weights = {c: (5 if c.startswith(('ENG', 'ALI')) else 2 if c.startswith(('PHY', 'SEM', 'MAT')) else 1) for c in codes}
def pick_lines(big_buyer):
    chosen = random.choices(codes, weights=[weights[c] for c in codes], k=random.randint(1, 4))
    lines = []
    for c in dict.fromkeys(chosen):
        if c in ('IRR-POM',): q = random.randint(1, 2)
        elif c in ('IRR-GAG', 'IRR-VAN', 'IRR-FIL', 'SEM-MAI', 'SEM-BET'): q = random.randint(1, 6)
        elif c in ('MAT-BAC',): q = random.randint(50, 300)
        elif c in ('IRR-RAC', 'MAT-GAN'): q = random.randint(10, 60)
        else: q = random.randint(10, 80) if big_buyer else random.randint(1, 15)
        lines.append((0, 0, {'product_id': prod[c].id, 'product_uom_qty': q}))
    return lines
def make_so(days_ago, state):
    cu = random.choice(cust); big_buyer = cu in big
    when = dt(days_ago)
    so = env['sale.order'].create({'partner_id': cu.id, 'date_order': when, 'order_line': pick_lines(big_buyer),
                                   'payment_term_id': cu.property_payment_term_id.id or term_imm.id})
    if state == 'quote':
        return so
    so.action_confirm(); so.date_order = when
    if state == 'confirmed':
        return so
    w2 = when + timedelta(days=random.randint(0, 2))
    receive_or_deliver(so, w2)
    if state == 'delivered':
        return so
    inv = so._create_invoices(); inv.invoice_date = w2.date(); inv.action_post()
    if state == 'paid':
        due = inv.invoice_date_due
        paid_on = min(NOW, datetime.combine(due, datetime.min.time()) - timedelta(days=random.randint(0, 8)) if due else w2)
        pay(inv, max(paid_on, w2))
    return so
plan = []
for d in range(70, 6, -1):
    for _ in range(random.choice([0, 1, 1, 1, 2])):
        r = random.random()
        plan.append((d, 'paid' if (r < .72 or d > 45) else 'invoiced' if r < .92 else 'delivered'))
plan += [(5, 'delivered'), (4, 'invoiced'), (3, 'confirmed'), (2, 'confirmed'), (2, 'quote'), (1, 'quote'), (1, 'quote'), (0, 'quote'), (0, 'confirmed')]
n = 0
for d, st in plan:
    try:
        make_so(d, st); n += 1
    except Exception as ex:
        env.cr.rollback(); print('SO skipped', d, st, repr(ex)[:150])
        continue
    if n % 10 == 0: env.cr.commit()
env.cr.commit()

# CRM
env['crm.lead'].create([
    {'name': 'Équipement goutte-à-goutte 25 ha', 'partner_id': cust[2].id, 'expected_revenue': 185000, 'probability': 60},
    {'name': 'Contrat annuel engrais – coopérative', 'partner_id': cust[1].id, 'expected_revenue': 420000, 'probability': 40},
    {'name': 'Aliment bovin – livraison mensuelle', 'partner_id': cust[5].id, 'expected_revenue': 96000, 'probability': 75},
    {'name': 'Semences blé – campagne 2027', 'partner_id': cust[4].id, 'expected_revenue': 58000, 'probability': 30},
    {'name': 'Pépinière : bâches et fertigation', 'partner_id': cust[7].id, 'expected_revenue': 72000, 'probability': 20}])
# Fleet (delivery trucks)
try:
    brand = env['fleet.vehicle.model.brand'].create({'name': 'Camion (démo)'})
    model = env['fleet.vehicle.model'].create({'name': 'Plateau 3,5 t', 'brand_id': brand.id})
    for plate in ('12345-A-14', '67890-B-14'):
        env['fleet.vehicle'].create({'model_id': model.id, 'license_plate': plate})
except Exception as ex:
    env.cr.rollback(); print('fleet skipped', repr(ex)[:120])
random.seed(7)
users = [env.ref('base.user_admin'), env['res.users'].search([('login', '=', 'commercial')])]
for so in env['sale.order'].search([]):
    u = random.choice(users + users[:1]); so.user_id = u
    for inv in so.invoice_ids: inv.invoice_user_id = u
env['crm.lead'].search([]).write({'user_id': users[1].id})
env.ref('base.user_admin').action_id = env.ref('spreadsheet_dashboard.ir_actions_dashboard_action').id
env['res.users'].search([('login', '=', 'commercial')]).action_id = env.ref('sale.action_quotations_with_onboarding').id
env['res.users'].search([('login', '=', 'magasinier')]).action_id = env.ref('stock.action_picking_tree_all').id
print('cur', env.company.currency_id.name, [ (c.name,c.active) for c in env['res.currency'].with_context(active_test=False).search([('name','in',['USD','MAD'])])])
# no SMS confirmation popup on deliveries (stock_sms from the template), no SMS gateway in the demo
for f in ('stock_move_sms_validation', 'stock_confirmation_sms' ):
    if f in company._fields: company[f] = False
env.cr.commit()
print('SEED OK | SO', n, '| products', len(prod))
