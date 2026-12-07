"""Contraste global KNN8 con corte de distancia; no sustituye LISA publicado."""
import argparse,json
from pathlib import Path
import geopandas as gpd
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix

def main():
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,default=Path('../data/processed/manzanas_indice.gpkg'));p.add_argument('--output',type=Path,default=Path('auditoria_distancia.json'));args=p.parse_args()
 g=gpd.read_file(args.input,columns=['ivt_base']);g=g[g.ivt_base.notna()].to_crs(32719);pts=g.geometry.representative_point();xy=np.c_[pts.x,pts.y];x=g.ivt_base.to_numpy();n=len(x);_,nn=cKDTree(xy).query(xy,k=9);pairs=np.array([(i,j) for i,js in enumerate(nn) for j in [v for v in js if v!=i][:8]]);W=csr_matrix((np.ones(len(pairs)),(pairs[:,0],pairs[:,1])),shape=(n,n));W=W.maximum(W.T);i,j=W.nonzero();d=np.linalg.norm(xy[i]-xy[j],axis=1);out=[]
 for cap in (None,500,1000):
  keep=np.ones(len(d),bool) if cap is None else d<=cap;A=csr_matrix((np.ones(keep.sum()),(i[keep],j[keep])),shape=(n,n));ok=np.diff(A.indptr)>0;A=A[ok][:,ok];v=x[ok];z=(v-v.mean())/v.std();A=A.multiply(1/np.diff(A.indptr)[:,None]).tocsr();I=float(np.mean(z*(A@z)));expected=-1/(len(z)-1);rng=np.random.default_rng(43);extreme=0
  for _ in range(999):
   q=rng.permutation(z);sim=float(np.mean(q*(A@q)));extreme+=abs(sim-expected)>=abs(I-expected)
  out.append(dict(corte_m=cap,n=int(ok.sum()),islas=int((~ok).sum()),I=I,p=(extreme+1)/1000,aristas=int(A.nnz)))
 args.output.write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
