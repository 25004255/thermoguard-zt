import {lang, language, num, t} from '../i18n/index.js';
import {draw,dispose} from './charts.js';
import {icon} from './icons.js';
import {research} from './research.js';

const $=id=>document.getElementById(id);
const groups={
    operations:['overview','points','compare','events'],
    intelligence:['analytics','integrity','inspector'],
    research:['lab','results','failures','sensitivity'],
    system:['architecture','settings','docs']
};
const points=['EV-01','EV-02','EV-03','EV-04'];
const policies=['A','B','C'];
const route=()=>Object.values(groups).flat().includes(location.hash.slice(1))?location.hash.slice(1):'overview';
let page=route(), state, point='EV-03', policy='C', mode='ABC', truth=false, span=300;
let theme=localStorage.getItem('tg-theme')==='light'?'light':'dark';
let actionPending=false, serial=0, draft, seed, filterPoint='', filterPolicy='';
const time=s=>s==null?'—':[Math.floor(s/3600),Math.floor(s/60)%60,Math.floor(s%60)].map(x=>String(x).padStart(2,'0')).join(':');
const unit=(x,u,d=1)=>Number.isFinite(x)?num(x,d)+' '+u:'—';
const badge=s=>s?`<span class="badge ${s}">${t(s)}</span>`:'—';
const auth=row=>!row?'—':`<span class="auth ${row.auth_ok?'good':'bad'}">${icon(row.auth_ok?'ok':'failures')}${t(row.auth_ok?'verified':'invalid')}</span>`;
const pair=(name,value)=>`<div class="pair"><span>${t(name)}</span><strong>${value}</strong></div>`;
const click=(id,symbol=id,label=true)=>`<button data-action="${id}" title="${t(id)}" aria-label="${t(id)}">${symbol?icon(symbol):''}${label?`<span>${t(id)}</span>`:''}</button>`;
const select=(id,label,items,current,format=t)=>`<select id="${id}" title="${t(label)}" aria-label="${t(label)}">${items.map(x=>`<option value="${x}" ${x===current?'selected':''}>${format(x)}</option>`).join('')}</select>`;
const speed=()=>select('speed','speed',[1,2,5,10,20,30,60,120],state.speed,x=>x+'×');
const choosePolicy=()=>select('policy','policy',policies,policy,x=>x+' · '+t(x+'.name'));
const choosePoint=()=>select('point','pointSelect',points,point);
const windowControl=()=>select('span','window',[60,120,300,900],span,x=>x===900?t('all'):x+' s');
const truthControl=()=>`<label class="check" title="${t('truthNote')}"><input id="truth" type="checkbox" ${truth?'checked':''}>${t('truth')}</label>${truth?`<small>${t('truthNote')}</small>`:''}`;
const nav=()=>Object.entries(groups).map(([name,pages])=>`
    <h3>${t('nav.'+name)}</h3>
    ${pages.map(id=>`<a href="#${id}" ${id===page?'aria-current="page"':''}>${icon(id)}${t(id)}</a>`).join('')}`).join('');
