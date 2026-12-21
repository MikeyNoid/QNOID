"""QNOID SmartSelect v0.2.2: controlled two-basis pilot. Preview by default."""
import argparse, hashlib, json, random
from datetime import datetime, timezone
from getpass import getpass
from pathlib import Path
from math import isfinite
from importlib.metadata import version
from scipy.stats import binomtest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit.transpiler import generate_preset_pass_manager


def utc():
    return datetime.now(timezone.utc).isoformat()


def circuit(basis):
    q = QuantumCircuit(2)
    q.h(0); q.cx(0, 1)
    if basis == 'X':
        q.h(0); q.h(1)
    return q


def metrics(counts):
    if set(counts) - {'00','01','10','11'}:
        raise ValueError('Unexpected measurement keys')
    n = sum(counts.values())
    k = counts.get('00',0) + counts.get('11',0)
    # 97.5% marginal intervals give >=95% joint coverage for two bases.
    ci = binomtest(k,n).proportion_ci(confidence_level=.975, method='exact')
    return {'shots':n,'matching_rate':k/n,'correlation':2*k/n-1,
            'correlation_interval':[float(2*ci.low-1),float(2*ci.high-1)]}


def self_test():
    for b in ('X','Z'):
        p = Statevector.from_instruction(circuit(b)).probabilities_dict()
        assert abs(p.get('00',0)-.5)<1e-9 and abs(p.get('11',0)-.5)<1e-9
        print('PASS ideal',b,'circuit')
    assert metrics({'00':500,'11':500})['correlation']==1
    assert metrics({'01':500,'10':500})['correlation']==-1
    assert metrics({'00':500,'01':500})['correlation']==0
    print('PASS correlation calculations (3 cases)')
    print('Self-test complete: 5 checks; no hardware used.')


