"""Compara concentración en una muestra fija y en la canasta disponible."""
from pathlib import Path
import time
import pandas as pd
import numpy as np

# 1. Leer los CSV del repositorio.
base = Path(__file__).resolve().parent
url = base / "data" if (base / "data/hs92_sample_500k.csv").exists() else base
modo = "empirical"
salida = base / "results" / modo
salida.mkdir(parents=True, exist_ok=True)
claves = ["iso3", "year"]
columnas = ["iso3", "year", "hs6", "x", "m"]
inicio = time.perf_counter()

partes = []
for nombre in ["hs92_sample_500k.csv", "hs92_remainder.csv"]:
    for df in pd.read_csv(url / nombre, dtype={"product_hs92_code": str}, chunksize=100000):
        df["sample"] = nombre.startswith("hs92_sample")
        partes.append(df)
ref = pd.read_csv(url / "reference_exports.csv", dtype={"product_hs92_code": str})
control = pd.read_csv(url / "coverage.csv")
cambios = {"country_iso3_code":"iso3","product_hs92_code":"hs6","export_value":"x","import_value":"m"}
panel = pd.concat(partes, ignore_index=True).rename(columns=cambios)
del partes
ref = ref.rename(columns=cambios)
counts = panel.groupby(claves).size()
audit = control[control.seleccionadas.gt(0)].set_index(claves)
if audit.sin_exportacion.sum()==0:
    pd.testing.assert_series_equal(counts.sort_index(), (audit.filas-audit.fuera_h0).sort_index(),
                                   check_names=False,check_dtype=False)

# 2. Comprobar la unión y el universo de referencia.
assert not panel.duplicated(claves+["hs6"]).any()
assert panel.hs6.str.fullmatch("[0-9]{6}").all() and panel.x.ge(0).all()
assert panel["sample"].sum()==500000
assert panel.groupby(claves)["sample"].sum().eq(2500).all()
assert not ref.duplicated(["year","hs6"]).any()
ref["ref_share"] = ref.x / ref.groupby("year").x.transform("sum").replace(0,np.nan)
panel["share"] = panel.x / panel.groupby(claves).x.transform("sum").replace(0,np.nan)
panel = panel.merge(ref.rename(columns={"x":"ref_x"}),on=["year","hs6"],how="left",validate="m:1")
assert panel.ref_x.notna().all() and (panel.x <= panel.ref_x + .01).all()
panel["rca"] = panel.share / panel.ref_share.replace(0,np.nan)
panel[claves+["hs6","rca"]].to_csv(salida/"rca.csv",index=False,float_format="%.9g")

# 3. Comparar ambos conjuntos con las mismas definiciones.
resultados = []
for nombre, datos in [("basket",panel), ("sample",panel[panel["sample"]])]:
    for nivel in [2,4,6]:
        ventas = datos.groupby(claves+[datos.hs6.str[:nivel]]).x.sum().reset_index()
        peso = ventas.x / ventas.groupby(claves).x.transform("sum").replace(0,np.nan)
        ventas["square"] = peso**2
        ventas["info"] = -peso*np.log(peso.where(peso>0))
        ventas["positive"] = ventas.x.gt(0)
        resumen = ventas.groupby(claves).agg(exports=("x","sum"), active=("positive","sum"),
                                               hhi=("square","sum"), entropy=("info","sum"))
        resumen.loc[resumen.exports==0,["hhi","entropy"]] = np.nan
        resumen["effective"] = np.exp(resumen.entropy)
        resumen["inverse_hhi"] = 1/resumen.hhi
        resumen["digits"] = nivel
        resumen["scope"] = nombre
        resultados.append(resumen.reset_index())
metrics = pd.concat(resultados,ignore_index=True)
metrics.to_csv(salida/"concentration.csv",index=False)
hhi = metrics.pivot(index=claves,columns=["scope","digits"],values="hhi")
for grupo in ["basket","sample"]:
    assert (hhi[grupo].diff(axis=1).fillna(0)<=1e-10).all().all()
pares = hhi.xs(6,axis=1,level="digits").copy()
pares["difference"] = pares["sample"]-pares.basket
pares.to_csv(salida/"sample_effect.csv")
print(modo,len(panel),len(pares),pares.describe(),(pares.difference>0).sum())
print("Segundos:", round(time.perf_counter()-inicio,2))
