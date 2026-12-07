"""Genera una vista ligera sin modificar la exportación original."""
import json, hashlib, pathlib, gzip
ROOT=pathlib.Path(__file__).resolve().parent/'public'/'data'
FIELDS='row MANZENT CUT poblacion_elegible ivt_base ivt_clase ivt_estado ivt_exposicion ivt_sensibilidad ivt_deficit ivt_pca_exploratorio dim_exposicion dim_sensibilidad dim_deficit lst_med_c_media ndvi_med_media acceso_min_indice tipologia_ambiental pct_60_mas pct_0_5 pct_discapacidad_proxy pct_hacinamiento_proxy pct_irrecuperables_proxy acceso_snap_m acceso_5min acceso_10min acceso_15min'.split()
def project(a,n):
    missing=[k for k in FIELDS if k not in a or len(a[k])!=n]
    if missing: raise ValueError('Columnas incompatibles: '+str(missing))
    return {k:a[k] for k in FIELDS}
def main():
    m=json.loads((ROOT/'manifest.json').read_text(encoding='utf-8-sig')); raw=(ROOT/m['attributes']).read_bytes(); expected=next(f['sha256'] for f in m['files'] if f['path']==m['attributes']); assert hashlib.sha256(raw).hexdigest()==expected,'Hash original no coincide'; a=json.loads(raw); b=project(a,m['count']); out=json.dumps(b,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode(); p=ROOT/'atributos_web.json'; p.write_bytes(out); print(json.dumps({'original_bytes':len(raw),'web_bytes':len(out),'original_gzip':len(gzip.compress(raw)),'web_gzip':len(gzip.compress(out)),'columnas_originales':len(a),'columnas_web':len(b),'manzanas':m['count']},indent=2))
if __name__=='__main__':main()
