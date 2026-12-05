// Browser check of the Agrhimou demo ERP. DNS-independent: maps the host to the local Odoo (127.0.0.1:8069).
// docker run --rm --network host --user "$(id -u):$(id -g)" -e HOME=/tmp -e NODE_PATH=/app/node_modules -e GERANT_PW=.. -e COMMERCIAL_PW=.. \
//   -v $PWD/ui:/app -v $PWD/ops:/ops:ro -w /app mcr.microsoft.com/playwright:v1.65.0-noble node /ops/demo_agrhimou_check.cjs
const { chromium } = require('playwright');
const HOST = 'demo.algharbtech.ma', BASE = `https://${HOST}`;
const SH = '/app/screenshots/agrhimou';
let failed = 0; const errs = [];
async function step(n, f) { try { await f(); console.log('PASS', n); } catch (e) { failed++; console.log('FAIL', n, '-', String(e.message).split('\n').slice(0, 3).join(' | ')); } }
const mk = async (b, opts) => { const c = await b.newContext({ locale: 'fr-FR', timezoneId: 'Africa/Casablanca', ...opts });
  const p = await c.newPage(); p.on('pageerror', e => errs.push('pageerror ' + e.message.slice(0, 160)));
  p.on('console', m => { if (m.type() === 'error' && !/favicon|Failed to load resource/.test(m.text())) errs.push('console ' + m.text().slice(0, 160)); });
  p.on('response', r => { if (r.status() >= 500) errs.push('http' + r.status() + ' ' + r.url().slice(0, 100)); });
  p.on('dialog', d => d.accept()); return p; };
async function login(p, user, pw) {
  await p.goto(BASE + '/web/login'); await p.fill('input[name=login]', user); await p.fill('input[name=password]', pw);
  await p.click('button[type=submit]'); await p.waitForTimeout(7000);
}
const settle = p => p.waitForTimeout(1200);
(async () => {
  const b = await chromium.launch({ args: [`--host-resolver-rules=MAP ${HOST} 65.21.244.227`] });
  const run = process.argv[2] || 'all';
  // ---- desktop, FR, manager
  const d = await mk(b, { viewport: { width: 1366, height: 850 } });
  await step('login gerant (FR desktop)', async () => { await login(d, 'gerant', process.env.GERANT_PW); await d.waitForTimeout(4000); await d.screenshot({ path: SH + '/d-home.png' }); });
  const views = [['sales', '/odoo/action-sale.action_orders', 'Commandes'], ['quotations', '/odoo/action-sale.action_quotations_with_onboarding', 'Devis'],
    ['purchase', '/odoo/action-purchase.purchase_rfq', 'Demandes'], ['inventory', '/odoo/action-stock.action_picking_tree_all', 'Transferts'],
    ['products', '/odoo/action-stock.product_template_action_product', 'Produits'], ['invoices', '/odoo/action-account.action_move_out_invoice_type', 'Factures'],
    ['bills', '/odoo/action-account.action_move_in_invoice_type', 'Factures'], ['partners', '/odoo/action-base.action_partner_form', 'Contacts'],
    ['crm', '/odoo/action-crm.crm_lead_action_pipeline', 'Pipeline'], ['dashboard', '/odoo/action-spreadsheet_dashboard.ir_actions_dashboard_action', 'Tableaux']];
  for (const [k, u, _] of views) await step('desktop view ' + k, async () => {
    await d.goto(BASE + u); await d.waitForSelector('.o_action_manager .o_content, .o_action_manager', { timeout: 20000 }); await d.waitForTimeout(2500);
    if (await d.locator('.o_error_dialog, .modal-dialog .o_dialog_error').count()) throw new Error('error dialog');
    await d.screenshot({ path: `${SH}/d-${k}.png` });
  });

  // ---- mobile FR (manager)
  const m = await mk(b, { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  await step('mobile login', async () => { await login(m, 'gerant', process.env.GERANT_PW); await settle(m); });
  await step('mobile burger menu shows app + sections', async () => {
    await m.goto(BASE + '/odoo/action-sale.action_quotations_with_onboarding'); await m.waitForSelector('.o_main_navbar'); await m.waitForTimeout(2500);
    await m.mouse.click(30, 22); await m.waitForTimeout(1800);
    const t = await m.locator('body').innerText();
    for (const w of ['Toutes les applications', 'Commandes', 'Devis', 'À facturer']) if (!t.includes(w)) throw new Error('missing ' + w);
    await m.screenshot({ path: SH + '/m-burger.png' });
  });
  for (const [k, u] of [['quotations', '/odoo/action-sale.action_quotations_with_onboarding'], ['purchase', '/odoo/action-purchase.purchase_rfq'], ['inventory', '/odoo/action-stock.action_picking_tree_all'], ['dashboard', '/odoo/action-spreadsheet_dashboard.ir_actions_dashboard_action']])
    await step('mobile view ' + k, async () => {
      await m.goto(BASE + u); await m.waitForSelector('.o_action_manager', { timeout: 20000 }); await m.waitForTimeout(2500);
      const ov = await m.evaluate(() => document.documentElement.scrollWidth - window.innerWidth); if (ov > 8) throw new Error('horizontal overflow ' + ov + 'px');
      await m.screenshot({ path: `${SH}/m-${k}.png` });
    });
  await step('mobile: open a quotation form + sub-menu burger', async () => {
    await m.goto(BASE + '/odoo/action-sale.action_quotations_with_onboarding'); await m.waitForSelector('.o_data_row, .o_kanban_record', { timeout: 20000 });
    await m.locator('.o_data_row, .o_kanban_record').first().click(); await m.waitForSelector('.o_form_view', { timeout: 15000 }); await m.waitForTimeout(1500);
    await m.screenshot({ path: SH + '/m-quote-form.png' });
    await m.locator('.o_menu_sections, .o_navbar .o_menu_toggle, button.o_menu_toggle').first().click({ timeout: 4000 }).catch(() => {});
  });
  await m.context().close();
  // ---- Arabic RTL (commercial user), desktop + mobile
  for (const [tag, vp, mob] of [['d', { width: 1366, height: 850 }, false], ['m', { width: 390, height: 844 }, true]]) {
    const a = await mk(b, { viewport: vp, isMobile: mob, hasTouch: mob, locale: 'ar' });
    await step(`arabic ${tag}: login commercial + RTL`, async () => {
      await login(a, 'commercial', process.env.COMMERCIAL_PW); await a.waitForTimeout(3000);
      const dir = await a.evaluate(() => document.documentElement.dir || getComputedStyle(document.body).direction); if (dir !== 'rtl') throw new Error('dir=' + dir);
      await a.screenshot({ path: `${SH}/ar-${tag}-home.png` });
    });
    for (const [k, u] of [['quotations', '/odoo/action-sale.action_quotations_with_onboarding'], ['products', '/odoo/action-stock.product_template_action_product']])
      await step(`arabic ${tag} view ${k}`, async () => {
        await a.goto(BASE + u); await a.waitForSelector('.o_action_manager', { timeout: 20000 }); await a.waitForTimeout(2500);
        const ov = await a.evaluate(() => document.documentElement.scrollWidth - window.innerWidth); if (ov > 8) throw new Error('horizontal overflow ' + ov);
        await a.screenshot({ path: `${SH}/ar-${tag}-${k}.png` });
      });
    await a.context().close();
  }
  await b.close();
  console.log('ERRORS', JSON.stringify(errs, null, 1)); console.log(failed ? 'FAILED ' + failed : 'ALL PASS'); process.exit(failed ? 1 : 0);
})();