def save(path, record):
    data=(json.dumps(record,indent=2,sort_keys=True)+'\n').encode('utf-8')
    with path.open('xb') as f: f.write(data)
    with path.with_suffix('.sha256').open('x',encoding='ascii') as f:
        f.write(hashlib.sha256(data).hexdigest()+'  '+path.name+'\n')
    print('Saved:',path.resolve())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--self-test',action='store_true')
    p.add_argument('--run',action='store_true')
    p.add_argument('--backend',default='ibm_fez')
    p.add_argument('--shots',type=int,default=1000)
    p.add_argument('--seed',type=int,default=5005)
    p.add_argument('--experiment', type=int, required=False)
    a=p.parse_args()
    if a.self_test: self_test(); return
    if a.experiment is None or not 1 <= a.experiment <= 999: p.error('--experiment must be 1..999')
    exp=f'{a.experiment:03d}'
    if not 1<=a.shots<=4096: p.error('shots must be 1..4096')
    from qiskit_ibm_runtime import QiskitRuntimeService
    from qiskit_ibm_runtime.executor_sampler import Sampler
    key=getpass('IBM API key (hidden): ').strip()
    if not key: p.error('API key required')
    service=QiskitRuntimeService(channel='ibm_quantum_platform',token=key,plans_preference=['open'],region='us-east')
    del key
    backend=service.backend(a.backend)
    target=backend.target
    calibration_utc=utc()
    def error(prop):
        e=getattr(prop,'error',None)
        return float(e) if e is not None and isfinite(e) and 0<=e<=1 else None
    readout={q[0]:error(v) for q,v in target['measure'].items() if q is not None and len(q)==1}
    rows=[]
    for q,v in target['cz'].items():
        if q is None or len(q)!=2 or q[0]==q[1]: continue
        e=error(v); x,y=(readout.get(i) for i in q)
        if None in (e,x,y): continue
        rows.append({'pair':list(q),'cz_error':e,'readout_errors':[x,y],'score':e+x+y})
    ranked={}
    for r in sorted(rows,key=lambda r:(r['score'],r['pair'])):
        ranked.setdefault(tuple(sorted(r['pair'])),r)
    ranks=list(ranked.values())
    def compile_circuit(basis,pair=None):
        q=circuit(basis); q.measure_all()
        kw={} if pair is None else {'initial_layout':pair}
        return generate_preset_pass_manager(backend=backend,optimization_level=1,seed_transpiler=7,**kw).run(q)
    default_z=compile_circuit('Z')
    default_pair=default_z.layout.final_index_layout()
    default_key=tuple(sorted(default_pair))
    if len(ranks)<4 or default_key not in ranked: raise RuntimeError('Insufficient calibrated distinct pairs or baseline not eligible')
    best,worst=ranks[0],ranks[-1]
    excluded={default_key,tuple(sorted(best['pair'])),tuple(sorted(worst['pair']))}
    if len(excluded)!=3: raise RuntimeError('Default overlaps best or worst; distinct-group pilot cannot proceed')
    rng=random.Random(a.seed)
    random_pair=rng.choice([r for r in ranks if tuple(sorted(r['pair'])) not in excluded])
    groups={'default':default_pair,'best':best['pair'],'random':random_pair['pair'],'worst':worst['pair']}
    entries=[]
    for group,pair in groups.items():
        for basis in ('Z','X'):
            c=default_z if group=='default' and basis=='Z' else compile_circuit(basis,pair)
            actual=c.layout.final_index_layout()
            if list(actual)!=list(pair): raise RuntimeError('Unexpected final layout')
            gates=[]
            for ins in c.data:
                if ins.operation.name=='barrier': continue
                qs=[c.find_bit(q).index for q in ins.qubits]
                if not set(qs).issubset(pair): raise RuntimeError('Operation outside selected pair')
                gates.append({'gate':ins.operation.name,'qubits':qs,'params':[str(x) for x in ins.operation.params]})
            entries.append(({'group':group,'basis':basis,'layout':actual,'gates':gates},c))
    rng.shuffle(entries)
    plan={'experiment':exp,'version':'0.2.2','backend':backend.name,'calibration_retrieved_utc':calibration_utc,'seed':a.seed,'shots_per_circuit':a.shots,'packages':{n:version(n) for n in ('qiskit','qiskit-ibm-runtime','scipy','numpy')},'eligible_calibrations':rows,'groups':{g:ranked[tuple(sorted(pair))] for g,pair in groups.items()},'submission_order':[r for r,c in entries], 'limitations':'Pilot; default Z layout fixed for X; best/worst by heuristic only; intervals assume independent shots and trusted local Pauli measurements; no independent quantum provenance.'}
    for g,r in plan['groups'].items(): print(g, r['pair'], 'score:',r['score'])
    print('Submission order:',[(r['group'],r['basis']) for r,c in entries])
    print('Circuits:',len(entries),'shots each:',a.shots)
    if not a.run: print('Preview only. No job submitted.'); return
    if input('Type RUN to submit hardware job: ').strip()!='RUN': return
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    save(Path('experiment_'+exp+'_plan_'+stamp+'.json'),plan)
    job=Sampler(mode=backend).run([c for r,c in entries],shots=a.shots)
    print('Job ID:',job.job_id(),flush=True)
    save(Path('experiment_'+exp+'_job_'+stamp+'.json'),{'job_id':job.job_id(),'plan':'experiment_'+exp+'_plan_'+stamp+'.json'})
    results=job.result()
    measurements={g:{} for g in groups}
    for i,(r,c) in enumerate(entries):
        data=results[i].data.meas; counts=data.get_counts()
        if sum(counts.values())!=a.shots: raise RuntimeError('Unexpected shot count')
        measurements[r['group']][r['basis']]={'counts':counts,'bitstrings':data.get_bitstrings(),**metrics(counts)}
    summary={}
    for g,m in measurements.items():
        s=sum(v['correlation'] for v in m.values()); low=sum(v['correlation_interval'][0] for v in m.values())
        summary[g]={'score':s,'lower_bound':low,'upper_bound':sum(v['correlation_interval'][1] for v in m.values()),'witness_positive':bool(low>1)}
        print(g,summary[g])
    save(Path('experiment_'+exp+'_results_'+stamp+'.json'),{'plan':plan,'job_id':job.job_id(),'recorded_utc':utc(),'measurements':measurements,'summary':summary})

if __name__=='__main__': main()


