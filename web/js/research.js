import {t,num} from '../i18n/index.js';
import {draw,dispose} from './charts.js';
const file=async part=>{
 const res=await fetch('/api/research'+part);
 if(!res.ok)throw Error();
 return res.json()
}
function table(rows,keys){
 const format=(v,k)=>v==null?'—':typeof v==='number'?num(v,Number.isInteger(v)?0:2):typeof v==='boolean'?(v?'✓':'–'):t(v);
 return '<div class="scroll"><table><thead><tr>'+keys.map(k=>'<th>'+t(k)+'</th>').join('')+'</tr></thead><tbody>'+
 rows.map(r=>'<tr>'+keys.map(k=>'<td>'+(k==='seed'?'<button data-seed="'+r.seed+'">'+t('replay')+' '+r.seed+'</button>':format(r[k],k))+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
}
export async function research(page,truth){
 const panel=document.getElementById('research');
 panel.className='panel';panel.innerHTML=t('loading');
 try{
 const s=await file('');
 if(!panel.isConnected)return;
 const columns=['policy','detected','eligible','missed','early','false_isolation','healthy','latency_s','hot_s','downtime_pct'];
 const files=['report.md','raw_results.csv','paired_results.csv','manifest.json','config.json'];
 panel.innerHTML='<div class="tools">'+files.map(f=>'<a download href="/api/research/'+f+'">'+f+'</a>').join('')+'</div><p>'+t('hash')+' · '+s.hash.slice(0,16)+'</p>';
 if(page==='sensitivity'){
 panel.innerHTML+='<p>'+t('summaryNote')+'</p>'+table(s.sensitivity,['factor','value',...columns]);return
 }
 if(page!=='failures'){
 panel.innerHTML+='<p>'+t('summaryNote')+'</p>'+table(s.summary,['suite',...columns])+'<h2>'+t('paired')+'</h2><p>'+t('pairedNote')+'</p>'+table(s.paired,['suite','pair','first_only','second_only','median_s','q1_s','q3_s'])+'<p><a href="#failures">'+t('failures')+' →</a></p>';return
 }
 const all=await file('/rows');
 let index=0;
 panel.innerHTML+='<p>'+t('failureNote')+'</p><div class="tools">'+['filter','scenario','policy'].map((key,i)=>'<select aria-label="'+t(key)+'">'+[['missed','early','false_isolation','all'],['all',...new Set(all.map(x=>x.scenario))],['all','A','B','C']][i].map(x=>'<option value="'+x+'">'+t(x)+'</option>').join('')+'</select>').join('')+'<button id="prev">'+t('previous')+'</button><span id="page"></span><button id="next">'+t('next')+'</button></div><div id="records"></div><div id="trace"></div>';
 const el=id=>panel.querySelector('#'+id);
 const filters=[...panel.querySelectorAll('select')];
 function show(){
  const [f,sc,p]=filters.map(x=>x.value);
  const list=all.filter(r=>(f==='all'||r[f])&&(sc==='all'||sc===r.scenario)&&(p==='all'||p===r.policy));
  el('prev').disabled=index===0;el('next').disabled=index+8>=list.length;
  el('page').textContent=(list.length?index+1:0)+'–'+Math.min(index+8,list.length)+' / '+list.length;
  el('records').innerHTML=list.length?table(list.slice(index,index+8),['seed','scenario','policy','reason','stop_s','hot_s','peak_c']):t('none');
 }
 filters.forEach(x=>x.onchange=()=>{index=0;show()});
 el('prev').onclick=()=>{index-=8;show()};el('next').onclick=()=>{index+=8;show()};show();
 let request=0;
 el('records').onclick=async e=>{
  const seed=e.target.dataset.seed;if(!seed)return;
  const rid=++request, target=el('trace');
  dispose();target.textContent=t('loading');
  try{
   const data=await file('/replay?seed='+seed);
   if(!panel.isConnected||rid!==request)return;
   target.innerHTML='<h2>'+t('replayed')+' · '+seed+'</h2><p>'+t(data.changed?'changed':'match')+'</p><p>'+t('desc.'+data.scenario)+'</p><label><input id="actual" type="checkbox" '+(truth?'checked':'')+'>'+t('truth')+'</label>'+['A','B','C'].map(p=>'<h3>'+p+' · '+t(p+'.name')+'</h3><div class="legend" id="r'+p+'-legend"></div><div class="canvas"><canvas id="r'+p+'"></canvas></div>').join('');
   function redraw(){
    dispose();
    for(const p of 'ABC'){el('r'+p+'-legend').replaceChildren();draw('r'+p,data.history.map(x=>x.policies[p]),'temperature',el('actual').checked)}
   }
   el('actual').onchange=redraw;redraw();target.scrollIntoView()
  }catch{target.textContent=t('error')}
 }
 }catch{panel.textContent=t('unavailable')}
}
