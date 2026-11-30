"""Foto de respaldo para /dip: cierres diarios del Nasdaq 100 (^NDX, solo precio) desde octubre de 1985.
Escribe ndx.js al lado. La página la usa de base y le pega encima los últimos meses que trae la función
netlify/functions/ndx.js, así que solo hace falta volver a correrlo de vez en cuando.

Uso:  python dip/datos.py
"""
import datetime as dt
import json
import urllib.request
from pathlib import Path

u = "https://query1.finance.yahoo.com/v8/finance/chart/%5ENDX?period1=0&period2=9999999999&interval=1d"
r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})))["chart"]["result"][0]
d, c = [], []
for t, x in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]):
    if x:
        d.append(t // 86400)          # días desde 1970 (la barra diaria abre 9:30 de Nueva York, mismo día en UTC)
        c.append(round(x, 2))
Path(__file__).with_name("ndx.js").write_text("window.NDX=" + json.dumps({"d": d, "c": c}, separators=(",", ":")) + ";\n", encoding="utf-8")
print(len(d), "cierres,", dt.date.fromtimestamp(d[0] * 86400 + 43200), "a", dt.date.fromtimestamp(d[-1] * 86400 + 43200), "último", c[-1])
