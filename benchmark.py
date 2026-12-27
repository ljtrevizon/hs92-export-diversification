"""Comparar RAM máxima y tiempo en procesos separados en macOS o Linux."""
from pathlib import Path
import json
import subprocess
import sys
import time
import pandas as pd

base = Path(__file__).resolve().parent
url = base / "data/hs92_sample_500k.csv"
if not url.exists():
    url = base / "hs92_sample_500k.csv"
if not url.exists():
    raise SystemExit("Falta hs92_sample_500k.csv")
if sys.platform not in ("linux","darwin"):
    raise SystemExit("Peak RSS measurement requires Linux or macOS.")
import resource

if len(sys.argv)==1:
    filas = []
    for modo in ["full","chunked"]:
        datos = subprocess.check_output([sys.executable,__file__,modo],text=True)
        filas.append(json.loads(datos))
    assert filas[0]["totals"]==filas[1]["totals"]
    resultados = pd.DataFrame(filas).drop(columns="totals")
    print(resultados.to_string(index=False))
    (base/"results/empirical").mkdir(exist_ok=True, parents=True)
    resultados.to_csv(base/"results/empirical/benchmark.csv",index=False)
else:
    modo = sys.argv[1]
    claves = ["country_iso3_code","year"]
    valores = ["export_value","import_value"]
    inicio = time.perf_counter()
    partes = []
    with url.open("rb") as f:
        if modo=="full":
            df = pd.read_csv(f,dtype={"product_hs92_code":str})
            partes.append(df.groupby(claves)[valores].sum())
            n = len(df)
        else:
            n = 0
            for df in pd.read_csv(f,dtype={"product_hs92_code":str},chunksize=25000):
                partes.append(df.groupby(claves)[valores].sum())
                n += len(df)
    total = pd.concat(partes).groupby(level=claves).sum().sort_index()
    segundos = time.perf_counter()-inicio
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    divisor = 1024**2 if sys.platform=="darwin" else 1024
    print(json.dumps(dict(mode=modo,rows=n,seconds=round(segundos,3),peak_MiB=round(rss/divisor,1),
                          rows_per_second=round(n/segundos),totals=total.round(2).to_csv())))
