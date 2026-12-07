"""Moran global y local, permutaciones condicionales y FDR BH."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import geopandas as gpd
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree
from shapely import STRtree

def bh(p):
    order=np.argsort(p); q=np.empty(len(p)); q[order]=np.minimum(1,np.minimum.accumulate((p[order]*len(p)/np.arange(1,len(p)+1))[::-1])[::-1]); return q

def analyze(x,W,perms,seed):
    n=len(x); deg=np.diff(W.indptr); assert np.all(deg>0)
    z=(x-x.mean())/x.std(); W=W.multiply(1/deg[:,None]).tocsr(); lag=W@z; local=z*lag; I=float(local.mean()); rng=np.random.default_rng(seed)
    extreme=0; expected=-1/(n-1)
    for _ in range(perms):
        v=rng.permutation(z); sim=float(np.sum(v*(W@v))/n); extreme+=abs(sim-expected)>=abs(I-expected)
    p=np.empty(n); center=-z*z/(n-1)
    for k in np.unique(deg):
        ids=np.flatnonzero(deg==k); counts=np.zeros(len(ids),dtype=int)
        for start in range(0,perms,32):
            b=min(32,perms-start); samples=np.array([rng.choice(n-1,int(k),replace=False) for _ in range(b)])
            for j in range(0,len(ids),1024):
                ii=ids[j:j+1024]; ix=samples[None,:,:]+(samples[None,:,:]>=ii[:,None,None]); sim=z[ii,None]*z[ix].mean(axis=2)
                counts[j:j+len(ii)]+=np.sum(np.abs(sim-center[ii,None])>=np.abs(local[ii,None]-center[ii,None])-1e-12,axis=1)
        p[ids]=(counts+1)/(perms+1)
    q=bh(p); cls=np.where(q<=.05,np.where(z>0,np.where(lag>0,'HH','HL'),np.where(lag>0,'LH','LL')),'NS'); cls[(z==0)|(lag==0)]='NS'
    return dict(n=n,I=I,expected=expected,p=(extreme+1)/(perms+1),permutations=perms,counts={str(c):int((cls==c).sum()) for c in np.unique(cls)}),local,p,q,cls,lag

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input',type=Path,default=Path('data/processed/manzanas_indice.gpkg')); ap.add_argument('--output',type=Path,default=Path('data/web_GS/moran.json')); ap.add_argument('--permutations',type=int,default=999); args=ap.parse_args(); assert args.permutations>=99
    g=gpd.read_file(args.input,columns=['MANZENT','ivt_base']); g=g[g.ivt_base.notna()].copy().to_crs(32719); g=g.reset_index(drop=True); x=g.ivt_base.to_numpy(); n=len(g); geom=g.geometry.make_valid().to_numpy(); print('Queen:',n,flush=True)
    i,j=STRtree(geom).query(geom,predicate='touches'); W=csr_matrix((np.ones(len(i)),(i,j)),shape=(n,n)); W.setdiag(0); W.eliminate_zeros(); ok=np.diff(W.indptr)>0
    print('Queen islands:',int((~ok).sum()),flush=True); a,*r=analyze(x[ok],W[ok][:,ok],args.permutations,42)
    pts=g.geometry.representative_point(); xy=np.column_stack([pts.x,pts.y]); _,neighbors=cKDTree(xy).query(xy,k=9); pairs=[(i,int(j)) for i,js in enumerate(neighbors) for j in [v for v in js if v!=i][:8]]; ii,jj=np.array(pairs).T; K=csr_matrix((np.ones(len(ii)),(ii,jj)),shape=(n,n)); K=K.maximum(K.T); print('KNN8 simetrizada',flush=True); b,*s=analyze(x,K,args.permutations,43)
    records={str(int(v)):{'queen':None,'knn':None} for v in g.MANZENT}
    for name,mask,res in [('queen',ok,r),('knn',np.ones(n,bool),s)]:
        for id,li,p,q,c,lag in zip(g.MANZENT[mask],*res): records[str(int(id))][name]=[float(li),float(p),float(q),str(c),float(lag)]
    a['islands']=int((~ok).sum()); b['islands']=0; comparable=[v for v in records.values() if v['queen'] is not None]; agreement=sum(v['queen'][3]==v['knn'][3] for v in comparable)/len(comparable)
    with args.input.open('rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
    out={'version':1,'source_sha256':sha,'field':'ivt_base','queen':a,'knn':b,'agreement':agreement,'records':records,'method':'Queen contacto exacto; KNN8 unión simétrica; pesos por fila; permutaciones bilaterales respecto de esperanza global y condicional local; FDR BH 0.05 por matriz; semillas 42/43; islas excluidas en Queen; no causal.'}; args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(json.dumps(out,separators=(',',':')),encoding='utf-8'); print(json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
if __name__=='__main__':main()
