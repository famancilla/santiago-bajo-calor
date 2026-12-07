"""Contraste KNN4/8/12 sobre IVT base. Ejecutar desde la carpeta de la app."""
import argparse,json,hashlib,importlib.util
from pathlib import Path
import numpy as np
import geopandas as gpd
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
spec=importlib.util.spec_from_file_location('moran',Path(__file__).with_name('10A_autocorrelacion.py')); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',type=Path,default=Path('../data/processed/manzanas_indice.gpkg')); p.add_argument('--moran',type=Path,default=Path('public/data/moran.json')); p.add_argument('--output',type=Path,default=Path('public/data/moran_sensibilidad.json')); args=p.parse_args()
    base=json.loads(args.moran.read_text(encoding='utf8'))
    with args.input.open('rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
    assert sha==base['source_sha256'], 'Base incompatible'
    g=gpd.read_file(args.input,columns=['MANZENT','ivt_base']); g=g[g.ivt_base.notna()].to_crs(32719).reset_index(drop=True); ids=[str(int(v)) for v in g.MANZENT]; old={k.removesuffix('.0'):v for k,v in base['records'].items()}; assert set(ids)==set(old) and len(ids)==len(old)
    x=g.ivt_base.to_numpy(); pts=g.geometry.representative_point(); xy=np.column_stack([pts.x,pts.y]); n=len(x); tree=cKDTree(xy); _,nn=tree.query(xy,k=13); ref=np.array([old[i]['knn'][3] for i in ids]); results={}; records={i:{} for i in ids}
    for k in (4,8,12):
        print('KNN',k,flush=True); pairs=np.array([(i,int(j)) for i,js in enumerate(nn) for j in [v for v in js if v!=i][:k]]); W=csr_matrix((np.ones(len(pairs)),(pairs[:,0],pairs[:,1])),shape=(n,n)); W=W.maximum(W.T); a,b=W.nonzero(); dist=np.linalg.norm(xy[a]-xy[b],axis=1); deg=np.diff(W.indptr)
        if k==8:
            stats=base['knn'].copy(); cls=ref; calc=float(((x-x.mean())/x.std()*(W.multiply(1/deg[:,None])@((x-x.mean())/x.std()))).mean()); assert abs(calc-stats['I'])<1e-9, 'KNN8 no reproducido'
        else:
            stats,li,pv,q,cls,lag=mod.analyze(x,W,999,43+k)
            for i,l,pv1,q1,c,la in zip(ids,li,pv,q,cls,lag): records[i][str(k)]=[float(l),float(pv1),float(q1),str(c),float(la)]
        stats.update(agreement=float(np.mean(cls==ref)),hh_jaccard=float(np.sum((cls=='HH')&(ref=='HH'))/max(1,np.sum((cls=='HH')|(ref=='HH')))),distance_m=dict(zip(['median','p95','max'],map(float,np.quantile(dist,[.5,.95,1])))),edges_over_1000=int(np.sum(dist>1000)),degree_min=int(deg.min()),degree_max=int(deg.max())); results[str(k)]=stats
    stable=sum(ref[j]=='HH' and records[i]['4'][3]=='HH' and records[i]['12'][3]=='HH' for j,i in enumerate(ids)); out=dict(version=1,source_sha256=sha,field='ivt_base',models=results,stable_hh=int(stable),records=records,method='KNN unión simétrica, puntos representativos UTM19S, pesos por fila, 999 permutaciones, BH-FDR 5% por matriz; contraste exploratorio, sin corte de distancia.'); args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(json.dumps(out,separators=(',',':')),encoding='utf8'); print(json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
if __name__=='__main__':main()