const rowAt=(frame,id=point,p=policy)=>frame?.points?.[id]?.[p]??(id==='EV-03'?frame?.policies?.[p]:null);
const historyFor=(p=policy,id=point)=>state.history.slice(-span).map(f=>rowAt(f,id,p)).filter(Boolean);
const latest=(id=point,p=policy)=>rowAt(state.history.at(-1),id,p);
const progress=()=>state.history.at(-1)?.time_s??0;
function content(id,html) {
    if($(id)&&$(id)._html!==html){$(id).innerHTML=html;$(id)._html=html;}
}
const graph=(id,label)=>`<div class="legend" id="${id}-legend"></div><div class="canvas"><canvas role="img" aria-label="${t(label)}" id="${id}"></canvas></div>`;
const panel=(title,body,right='',extra='')=>`<section class="panel ${extra}"><div class="head"><h2>${t(title)}</h2>${right}</div>${body}</section>`;
const chart=(id='thermal',label='chart')=>panel(label,graph(id,label),`<div class="tools"><b class="mono">${point} · ${policy}</b>${windowControl()}${click('save','save',false)}</div>`,'plot');
const downloads=(prefix='export')=>`<div class="tools">${['csv','json'].map(ext=>`<a class="button" download href="/api/${prefix}.${ext}">${icon('save')}${ext.toUpperCase()}</a>`).join('')}</div>`;
function listTable(headers,rows) {
    if(!rows.length)return `<p class="empty">${t('none')}</p>`;
    return `<div class="scroll"><table><thead><tr>${headers.map(h=>`<th>${t(h)}</th>`).join('')}</tr></thead><tbody>${rows.map(cells=>`<tr>${cells.map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
}
function showEvents(recent=false) {
    const events=state.events.filter(e=>recent||((!filterPoint||e.charger_id===filterPoint)&&(!filterPolicy||e.policy===filterPolicy))).reverse();
    return listTable(['time_s','charger_id','policy','state','reason'],events.slice(0,recent?4:events.length).map(e=>[
        time(e.event_time_s??e.tick),`<button class="link" data-inspect="${e.charger_id}" data-p="${e.policy}">${e.charger_id}</button>`,
        e.policy,badge(e.state),t(e.reason)]));
}
function readings(r,detail=false) {
    if(!r)return t('loading');
    return pair('sensor_c',unit(r.sensor_c,'°C'))+pair('predicted_c',unit(r.predicted_c,'°C'))+
        pair('residual_c',unit(r.residual_c,'°C',2))+pair('band',num(r.lower_bound_c)+' – '+num(r.upper_bound_c)+' °C')+
        pair('current_a',unit(r.current_a,'A',2))+pair('auth_ok',auth(r))+
        (detail?pair('streak',r.streak)+pair('time_s',time(r.time_s))+pair('reason',t(r.reason)):'');
}
function decision(r) {
    if(!r) return t('loading');
    const s=r.decision_snapshot;
    return (s?`<p>${t('action',{time:time(s.time_s),reason:t(s.reason).toLowerCase()})}</p>${readings(s,true)}`:`<p>${t('noDecision')}</p>`)+
        (r.sensor_latched?`<b class="bad">${t('sensor_latched')}</b>`:'')+
        `<p>${t('manual')}</p>`;
}
function small(r) {
    return r?`<div class="decision">${badge(r.state)} <strong>${t(r.decision_snapshot?.reason??r.reason)}</strong></div>`+readings(r):t('loading');
}
function station() {
    return `<div class="points">${points.map(id=>`<button class="station" data-point="${id}" aria-pressed="${id===point}"><span id="${id}"></span></button>`).join('')}</div>`;
}
function card(id) {
    const r=latest(id);
    if(!r)return id+' · '+t('loading');
    const data=historyFor(policy,id).slice(-120);
    const trace=data.map((row,i)=>row.sensor_c==null?'':(i&&data[i-1].sensor_c!=null?'L':'M')+
        (i*100/Math.max(data.length-1,1)).toFixed(1)+' '+Math.max(1,Math.min(31,32-(row.sensor_c-20)*.72)).toFixed(1)).join(' ');
    return `<span class="line"><b>${icon('points')}${id}</b>${badge(r.state)}</span>
    <span class="line"><strong title="${t('sensor_c')}">${num(r.sensor_c)} <small>°C</small></strong>
    <svg class="trace" viewBox="0 0 100 32" preserveAspectRatio="none" aria-hidden="true"><path d="${trace}"/></svg></span>
    <span class="line"><span>${t('predicted_c')} ${unit(r.predicted_c,'°C')}</span><b>${unit(r.current_a,'A')}</b></span>
    <span class="line">${auth(r)}<span>${t(r.decision_snapshot?.reason??r.status)}</span></span>`;
}
function view() {
    switch(page) {
        case 'overview': return station()+`<div class="split">${chart()}${panel('inspector','<div id="small"></div>',`<a href="#inspector">${point} ↗</a>`)}</div>`+
            panel('recent','<div id="recent"></div>',`<a href="#events">${t('more')} →</a>`);
        case 'points':return station()+panel('points','<div id="pointTable"></div>',downloads())+panel('now','<div id="details"></div>',`<a href="#inspector">${point} ↗</a>`);
        case 'events':return panel('events','<div id="events"></div>',`<div class="tools">${select('filterPoint','charger_id',['',...points],filterPoint,x=>x||t('all'))}${select('filterPolicy','policy',['',...policies],filterPolicy,x=>x||t('all'))}${downloads()}</div>`);
        case 'analytics':return chart()+panel('residual_c',graph('signals','residual_c'));
        case 'integrity':return panel('auth_ok','<div id="integrity"></div><p>'+t('integrityNote')+'</p>',downloads());
        case 'inspector':return `<div class="columns">${panel('now','<div id="current"></div>',point+' · '+policy)}
            ${panel('decision','<div id="decision"></div>'+click('recover','ok'))}</div>`+chart();
        case 'compare':return `<div class="comparison">${[...mode].map(p=>panel(p+' · '+t(p+'.name'),`<p>${t(p+'.note')}</p><div id="compare${p}"></div>${graph('plot'+p,'chart')}`)).join('')}</div><p>${t('rules')}</p>`;
        case 'settings':return panel('settings',`<div class="tools">${click('theme')}${click('full')}${truthControl()}${windowControl()}</div><p>${t('rules')}</p><p>${t('about')}</p>`);
        case 'architecture':case 'docs':return panel(page,`<p>${t('guide')}</p><p>${t('physics')}</p><code>C dT/dt = I²R − G(T − Tₐ)</code><p>${t('pipeline')}</p>
            ${policies.map(p=>`<p><b>${p} · ${t(p+'.name')}</b> ${t(p+'.note')}</p>`).join('')}
            <p>${t('rules')}</p><p>${t('integrityNote')}</p><p>${t('desc.blind_spot')}</p><p>${t('about')}</p><a href="/docs">${t('api')} ↗</a>`);
        case 'lab':return panel('scenario',`<div class="tools">${select('draft','scenario',state.scenarios,draft??state.scenario)}
            <label>${t('seed')} <input id="seed" type="number" required min="0" max="2147483643" value="${seed??state.seed}"></label>${click('apply','start')}${downloads()}</div><p id="desc">${t('desc.'+(draft??state.scenario))}</p><p>${t('rules')}</p><p>${t('physics')}</p>`)+chart()+'<div id="research"></div>';
        default:return '<div id="research"></div>';
    }
}
function toolbar(){
    if(page==='compare')return choosePoint()+select('mode','compare',['AB','BC','AC','ABC'],mode,x=>x.split('').join(' / '))+windowControl()+truthControl();
    return (['analytics','inspector','lab'].includes(page)?choosePoint():'')+
        (['analytics','inspector','lab','overview','points','integrity'].includes(page)?choosePolicy():'')+
        (['overview','analytics','inspector','lab','failures'].includes(page)?truthControl():'');
}
function render(){
    if(!state)return;
    dispose();
    document.documentElement.lang=lang;
    document.documentElement.dataset.theme=theme;
    document.title=t(page)+' · ThermoGuard-ZT';
    $('app').innerHTML=`<aside>
        <div class="brand"><img src="/assets/mark.svg" alt="">ThermoGuard<span>ZT</span></div>
        <nav><a href="/">← ${lang==="vi"?"Bãi sạc":"Community View"}</a>${nav()}</nav><footer>${icon('lab')}${t('sim')} <small>v4.0</small></footer>
    </aside><div id="shade" data-action="menu"></div>
    <main>
    <header><div class="tools">${click('menu','menu',false)}<b class="facility">${icon('facility')}${t('site')}</b><span id="running"></span><b class="mono" id="clock"></b>
        ${select('scenario','scenario',state.scenarios,state.scenario)}</div>
        <div class="tools">${click('demo','start')}<div id="pauseBtn"></div>${speed()}${click('reset','reset',false)}
        <div class="lang" role="group" aria-label="${t('lang')}">${['en','vi'].map(id=>`<button lang="${id}" data-lang="${id}" aria-pressed="${lang===id}">${id.toUpperCase()}</button>`).join('')}</div>
        ${click('theme','theme',false)}${document.fullscreenEnabled?click('full','full',false):''}</div>
    </header>
    <article><small>${lang==="vi"?"Chế độ mô phỏng":"Simulation Mode"}</small><div class="title"><h1>${t(page)}</h1><div class="tools">${toolbar()}</div></div>
        ${page==='overview'?'<div id="counts"></div>':''}
        ${view()}
    </article></main>`;
    $('app').setAttribute('aria-busy','false');
    update();
    if($('research'))research(page,truth);
}
function update(){
    const rows=points.map(id=>latest(id)).filter(Boolean);
    const r=latest(), now=progress();
    content('running',badge(state.running?'running':now>=900?'completed':'paused'));
    content('clock',time(now));
    content('pauseBtn',now>=900?click('reset','reset'):click(state.running?'pause':'start'));
    if($('scenario').value!==state.scenario)$('scenario').value=state.scenario;
    if(+$('speed').value!==state.speed)$('speed').value=state.speed;
    if($('counts')){
        content('counts',[['active',rows.filter(x=>x.current_a>0).length],['warnings',rows.filter(x=>x.state==='WARNING').length],
            ['isolations',rows.filter(x=>['ISOLATED','RECOVERY'].includes(x.state)).length],
            ['auth_ok',rows.filter(x=>x.auth_ok).length+'/'+rows.length]].map(([k,n])=>`<span><b>${n}</b> ${t(k)}</span>`).join('')+`<a href="#compare">A / B / C · ${t('compare')} →</a>`);
    }
    if($('EV-01'))points.forEach(id=>content(id,card(id)));
    if($('events'))content('events',showEvents());
    if($('recent'))content('recent',showEvents(true));
    if($('small'))content('small',small(r));
    if($('pointTable'))content('pointTable',listTable(['charger_id','time_s','state','sensor_c','predicted_c','current_a','auth_ok','reason'],rows.map(x=>[x.charger_id,time(x.time_s),badge(x.state),unit(x.sensor_c,'°C'),unit(x.predicted_c,'°C'),unit(x.current_a,'A'),auth(x),t(x.reason)])));
    if($('integrity'))content('integrity',listTable(['charger_id','time_s','auth_ok','sensor_c','status','streak'],rows.map(x=>[x.charger_id,time(x.time_s),auth(x),unit(x.sensor_c,'°C'),t(x.status),x.streak])));
    if($('details'))content('details',small(r));
    if($('current')&&r){
        content('current',badge(r.state)+readings(r,true)+`<p>${r.sensor_c==null?t('MISSING_SENSOR'):t('explain',{sensor:num(r.sensor_c),estimate:num(r.predicted_c),delta:num(r.residual_c,2)})}</p><small>${t('rules')}</small>`);
        content('decision',decision(r));
        document.querySelector('[data-action="recover"]').disabled=!r.recovery_ready;
    }
    if($('thermal'))draw('thermal',historyFor(),'temperature',truth);
    if($('signals'))draw('signals',historyFor(),'signals',false);
    if(page==='compare')for(const p of mode){
        const x=latest(point,p), rows=historyFor(p);
        if(!x)continue;
        content('compare'+p,badge(x.state)+pair('sensor_c',unit(x.sensor_c,'°C'))+pair('current_a',unit(x.current_a,'A'))+
            pair('auth_ok',auth(x))+pair('status',t(x.status))+pair('stop_s',x.decision_snapshot?.time_s??'—')+
            (truth?pair('ground_truth_c',unit(x.ground_truth_c,'°C'))+pair('hot_s',rows.filter(a=>a.ground_truth_c>=57).length+' · '+t('shown')):''));
        draw('plot'+p,rows,'temperature',truth);
    }
}

async function sync(action='state',payload={}) {
    if(actionPending)return;
    const command=action!=='state', id=++serial;
    actionPending=command;
    try{
        const response=await fetch('/api/'+action+(!command&&state?'?since='+progress()+'&run_id='+state.run_id:''),command?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}:{cache:'no-store'});
        if(id!==serial)return;
        if(!response.ok)throw new Error(response.status<500?'rejected':'error');
        const next=await response.json();
        if(id!==serial)return;
        const rebuild=!state||action==='demo';
        if(!command&&next.run_id===state?.run_id)next.history=state.history.slice(0,next.history[0].tick-1).concat(next.history);
        state=next;
        if(action==='demo'){
            point='EV-03';policy='C';mode='ABC';span=900;draft=seed=undefined;
            page='overview';history.replaceState(null,'','#overview');
        }
        if(command||$('notice').dataset.code==='error')$('notice').hidden=true;
        if(rebuild)render();else update();
    }catch(e){
        if(id!==serial)return;
        const code=e.message==='rejected'?'rejected':'error';
        if(!['rejected','error'].includes(e.message))console.error(e);
        $('notice').dataset.code=code;
        $('notice').innerHTML=t(code)+' '+click('retry','reset');
        $('notice').hidden=false;
    }finally{
        if(command)actionPending=false;
    }
}
document.addEventListener('click',e=>{
    const b=e.target.closest('button,[data-action],nav a');
    if(!b)return;
    const {lang:id,point:key,action,inspect,p}=b.dataset;
    if(id){language(id);render();return;}
    if(key){point=key;render();return;}
    if(inspect){point=inspect;policy=p;location.hash='inspector';return;}
    if(b.matches('nav a'))document.body.classList.remove('open');
    switch(action){
        case 'menu':document.body.classList.toggle('open');break;
        case 'theme':theme=theme==='dark'?'light':'dark';localStorage.setItem('tg-theme',theme);render();break;
        case 'full':if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen?.();break;
        case 'demo':case 'start':case 'pause':case 'reset':sync(action);break;
        case 'recover':if(confirm(t('manual'))) sync('recover',{charger_id:point,policy});break;
        case 'apply':if($('seed').reportValidity())sync('reset',{scenario:$('draft').value,seed:+$('seed').value});break;
        case 'retry':$('notice').hidden=true;sync();break;
        case 'save':{
            const link=document.createElement('a');
            link.download='ThermoGuard-'+point+'-'+policy+'.png';
            link.href=$('thermal').toDataURL();link.click();break;
        }
    }
});
document.addEventListener('input',e=>{if(e.target.id==='seed')seed=e.target.value;});
document.addEventListener('change',e=>{
    const v=e.target.value;
    switch(e.target.id){
        case 'speed':sync('speed',{speed:+v});return;
        case 'scenario':draft=v;if($('draft')){$('draft').value=v;content('desc',t('desc.'+v));}sync('reset',{scenario:v});return;
        case 'draft':draft=v;content('desc',t('desc.'+v));return;
        case 'point':point=v;break;
        case 'policy':policy=v;break;
        case 'mode':mode=v;break;
        case 'truth':truth=e.target.checked;break;
        case 'span':span=+v;break;
        case 'filterPoint':filterPoint=v;update();return;
        case 'filterPolicy':filterPolicy=v;update();return;
        default:return;
    }
    render();
});
window.addEventListener('hashchange',()=>{page=route();render();window.scrollTo(0,0);});
document.addEventListener('keydown',e=>{if(e.key==='Escape')document.body.classList.remove('open');});
async function poll(){
    if(!document.hidden)await sync();
    setTimeout(poll,state?.running?650:2400);
}
poll();


