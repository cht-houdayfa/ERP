/** @odoo-module **/
// Re-color the stock "blue" chart family with the company brand color.
import { patch } from "@web/core/utils/patch";
import { GraphRenderer } from "@web/views/graph/graph_renderer";

function brand() {
    const v = getComputedStyle(document.documentElement).getPropertyValue("--grb-primary").trim();
    const m = /^#?([0-9a-f]{6})$/i.exec(v);
    if (!m) return null;
    const n = parseInt(m[1], 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
function shade([r, g, b], k) {
    // k < 0 darken, k > 0 lighten (mix with black/white)
    const t = k < 0 ? 0 : 255, a = Math.abs(k);
    return [r, g, b].map((c) => Math.round(c + (t - c) * a));
}
const STOCK = { "78,167,242": 0, "49,136,230": -0.18, "5,107,217": -0.36 };
function recolor(c, rgb) {
    if (typeof c !== "string") return c;
    let m = /^#([0-9a-f]{6})([0-9a-f]{2})?$/i.exec(c);
    let key, alpha = null;
    if (m) {
        const n = parseInt(m[1], 16);
        key = [(n >> 16) & 255, (n >> 8) & 255, n & 255].join(",");
        if (m[2]) alpha = parseInt(m[2], 16) / 255;
    } else if ((m = /^rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)$/.exec(c))) {
        key = `${m[1]},${m[2]},${m[3]}`;
        if (m[4] !== undefined) alpha = parseFloat(m[4]);
    } else return c;
    if (!(key in STOCK)) return c;
    const [r, g, b] = shade(rgb, STOCK[key]);
    return alpha === null ? `rgb(${r},${g},${b})` : `rgba(${r},${g},${b},${alpha})`;
}
function fix(data) {
    const rgb = brand();
    if (!rgb || !data) return data;
    for (const ds of data.datasets || []) {
        for (const k of ["backgroundColor", "borderColor", "hoverBackgroundColor"]) {
            if (Array.isArray(ds[k])) ds[k] = ds[k].map((c) => recolor(c, rgb));
            else if (ds[k]) ds[k] = recolor(ds[k], rgb);
        }
    }
    return data;
}
patch(GraphRenderer.prototype, {
    getBarChartData() { return fix(super.getBarChartData(...arguments)); },
    getLineChartData() {
        const data = super.getLineChartData(...arguments);
        const rgb = brand();
        // area fill = lightened series colour: tint the brand colour the same way
        const stockLine = (data.datasets || []).map((ds) => recolor(ds.borderColor, [0, 0, 0]) !== ds.borderColor);
        fix(data);
        if (rgb) {
            (data.datasets || []).forEach((ds, i) => {
                if (stockLine[i]) {
                    const [r, g, b] = shade(rgb, 0.5);
                    ds.backgroundColor = `rgba(${r},${g},${b},0.6)`;
                }
            });
        }
        return data;
    },
    getPieChartData() { return fix(super.getPieChartData(...arguments)); },
});
