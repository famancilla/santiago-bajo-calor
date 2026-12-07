import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {summary} from '../src/analysis/model.ts';
const root='public/data/';
const fields='row MANZENT CUT poblacion_elegible ivt_base ivt_clase ivt_estado ivt_exposicion ivt_sensibilidad ivt_deficit ivt_pca_exploratorio dim_exposicion dim_sensibilidad dim_deficit lst_med_c_media ndvi_med_media acceso_min_indice tipologia_ambiental pct_60_mas pct_0_5 pct_discapacidad_proxy pct_hacinamiento_proxy pct_irrecuperables_proxy acceso_snap_m acceso_5min acceso_10min acceso_15min'.split(' ');
test('integración de publicación sin archivos originales',()=>{
 const m=JSON.parse(readFileSync(root+'manifest.json','utf8'));
 const a=JSON.parse(readFileSync(root+'atributos_web.json','utf8'));
 assert.equal(Object.keys(a).length,fields.length);
 for(const k of fields) assert.equal(a[k]?.length,m.count,k);
 assert.equal(new Set(a.MANZENT).size,m.count);
 const counts=new Map<string,number>();
 for(let i=0;i<m.count;i++){assert.equal(a.row[i],i);const cut=String(a.CUT[i]);counts.set(cut,(counts.get(cut)??0)+1)}
 assert.equal(counts.size,m.communes.length);
 for(const c of m.communes) assert.equal(counts.get(String(c.cut)),c.count);
 const s=summary(a,a.row,'ivt_base',m.cuts);
 assert.equal(s.valid,m.classified);assert.equal(s.pop,m.population);assert.equal(s.validPop,m.classified_population);
});
