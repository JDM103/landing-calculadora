/* /dip · últimos meses del Nasdaq 100 (^NDX) o del S&P 500 (^GSPC) para que la página arranque con la caída de hoy
 *
 * SOLO LEE DATOS públicos de Yahoo Finance (sin keys). La historia larga vive en /dip/datos.js; esta función
 * trae los últimos 6 meses de cierres diarios y la página los pega encima.
 * Con el mercado abierto, la última barra es el precio del momento.
 *
 * GET /.netlify/functions/ndx        → Nasdaq 100
 * GET /.netlify/functions/ndx?s=spx  → S&P 500
 *   → { d: [días desde 1970], c: [cierres], t: epoch del último precio }
 * Caché: 5 minutos.
 */
"use strict";

const HOSTS = ["query1.finance.yahoo.com", "query2.finance.yahoo.com"];
const SIMBOLOS = { ndx: "%5ENDX", spx: "%5EGSPC" };
const memo = {}, memoT = {};

const resp = (code, body, cacheSeg) => ({
  statusCode: code,
  headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": cacheSeg ? "public, max-age=" + cacheSeg : "no-store", "Access-Control-Allow-Origin": "*" },
  body: JSON.stringify(body),
});

async function yahoo(host, simbolo) {
  const r = await fetch("https://" + host + "/v8/finance/chart/" + simbolo + "?range=6mo&interval=1d", { headers: { "User-Agent": "Mozilla/5.0" } });
  if (!r.ok) throw new Error("Yahoo " + r.status);
  const x = (await r.json()).chart.result[0], q = x.indicators.quote[0].close, d = [], c = [];
  x.timestamp.forEach((t, i) => { if (q[i]) { d.push(Math.floor(t / 86400)); c.push(Math.round(q[i] * 100) / 100); } });
  if (d.length < 20) throw new Error("Yahoo devolvió muy pocos datos");
  return { d, c, t: x.meta.regularMarketTime || x.timestamp[x.timestamp.length - 1] };
}

exports.handler = async (event) => {
  const s = event && event.queryStringParameters && event.queryStringParameters.s === "spx" ? "spx" : "ndx";
  if (memo[s] && Date.now() - memoT[s] < 300e3) return resp(200, memo[s], 300);
  let err;
  for (const h of HOSTS) {
    try { memo[s] = await yahoo(h, SIMBOLOS[s]); memoT[s] = Date.now(); return resp(200, memo[s], 300); }
    catch (e) { err = e; }
  }
  return memo[s] ? resp(200, memo[s]) : resp(502, { error: String(err && err.message || err) });
};
