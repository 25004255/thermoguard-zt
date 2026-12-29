import { t, num, lang } from '../i18n/index.js';

const charts = new Map();
const hidden = new Set();
let cursor = -1;
export function dispose() {
    charts.forEach(c => c.destroy());
    charts.clear();
    cursor = -1;
}
const gridMarks = {
    id:'marks',
    afterDatasetsDraw(chart) {
        const {ctx,scales:{x},chartArea:{top,bottom}}=chart;
        ctx.save();
        chart.rows.forEach((r,i)=>{
            if (!r.event && i!==cursor) return;
            const px=x.getPixelForValue(i);
            ctx.strokeStyle=i===cursor ? '#9aaac2' : r.state==='ISOLATED' ? '#f65e57' : r.state==='WARNING' ? '#eab308' : '#22c55e';
            ctx.setLineDash([4,3]);
            ctx.beginPath();ctx.moveTo(px,top);ctx.lineTo(px,bottom);ctx.stroke();
            if(r.event) {
                ctx.fillStyle=ctx.strokeStyle;
                ctx.fillRect(px-3,top,6,6);
            }
        });
        ctx.restore();
    },
    afterEvent(c,{event:e,replay}) {
        if(replay || !['mousemove','mouseout','touchmove','touchstart'].includes(e.type)) return;
        const i=e.type==='mouseout' ? -1 : c.scales.x.getValueForPixel(e.x);
        if(i===cursor) return;
        cursor=i;
        charts.forEach(chart=>{
            const active=chart.rows[i] ? chart.data.datasets.flatMap((s,j)=>
                chart.isDatasetVisible(j)&&s.data[i]!=null ? [{datasetIndex:j,index:i}]:[]) : [];
            chart.setActiveElements(active);
            if(chart!==c) chart.tooltip.setActiveElements([], {x:0,y:0});
            chart.draw();
        });
    }
};
export function draw(id,rows,kind,truth) {
    const canvas=document.getElementById(id);
    if(!canvas || !rows.length) return;
    const light=document.documentElement.dataset.theme==='light';
    const colors=light ? ['#1462cf','#a15a00','#138061','#35435b','#c42a39'] :
        ['#54a2ff','#ffbd54','#46ccae','#e5efff','#fa696c'];
    const css=getComputedStyle(canvas);
    const muted=css.getPropertyValue('--muted'), line=css.getPropertyValue('--edge');
    function series(key,color,extra={}) {
        const unit=key==='current_a'?'A':'°C';
        return {label:t(key),key,unit,borderColor:color,backgroundColor:color,borderWidth:1.8,
            pointRadius:rows.length===1?3:0,pointHoverRadius:3,hidden:hidden.has(key),
            data:rows.map(r=>key==='threshold'?57:r[key]),...extra};
    }
    const sets=kind==='signals' ? [
        series('residual_c',colors[1]),series('current_a',colors[2],{yAxisID:'current'})
    ] : [
        series('sensor_c',colors[0],{borderWidth:2.2}),series('predicted_c',colors[1]),
        series('lower_bound_c',colors[2],{borderWidth:1}),
        series('upper_bound_c',colors[2],{fill:'-1',backgroundColor:'rgba(47,197,167,.13)',borderWidth:1}),
        series('threshold',colors[4],{borderDash:[6,5],borderWidth:1.3}),
        ...(truth?[series('ground_truth_c',colors[3],{borderDash:[3,4]})]:[])
    ];
    const data={labels:rows.map(r=>r.time_s),datasets:sets};
    if(!charts.has(id)){
        const axis=title=>({title:{display:true,text:title,color:muted,font:{size:11}},
            ticks:{color:muted,maxTicksLimit:6,maxRotation:0},grid:{color:line},border:{display:false}});
        const opts={
            locale:lang==='vi'?'vi-VN':'en-US',responsive:true,maintainAspectRatio:false,
            animation:false,interaction:{mode:'index',intersect:false},
            scales:{x:axis(t('time_s')+' (s)'),y:{...axis('°C'),
                ...(kind==='signals'?{suggestedMin:-6,suggestedMax:6}:{suggestedMin:20,suggestedMax:60})},
                ...(kind==='signals'?{current:{...axis('A'),position:'right',grid:{display:false},min:0,suggestedMax:10}}:{})},
            plugins:{
                legend:{display:false},
                tooltip:{callbacks:{
                    title:items=>items[0]?.label+' s',
                    label:({dataset:s,raw})=>s.label+'  '+num(raw,2)+' '+s.unit,
                    afterBody:items=>{
                        const r=items[0]?.chart.rows[items[0].dataIndex];
                        return r?.event?t('eventMark')+' · '+t(r.state)+' · '+t(r.reason):'';
                    }
                }}
            }
        };
        const chart=new Chart(canvas,{type:'line',data,options:opts,plugins:[{...gridMarks,beforeInit(c){c.rows=rows;}}]});
        charts.set(id,chart);
        const legend=document.getElementById(id+'-legend');
        sets.forEach(s=>{
            const b=document.createElement('button');
            b.className='key';
            b.style.setProperty('--key',s.borderColor);
            b.textContent=s.label;
            b.setAttribute('aria-pressed',String(!s.hidden));
            b.onclick=()=>{
                if(hidden.has(s.key))hidden.delete(s.key);else hidden.add(s.key);
                charts.forEach((c,cid)=>{
                    c.data.datasets.forEach((set,i)=>{
                        set.hidden=hidden.has(set.key);
                        document.getElementById(cid+'-legend').children[i].setAttribute('aria-pressed',String(!set.hidden));
                    });
                    c.update('none');
                });
            };
            legend.append(b);
        });
    }else{
        const c=charts.get(id);
        c.rows=rows;
        c.data.labels=data.labels;
        sets.forEach((s,i)=>Object.assign(c.data.datasets[i],s));
        c.update('none');
    }
}
