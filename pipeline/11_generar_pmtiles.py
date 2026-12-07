"""Genera teselas exclusivamente para representación; no altera los análisis.
Requiere geopandas, numpy, pyogrio con GDAL >=3.8 y soporte PMTiles de escritura.
"""
import argparse, hashlib, json, tempfile
from pathlib import Path
import geopandas as gpd
import numpy as np
import pyogrio
ROOT = Path(__file__).resolve().parents[1]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
def generate(source, data, replace=False):
    manifest=json.loads((data/'manifest.json').read_text(encoding='utf-8-sig'))
    if sha(source)!=manifest['source_sha256']:raise ValueError('GeoPackage no coincide con manifiesto')
    attrs=json.loads((data/'atributos_web.json').read_text(encoding='utf-8-sig'))
    m=gpd.read_file(source,layer='manzanas',columns=['MANZENT','CUT']).to_crs(4326)
    for k in ['MANZENT','CUT']:m[k]=m[k].map(lambda x:str(int(x)))
    m=m.sort_values('MANZENT').reset_index(drop=True);m['row']=np.arange(len(m),dtype='int32')
    if len(m)!=manifest['count'] or not m.MANZENT.is_unique or m.MANZENT.tolist()!=attrs['MANZENT'] or m.CUT.tolist()!=attrs['CUT'] or m.row.tolist()!=attrs['row']:raise ValueError('Filas incompatibles')
    if pyogrio.list_drivers().get('PMTiles')!='rw':raise RuntimeError('GDAL no permite escribir PMTiles')
    out=data/'manzanas.pmtiles'; qa=data/'manzanas_pmtiles_qa.json'
    if (out.exists() or qa.exists()) and not replace:raise FileExistsError('Ya existe; use --replace para regenerar')
    with tempfile.TemporaryDirectory(dir=data) as d:
        tmp=Path(d)/'manzanas.pmtiles'
        pyogrio.write_dataframe(m,tmp,driver='PMTiles',layer='manzanas',dataset_options={'MINZOOM':'9','MAXZOOM':'15','MAX_SIZE':'5000000','MAX_FEATURES':'200000','SIMPLIFICATION':'1','SIMPLIFICATION_MAX_ZOOM':'0.1','EXTENT':'4096'})
        levels=[]
        for z in range(9,16):
            t=pyogrio.read_dataframe(tmp,layer='manzanas',read_geometry=False,ZOOM_LEVEL=z,CLIP='NO')
            r=t.row.to_numpy(); assert ((r>=0)&(r<len(m))).all() and (t.MANZENT.to_numpy()==m.MANZENT.to_numpy()[r]).all() and (t.CUT.to_numpy()==m.CUT.to_numpy()[r]).all()
            levels.append({'zoom':z,'unique_rows':int(t.row.nunique()),'missing':len(m)-int(t.row.nunique()),'pieces':len(t)})
        assert levels[-1]['unique_rows']==len(m),'Faltan manzanas en zoom máximo'
        report={'source_sha256':manifest['source_sha256'],'pmtiles_sha256':sha(tmp),'bytes':tmp.stat().st_size,'source_layer':'manzanas','levels':levels,'id_and_cut_match':True,'gdal':pyogrio.__gdal_version__}
        tmp.replace(out);qa.write_text(json.dumps(report,indent=2),encoding='utf-8');return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,default=ROOT.parent/'data'/'processed'/'manzanas_indice.gpkg');p.add_argument('--data',type=Path,default=ROOT/'public'/'data');p.add_argument('--replace',action='store_true');a=p.parse_args();print(json.dumps(generate(a.source,a.data,a.replace),indent=2))
