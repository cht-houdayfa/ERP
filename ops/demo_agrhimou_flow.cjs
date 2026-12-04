// UI scenarios: full sales flow + purchase flow (Agrhimou demo), driven through the real Odoo backend UI.
const { chromium } = require('playwright');
const HOST = 'agrhimou.grbsys.com', BASE = `https://${HOST}`, SH = '/app/screenshots/agrhimou';
let failed = 0; const errs = [];
let PG; async function step(n, f) { try { await f(); console.log('PASS', n); } catch (e) { failed++; try { await PG.screenshot({ path: SH + '/fail-' + n.replace(/\W+/g, '_') + '.png' }); } catch (_) {} console.log('FAIL', n, '-', String(e.message).split('\n').slice(0, 4).join(' | ')); } }
async function m2o(p, field, text, scope = '') {
  const inp = p.locator(`${scope} div[name=${field}] input`).first();
  await inp.click(); await inp.fill(text); await p.waitForTimeout(900);
  await p.locator('.o-autocomplete--dropdown-item a').first().click(); await p.waitForTimeout(500);
}
const shot = (p, n) => p.screenshot({ path: `${SH}/flow-${n}.png` });
async function save(p) { const b = p.locator('.o_form_button_save'); if (await b.isVisible().catch(() => false)) { await b.click(); await p.waitForTimeout(1200); } }
async function btn(p, name, scope = '') { const b = p.locator(`${scope} button[name=${name}]`).first(); await b.waitFor({ timeout: 15000 }); await b.click(); await p.waitForTimeout(1800); }
(async () => {
  const b = await chromium.launch({ args: [`--host-resolver-rules=MAP ${HOST} 65.21.244.227`] });
  const c = await b.newContext({ locale: 'fr-FR', timezoneId: 'Africa/Casablanca', viewport: { width: 1366, height: 900 } });
  const p = await c.newPage(); PG = p;
  p.on('pageerror', e => errs.push('pageerror ' + e.message.slice(0, 160)));
  p.on('console', m => { if (m.type() === 'error' && !/favicon|Failed to load resource|websocket|bus/i.test(m.text())) errs.push('console ' + m.text().slice(0, 160)); });
  p.on('dialog', d => d.accept());
  await p.goto(BASE + '/web/login'); await p.fill('input[name=login]', 'gerant'); await p.fill('input[name=password]', process.env.GERANT_PW);
  await p.click('button[type=submit]'); await p.waitForTimeout(7000);
  // ---------- SALES
  await step('sale: quotation', async () => {
    await p.goto(BASE + '/odoo/action-sale.action_quotations_with_onboarding/new'); await p.waitForSelector('div[name=partner_id] input');
    await m2o(p, 'partner_id', 'Ferme Ouled');
    await p.locator('.o_field_x2many_list_row_add a').first().click(); await p.waitForTimeout(500);
    await m2o(p, 'product_template_id', 'Engrais NPK');
    await p.locator('div[name=product_uom_qty] input').first().fill('20'); await p.keyboard.press('Tab');
    await p.locator('.o_field_x2many_list_row_add a').first().click(); await p.waitForTimeout(500);
    await m2o(p, 'product_template_id', 'Gaine goutte');
    await p.locator('div[name=product_uom_qty] input').first().fill('3'); await p.keyboard.press('Tab');
    await save(p); await shot(p, '1-quotation');
  });
  await step('sale: confirm order', async () => { await btn(p, 'action_confirm'); await p.waitForSelector('.o_statusbar_status .o_arrow_button_current:has-text("Commande client")', { timeout: 8000 }); await shot(p, '2-order'); });
  await step('sale: delivery validated', async () => { await btn(p, 'action_view_delivery'); await btn(p, 'button_validate'); await p.waitForSelector('.o_arrow_button_current:has-text("Terminé")', { timeout: 10000 }); await shot(p, '3-delivery'); });
  await step('sale: invoice created+posted', async () => {
    await p.locator('.o_breadcrumb .breadcrumb-item').filter({ hasText: /^\s*(S|P)\d+/ }).last().click(); await p.waitForTimeout(1500);
    await p.locator('button:has-text("Créer une facture")').first().click(); await p.waitForTimeout(1500); await btn(p, 'create_invoices', '.modal'); await p.waitForSelector('button[name=action_post]', { timeout: 10000 });
    await btn(p, 'action_post'); await shot(p, '4-invoice');
  });
  await step('sale: payment registered', async () => {
    await btn(p, 'action_register_payment'); await btn(p, 'action_create_payments', '.modal');
    await p.waitForSelector('.o_widget_account_payment_ribbon, .ribbon:has-text("Payé"), .badge:has-text("Payé"), :text("Payé")', { timeout: 10000 }); await shot(p, '5-paid');
  });
  // ---------- PURCHASE
  await step('purchase: RFQ + confirm', async () => {
    await p.goto(BASE + '/odoo/action-purchase.purchase_rfq/new'); await p.waitForSelector('div[name=partner_id] input');
    await m2o(p, 'partner_id', 'Maghreb Fertil');
    await p.locator('.o_field_x2many_list_row_add a').first().click(); await p.waitForTimeout(500);
    await m2o(p, 'product_id', 'Urée');
    await p.locator('div[name=product_qty] input').first().fill('100'); await p.keyboard.press('Tab');
    await save(p); await shot(p, '6-rfq'); await btn(p, 'button_confirm'); await shot(p, '7-po');
  });
  await step('purchase: receipt validated', async () => { await btn(p, 'action_view_picking'); await btn(p, 'button_validate'); await p.waitForSelector('.o_arrow_button_current:has-text("Terminé")', { timeout: 10000 }); await shot(p, '8-receipt'); });
  await step('purchase: bill + payment', async () => {
    await p.locator('.o_breadcrumb .breadcrumb-item').filter({ hasText: /^\s*(S|P)\d+/ }).last().click(); await p.waitForTimeout(1500);
    await btn(p, 'action_create_invoice'); await p.waitForSelector('button[name=action_post]', { timeout: 10000 });
    await p.locator('div[name=invoice_date] input').fill(new Date().toLocaleDateString('fr-FR')); await p.keyboard.press('Tab');
    await btn(p, 'action_post'); await btn(p, 'action_register_payment'); await btn(p, 'action_create_payments', '.modal');
    await p.waitForSelector(':text("Payé")', { timeout: 10000 }); await shot(p, '9-bill-paid');
  });
  await b.close(); console.log('ERRORS', JSON.stringify(errs)); console.log(failed ? 'FAILED ' + failed : 'ALL PASS'); process.exit(failed ? 1 : 0);
})();
