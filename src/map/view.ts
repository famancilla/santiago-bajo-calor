import maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import type {Manifest,Commune} from '../data/load';
import {root} from '../data/load';
import {Protocol} from 'pmtiles';
import {thematicExpressions,palette,ndviPalette,lisaColors,tipColors} from './tile-style';
export {palette,ndviPalette,lisaColors,tipColors} from './tile-style';
const protocol=new Protocol();
maplibregl.addProtocol('pmtiles',protocol.tile);
import {featureRow} from '../analysis/spatial';
import type {Columns} from '../analysis/model';
export function createMap(m:Manifest,a:Columns,onClick:(i:number)=>void|Promise<void>,onStatus:(s:string)=>void,getPaint:()=>{field:string;cuts:number[];only:boolean;hide:boolean},getSelection:()=>string){
 const styles:Record<string,string|maplibregl.StyleSpecification>={light:'https://tiles.openfreemap.org/styles/positron',dark:'https://tiles.openfreemap.org/styles/dark',liberty:'https://tiles.openfreemap.org/styles/liberty',blank:{version:8,sources:{},layers:[{id:'bg',type:'background',paint:{'background-color':'#f2f2ee'}}]},sat:{version:8,sources:{sat:{type:'raster',tiles:['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'],tileSize:256,attribution:'Esri World Imagery · Esri, Maxar, Earthstar Geographics and GIS User Community'}},layers:[{id:'sat',type:'raster',source:'sat'}]}};
 const map=new maplibregl.Map({container:'map',style:styles.light,bounds:[[m.bounds[0],m.bounds[1]],[m.bounds[2],m.bounds[3]]],fitBoundsOptions:{padding:25}});map.addControl(new maplibregl.NavigationControl());
 const rowLookup=new Map<string,number>(a.MANZENT.map((id,i)=>[String(id),i]));let popup:maplibregl.Popup|null=null;let placing=false;let addPoint=(p:number[])=>{};let simPoints:number[][]=[],simRoute:number[][]=[],simOrigin:number[]|null=null;
 function simDraw(points:number[][],route:number[][],origin:number[]|null=null){simPoints=points;simRoute=route;simOrigin=origin;if(!ready)return;const data:any={type:'FeatureCollection',features:[...(origin?[{type:'Feature',properties:{origin:true},geometry:{type:'Point',coordinates:origin}}]:[]),...points.map((p,i)=>({type:'Feature',properties:{number:i+1},geometry:{type:'Point',coordinates:p}})),...(route.length>1?[{type:'Feature',properties:{},geometry:{type:'LineString',coordinates:route}}]:[])]};const src=map.getSource('simulation') as any;if(src)src.setData(data);else{map.addSource('simulation',{type:'geojson',data});map.addLayer({id:'sim-route',type:'line',source:'simulation',filter:['==',['geometry-type'],'LineString'],paint:{'line-color':'#1368b0','line-width':4}});map.addLayer({id:'sim-point',type:'circle',source:'simulation',filter:['==',['geometry-type'],'Point'],paint:{'circle-color':['case',['==',['get','origin'],true],'#1368b0','#17683e'],'circle-radius':9,'circle-stroke-color':'white','circle-stroke-width':2}})}for(const id of ['sim-route','sim-point'])if(map.getLayer(id))map.moveLayer(id)}
 const sourceId='manzanas-vector', layerId='manzanas-fill', lineId='manzanas-line', sourceLayer='manzanas';
 let ready=false;let activeBase="light";let parksWanted=false;
 let lastKey='';let lastValues:unknown[]|undefined;let lastCut='';let tileError=false;
 function applyPaint(){if(!ready||!map.getLayer(layerId))return;const p=getPaint(),selected=getSelection(),values=a[p.field];
  const key=JSON.stringify([p.field,p.cuts,p.only,p.hide]);
  if(key===lastKey&&values===lastValues&&selected===lastCut)return;
  const expr=thematicExpressions(a,p,m.cuts,selected);
  map.setPaintProperty(layerId,'fill-color',expr.color);
  map.setPaintProperty(layerId,'fill-opacity',expr.opacity);
  map.setFilter(layerId,expr.filter);map.setFilter(lineId,expr.filter);
  lastKey=key;lastValues=values;lastCut=selected;
 }
 function refresh(){if(!ready)return;applyPaint();if(tileError)return;onStatus(map.getZoom()<9?'Acércate al mapa para ver las manzanas.':'Cartografía por teselas · acerca el mapa para ver mayor detalle.');}
 map.on('style.load',()=>{ready=true;tileError=false;lastKey='';lastValues=undefined;lastCut='';
  const url=new URL(root+'manzanas.pmtiles',document.baseURI).href;
  map.addSource(sourceId,{type:'vector',url:'pmtiles://'+url,promoteId:{[sourceLayer]:'row'},attribution:'INE · Censo 2024'});
  map.addLayer({id:layerId,type:'fill',source:sourceId,'source-layer':sourceLayer,minzoom:9,paint:{'fill-color':palette[0],'fill-opacity':.28}});
  map.addLayer({id:lineId,type:'line',source:sourceId,'source-layer':sourceLayer,minzoom:12,paint:{'line-color':'#555555','line-width':['interpolate',['linear'],['zoom'],12,0,14,.25,17,.65],'line-opacity':.45}});
  refresh();void parks(parksWanted);simDraw(simPoints,simRoute,simOrigin);
 });
 map.on('error',e=>{const event=e as any;const msg=String(e.error?.message??e.error??'');if(event.sourceId===sourceId||/pmtiles|range|manzanas\.pmtiles/i.test(msg)){tileError=true;onStatus('No se pudieron cargar las teselas de manzanas. Comprueba manzanas.pmtiles y el soporte HTTP Range del servidor.');}else if(event.sourceId==='parks'&&parksWanted){onStatus('Servicio de áreas verdes MINVU no disponible. Los indicadores históricos no cambian.');}else if(!ready)onStatus('No se pudo cargar el mapa base. Prueba Esri o Sin mapa base.');console.warn(e.error)});
 map.on('moveend',refresh);let clickSequence=0;
 map.on('click',async e=>{if(placing){popup?.remove();addPoint([e.lngLat.lng,e.lngLat.lat]);return}if(!map.getLayer(layerId))return;const f=map.queryRenderedFeatures(e.point,{layers:[layerId]})[0];if(!f)return;
  const i=featureRow(f.properties,a.MANZENT,rowLookup);if(i===null||String(f.properties.MANZENT)!==String(a.MANZENT[i])||String(f.properties.CUT)!==String(a.CUT[i])){onStatus('No se pudo identificar la manzana seleccionada.');return;}
  const seq=++clickSequence;await onClick(i);if(seq!==clickSequence||placing||!ready)return;popup?.remove();const content=document.getElementById('detail')!.cloneNode(true) as HTMLElement;content.removeAttribute('id');content.className='map-detail';popup=new maplibregl.Popup({maxWidth:'390px'}).setLngLat(e.lngLat).setDOMContent(content).addTo(map);
 });
 async function parks(wanted:boolean){
  parksWanted=wanted;if(!ready)return;
  if(!wanted){if(map.getLayer('parks'))map.removeLayer('parks');if(map.getSource('parks'))map.removeSource('parks');return}
  try{
   if(!map.getSource('parks'))map.addSource('parks',{type:'raster',tiles:['https://geoide.minvu.cl/server/rest/services/Catastros/%C3%81reas_Verdes_MINVU_INE_2023/MapServer/export?bbox={bbox-epsg-3857}&bboxSR=3857&imageSR=3857&size=256,256&format=png32&transparent=true&layers=show:0&f=image'],tileSize:256,bounds:m.bounds,minzoom:9,maxzoom:19,attribution:'<a href="https://ide.minvu.cl/datasets/MINVU::areas-verdes-minvu-ine/about" target="_blank" rel="noopener noreferrer">MINVU–INE · Catastro de Áreas Verdes 2023 (servicio oficial)</a>'});
   if(!map.getLayer('parks'))map.addLayer({id:'parks',type:'raster',source:'parks',paint:{'raster-opacity':.85,'raster-fade-duration':0}});
   for(const id of ['sim-route','sim-point'])if(map.getLayer(id))map.moveLayer(id);
  }catch(e){onStatus('No se pudo activar el servicio de áreas verdes MINVU: '+e)}
 }

 return {map,refresh,parks,simDraw,simMode:(v:boolean,cb:(p:number[])=>void)=>{placing=v;addPoint=cb;map.getCanvas().style.cursor=v?'crosshair':'';if(v)popup?.remove()},basemap:(v:string)=>{if(!styles[v]||v===activeBase)return;activeBase=v;popup?.remove();ready=false;++clickSequence;onStatus('Cambiando mapa base…');map.setStyle(styles[v],{diff:false});},repaint:applyPaint,zoom:(c?:Commune)=>{const b=c?.bounds??m.bounds;map.fitBounds([[b[0],b[1]],[b[2],b[3]]],{padding:30});void refresh()}}}
