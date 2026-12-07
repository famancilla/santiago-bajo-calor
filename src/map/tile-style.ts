export const palette=['#d5d7d6','#ffffb2','#fed976','#feb24c','#fd8d3c','#bd0026'];
export const ndviPalette=['#d5d7d6','#f2e6c9','#d5dfaa','#a4c780','#65a363','#236b45'];
export const lisaColors:Record<string,string>={HH:'#b2182b',LL:'#2166ac',HL:'#ef8a62',LH:'#67a9cf',NS:'#d9d9d9',NA:'#f4f4f4'};
export const tipColors:Record<string,string>={vegetacion_alta_acceso_proximo:'#60987b',vegetacion_alta_acceso_deficiente:'#d5bf69',vegetacion_baja_acceso_proximo:'#e5a567',doble_deficit:'#b83f49',informacion_insuficiente:'#a9afac'};
type Columns=Record<string,any[]>;
type Paint={field:string;cuts:number[];only:boolean;hide:boolean};
// Match labels are row IDs, so all clipped pieces of one block retain the same style.
function matchRows(rows:number[],yes:any,no:any):any{return rows.length?['match',['get','row'],rows,yes,no]:no}
export function thematicExpressions(a:Columns,p:Paint,cuts:number[],selected:string){
 const groups=new Map<string,number[]>(),missing:number[]=[],high:number[]=[],valid:number[]=[];
 const values=a[p.field]??[];
 for(let i=0;i<a.MANZENT.length;i++){
  const v=values[i];let color=palette[0];
  if(p.field.startsWith('lisa_'))color=lisaColors[String(v)]??lisaColors.NA;
  else if(p.field==='tipologia_ambiental')color=tipColors[String(v)]??palette[0];
  else if(typeof v==='number'&&Number.isFinite(v))color=(p.field==='ndvi_med_media'?ndviPalette:palette)[1+p.cuts.filter(x=>v>x).length];
  if(!groups.has(color))groups.set(color,[]);groups.get(color)!.push(i);
  if(v==null||v==='NA'||(typeof v==='number'&&!Number.isFinite(v)))missing.push(i);else valid.push(i);
  const base=a.ivt_base[i];if(typeof base==='number'&&base>cuts[2])high.push(i);
 }
 const color:any=['match',['get','row']];for(const [c,ids] of groups)if(c!==palette[0])color.push(ids,c);color.push(palette[0]);
 const filter:any=['all'];if(selected)filter.push(['==',['get','CUT'],selected]);if(p.only)filter.push(matchRows(high,true,false));if(p.hide)filter.push(matchRows(valid,true,false));
 return {color:color.length>3?color:palette[0],opacity:matchRows(missing,.28,.84),filter:filter.length>1?filter:null};
}
