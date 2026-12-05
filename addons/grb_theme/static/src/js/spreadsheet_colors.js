/** @odoo-module **/
// Dashboards (o-spreadsheet): re-color the default blue chart family with the company brand color.
import * as spreadsheet from "@odoo/o-spreadsheet";
import "@spreadsheet/chart/odoo_chart/odoo_line_chart";
import "@spreadsheet/chart/odoo_chart/odoo_bar_chart";
import "@spreadsheet/chart/odoo_chart/odoo_pie_chart";

const { chartRegistry } = spreadsheet.registries;

function brand() {
    const v = getComputedStyle(document.documentElement).getPropertyValue("--grb-primary").trim();
    const m = /^#?([0-9a-f]{6})$/i.exec(v);
    if (!m) return null;
    const n = parseInt(m[1], 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
function shade([r, g, b], k) {
    const t = k < 0 ? 0 : 255, a = Math.abs(k);
    return [r, g, b].map((c) => Math.round(c + (t - c) * a));
}
const STOCK = { "78,167,242": 0, "49,136,230": -0.18, "5,107,217": -0.36 };
function recolor(c, rgb) {
    if (typeof c !== "string") return c;
    const m = /^#([0-9a-f]{6})([0-9a-f]{2})?$/i.exec(c);
    if (!m) return c;
    const n = parseInt(m[1], 16);
    const key = [(n >> 16) & 255, (n >> 8) & 255, n & 255].join(",");
    if (!(key in STOCK)) return c;
    const hex = shade(rgb, STOCK[key]).map((x) => x.toString(16).padStart(2, "0")).join("");
    return "#" + hex + (m[2] || "");
}
for (const name of ["odoo_line", "odoo_bar", "odoo_pie"]) {
    if (!chartRegistry.contains(name)) continue;
    const entry = chartRegistry.get(name);
    const original = entry.getChartRuntime;
    entry.getChartRuntime = function (chart, getters) {
        const runtime = original(chart, getters);
        const rgb = brand();
        if (rgb) {
            for (const ds of runtime.chartJsConfig?.data?.datasets || []) {
                for (const k of ["backgroundColor", "borderColor", "pointBackgroundColor"]) {
                    if (Array.isArray(ds[k])) ds[k] = ds[k].map((c) => recolor(c, rgb));
                    else if (ds[k]) ds[k] = recolor(ds[k], rgb);
                }
            }
        }
        return runtime;
    };
}
