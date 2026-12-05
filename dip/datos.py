"""Foto de respaldo para /dip: cierres diarios del Nasdaq 100 (^NDX, desde oct 1985) y del S&P 500 (^GSPC,
desde dic 1927), solo precio, más la tasa de las letras del Tesoro a 3 meses de cada día (para reconstruir
los fondos apalancados 2x y 3x en la página) y el dividendo anual del S&P 500 mes a mes (serie de Robert Shiller,
sp500_dividendos_shiller.csv, sacada de github.com/datasets/s-and-p-500; la página arma con eso el S&P 500 con
dividendos reinvertidos). Escribe datos.js al lado.

La página usa esta foto de base y le pega encima los últimos meses que trae netlify/functions/ndx.js,
así que solo hace falta volver a correrlo de vez en cuando.

Uso:  python dip/datos.py
"""
import bisect
import csv
import datetime as dt
import json
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TBILL = AQUI.parent / "edge" / "data" / "tbill_3m_fred_dtb3.csv"   # FRED DTB3, desde 1954

tb = {}
for r in csv.reader(open(TBILL, encoding="utf-8")):
    try:
        tb[dt.date.fromisoformat(r[0]).toordinal() - dt.date(1970, 1, 1).toordinal()] = float(r[1])
    except ValueError:
        pass
tk = sorted(tb)


def serie(simbolo):
    u = "https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=-2000000000&period2=9999999999&interval=1d" % simbolo
    r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})))["chart"]["result"][0]
    d, c, rf = [], [], []
    for t, x in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]):
        if x:
            dia = t // 86400              # días desde 1970 (la barra diaria abre 9:30 de Nueva York, mismo día en UTC)
            k = bisect.bisect_right(tk, dia) - 1
            d.append(dia)
            c.append(round(x, 2))
            rf.append(tb[tk[k]] if k >= 0 else None)   # antes de 1954 no hay tasa diaria: ahí no se reconstruyen los apalancados
    print(simbolo, len(d), "cierres,", dt.date(1970, 1, 1) + dt.timedelta(days=d[0]), "a", dt.date(1970, 1, 1) + dt.timedelta(days=d[-1]), "último", c[-1])
    return {"d": d, "c": c, "rf": rf}


D = {"ndx": serie("%5ENDX"), "spx": serie("%5EGSPC")}
dv = [(dt.date.fromisoformat(r[0]).toordinal() - dt.date(1970, 1, 1).toordinal(), float(r[1]))
      for r in list(csv.reader(open(AQUI / "sp500_dividendos_shiller.csv", encoding="utf-8")))[1:]]
D["spx"]["dv"] = {"d": [x[0] for x in dv], "v": [x[1] for x in dv]}   # dólares de dividendo por año, vigente desde ese día
(AQUI / "datos.js").write_text("window.DIP=" + json.dumps(D, separators=(",", ":")) + ";\n", encoding="utf-8")
