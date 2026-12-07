export function censusId(value:unknown):string {
 const s=String(value); if(!/^\d+(?:\.0+)?$/.test(s))throw Error('MANZENT inválido: '+s);return s.replace(/\.0+$/,'');
}
export function alignSpatial(records:Record<string,any>, ids:unknown[], base:unknown[]) {
 const normalized:Record<string,any>=Object.create(null);
 for(const [id,r] of Object.entries(records)){const k=censusId(id);if(k in normalized)throw Error('MANZENT duplicado en Moran: '+k);normalized[k]=r;}
 let matched=0;for(let i=0;i<ids.length;i++){const r=normalized[censusId(ids[i])];const valid=typeof base[i]==='number'&&Number.isFinite(base[i]);if(valid!==Boolean(r))throw Error('Moran no coincide con IVT: '+ids[i]);if(r){if(!r.knn||!['HH','LL','HL','LH','NS'].includes(r.knn[3]))throw Error('LISA KNN inválido');matched++;}}
 if(matched!==Object.keys(normalized).length)throw Error('Registros Moran sin manzana');return normalized;
}
export function featureRow(properties:Record<string,unknown>, ids:unknown[], lookup:Map<string,number>):number|null {
 const id=String(properties.MANZENT??'');const raw=properties.row;const i=typeof raw==='number'||(typeof raw==='string'&&/^\d+$/.test(raw))?Number(raw):-1;
 if(Number.isInteger(i)&&i>=0&&i<ids.length&&(!id||String(ids[i])===id))return i;
 return lookup.get(id)??null;
}
