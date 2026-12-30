"""ThermoGuard research lab. Synthetic, single connector, no hardware I/O."""
import numpy as np
from pathlib import Path
import csv, json, hashlib
from html import escape

SCENES = ['Normal','Load step','Ventilation dip','Overheat','Stuck sensor','Hidden heat','Missing sensor','Blind spot']
POLICIES = ['A / Threshold','B / Fixed residual','C / Thermal envelope']
DT, STEPS, ONSET = 1., 900, 300
HOT, EPS, N, TIMEOUT = 57., 6., 5, 8
# Nominal R=.10 ohm, G=.40 W/K, C=48 J/K. Illustrative parameters only.
C, R, G = 48., .10, .40

def run(k=10, stress=False):
    """One row per seed. Dimension 2 indexes A,B,C and passive reference."""
    base = 2000 if stress else 1000
    seeds = np.arange(base,base+8*k)
    scene = np.repeat(np.arange(8), k)
    n = len(scene)
    rngs = [np.random.default_rng(int(x)) for x in seeds]
    def uniform(a,b):
        return np.array([r.uniform(a,b) for r in rngs])[:,None]
    ta = uniform(26,32)
    r0 = uniform(.083,.117) if stress else uniform(.093,.107)
    cooling = uniform(.62,1.38) if stress else uniform(.86,1.14)
    load = uniform(7.4,8.4)
    noise = np.array([r.normal(0,.42 if stress else .18,STEPS) for r in rngs])
    scene = scene[:,None]
    shape=(n,4)
    plant = np.broadcast_to(ta,shape).copy()
    shell = plant.copy()
    sense = plant.copy()
    nominal = plant.copy()
    low = plant.copy()
    high = plant.copy()
    stop = np.full(shape,-1)
    streak = np.zeros(shape,int)
    hot_s = np.zeros(shape)
    lost = np.zeros(shape)
    peak = plant.copy()
    # Two-node plant C1=18,C2=48,G12=1.2,G2a=.60*cooling.
    a,b,c=1.2/18,1.2/48,.60*1.38/48
    fastest=(a+b+c+np.sqrt((a+b+c)**2-4*a*c))/2
    assert 0<DT<=min(1/fastest,39/.52)/10
    for t in range(STEPS):
        active = t >= ONSET
        # Pre-fault demand and exogenous noise are shared across policies.
        demand = np.where((scene==1)&(t<ONSET),2.,load)
        demand = np.where(((scene==4)|(scene==5)) & (t<ONSET),0.,demand)
        demand = np.where(scene==7,6.,demand)
        current = np.where(stop>=0,0.,demand)
        lost += ((stop>=0)&(demand>0))*DT
        r = np.where(np.isin(scene,[3,5,7]) & active,.48,r0)
        g = .60*cooling*np.where((scene==2)&active&(t<ONSET+60),.5,1.)
        q = 1.2*(plant-shell)
        plant, shell = (plant+DT*(current**2*r-q)/18,
                        shell+DT*(q-g*(shell-ta))/48)
        sense += DT*(plant-sense)/4
        measured = sense+noise[:,t,None]
        if active:
            measured = np.where((scene==4)|(scene==5),ta,measured)
            # A fixed reading near nominal steady-state; independent of detector output.
            measured = np.where(scene==7,ta+9.,measured)
        missing = (scene==6)&active
        hot_s += DT*(plant>=HOT)
        peak=np.maximum(peak,plant)
        nominal += DT*(current**2*R-G*(nominal-ta))/C
        # Bound each step over a box of plausible nominal-model parameters.
        # Choose heat capacity by heat-flow sign. No plant parameters are read.
        qlo=current**2*.09-.52*(low-ta)
        qhi=current**2*.11-.32*(high-ta)
        low += DT*qlo/np.where(qlo>=0,60.,39.)
        high += DT*qhi/np.where(qhi>=0,39.,60.)
        assert np.all((low<=nominal+1e-8)&(nominal<=high+1e-8))
        lo = nominal-EPS
        hi = nominal+EPS
        lo[:,2]=low[:,2]-2.
        hi[:,2]=high[:,2]+2.
        sign=np.where(missing,0,np.where(measured<lo,-1,np.where(measured>hi,1,0)))
        streak=np.where(sign==0,0,np.where(sign*streak>0,streak+sign,sign))
        alarm=(~missing)&(measured>=HOT)
        alarm[:,1:3] |= abs(streak[:,1:3])>=N
        alarm |= missing & (t>=ONSET+TIMEOUT-1)
        alarm[:,3]=False
        stop=np.where((stop<0)&alarm,t+1,stop)
    rows=[]
    for j,seed in enumerate(seeds):
        s=int(scene[j,0])
        healthy=s<3 and not hot_s[j,3]
        for i,name in enumerate(POLICIES):
            event=int(stop[j,i])
            rows.append(dict(scenario=SCENES[s],seed=int(seed),policy=name,
                reference_peak_c=round(float(peak[j,3]),3),reference_hot_s=float(hot_s[j,3]),
                hot_s=float(hot_s[j,i]),stop_s=event if event>0 else None,
                post_fault_stop=int(event>ONSET) if s>=3 else None,
                latency_s=event-ONSET if event>ONSET and s>=3 else None,
                healthy=int(healthy),false_stop=int(event>0) if healthy else None,
                downtime_pct=round(100*float(lost[j,i])/STEPS,3) if healthy else None))
    return rows

def export(tag,rows):
    path=Path(__file__).parent
    with (path/(tag+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    out=[]
    for name in SCENES:
        sets=[[r for r in rows if r['scenario']==name and r['policy']==p] for p in POLICIES]
        assert len({tuple(r['seed'] for r in group) for group in sets})==1
        for group in sets:
            def count(key):
                vals=[r[key] for r in group if r[key]!=None]
                return f'{sum(vals)}/{len(vals)}' if vals else '—'
            delta=[x['hot_s']-y['hot_s'] for x,y in zip(sets[0],group)]
            q1,m,q3=np.percentile(delta,[25,50,75])
            med=np.median([r['hot_s'] for r in group])
            out.append([name,group[0]['policy'],count('post_fault_stop'),count('false_stop'),
                        f'{med:g}',f'{m:g} [{q1:g}, {q3:g}]'])
    return out

if __name__=='__main__':
    report="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>ThermoGuard | Evidence lab</title><style>body{font:16px/1.5 system-ui;color:#182b40;background:#f6f9fb;margin:4% auto;width:92%;max-width:1100px}h1{font-size:32px;letter-spacing:-1px}small{color:#146353;font-weight:700;letter-spacing:2px}table{width:100%;border-collapse:collapse;background:white;font-size:14px;font-variant-numeric:tabular-nums}td,th{padding:8px;text-align:left}th{background:#142b40;color:white}tr:nth-child(3n+2){border-top:2px solid #cad6de}tr:nth-child(3n+4){background:#e1f4ef}div{overflow:auto}p{max-width:85ch}</style>
<small>THERMOGUARD / SIMULATION ONLY</small><h1>When does a wider thermal envelope help?</h1>
<p>All policies share demand, noise and faults. C uses a range of plausible temperatures. Wider limits can miss faults. Compare unwanted stops with heat exposure before choosing a policy.</p>
<p>Stops after fault onset are operational responses, not verified diagnoses. False stops use healthy trials only. Heat = median seconds at or above the synthetic limit. Positive paired savings mean less heat exposure than A. Brackets show the middle 50% of paired differences.</p>"""
    for tag,k,stress in [('core',10,False),('stress',100,True)]:
        rows=run(k,stress)
        report+=f'<h2>{tag.title()} · {8*k} paired scenarios</h2><div><table><tr>'+''.join('<th>'+s+'</th>' for s in ['Scenario','Policy','Post-fault stops','False stops','Heat (s)','Savings vs A (s)'])+'</tr>'
        for line in export(tag,rows):
            report+='<tr>'+''.join('<td>'+escape(x)+'</td>' for x in line)+'</tr>'
        report+='</table></div>'
    report+='<p>One connector. Synthetic values only. No real safety thresholds, authentication, manual recovery or field validation. See README for definitions.</p>'
    Path(__file__).with_name('report.html').write_text(report,encoding='utf8')
