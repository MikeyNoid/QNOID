import collections as c, hashlib as h, json, math, pathlib, statistics, sys, zipfile
P=pathlib.Path(sys.argv[1])
D=lambda b:h.sha256(b).hexdigest()
assert D(P.read_bytes())=='1376e8c8a855268e43618545fab847bbba52657153e49bddde247ae178530b10'
Z=zipfile.ZipFile(P); assert Z.testzip() is None
names=Z.namelist(); assert len(names)==len(set(names))
J=lambda n:json.loads(Z.read(n))
H=lambda n:D(Z.read(n))
manifest={}
for ln in Z.read('SHA256SUMS.txt').decode().splitlines():
    sha,name=ln.split('  ',1); assert name not in manifest; manifest[name]=sha
assert set(manifest)==set(names)-{'SHA256SUMS.txt'} and all(H(n)==sha for n,sha in manifest.items())
assert H('run_native_synthesis.py')== '552b3be5a03d6ca906d8045eadb48bd524a76fbf83daea76f314d6c3531f35ff'
def eq(a,b):
    if isinstance(a,dict): return isinstance(b,dict) and a.keys()==b.keys() and all(eq(v,b[k]) for k,v in a.items())
    if isinstance(a,list): return isinstance(b,list) and len(a)==len(b) and all(eq(x,y) for x,y in zip(a,b))
    if isinstance(a,(int,float)):return isinstance(b,(int,float)) and math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-11)
    return a==b
def wilson(k,n,z=1.95996398454):
    p=k/n;denom=1+z*z/n;centre=(p+z*z/(2*n))/denom
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/denom
    return [max(0,centre-half),min(1,centre+half)]
def decode(raw,expected):
    assert len(expected)==12 and expected[0]=='0' and all(len(s)==12 and set(s)<={'0','1'} for s in raw)
    return [int(s,2)^int(expected,2) for s in raw]
def metrics(d):
    n=len(d);j=d.count(0);l=sum((x&2047)==0 for x in d);r=sum(x<2048 for x in d)
    per=[sum((x>>i)&1 for x in d) for i in range(12)]
    return dict(shots=n,joint_return=j,logical_return=l,routing_wire_zero=r,joint_fraction=j/n,logical_fraction=l/n,routing_wire_zero_fraction=r/n,
      joint_wilson_95_descriptive=wilson(j,n),logical_wilson_95_descriptive=wilson(l,n),routing_wire_wilson_95_descriptive=wilson(r,n),per_wire_errors=per,per_wire_error_fractions=[x/n for x in per],mean_hamming_distance=sum(per)/n,hamming_histogram=dict(c.Counter(str(x.bit_count()) for x in d)))
def contrast(a,b,z):
    p,q=a['joint_fraction'],b['joint_fraction'];lo,hi=wilson(a['joint_return'],a['shots'],z);ll,hh=wilson(b['joint_return'],b['shots'],z)
    return dict(difference_pp=100*(q-p),descriptive_interval_pp=[100*(q-p-math.hypot(q-ll,hi-p)),100*(q-p+math.hypot(hh-q,p-lo))],logical_difference_pp=100*(b['logical_fraction']-a['logical_fraction']))
S=J('SUMMARY.json'); A=J('AUTHORIZATION.json'); B=J('SYNTHESIS_REPORT.json'); assert A['runner_sha256']==H('run_native_synthesis.py')
assert A['ceiling_ru']==3 and A['prior_usage_ru']==.108153
assert J('BLOCK_FAILURES.json')==[]
assert J('ORIGINAL_VALIDATION.json')['status']=='PASS'
for arm in ['cz_kak','fractional_kak']:
    b=B[arm]; assert b['eligible'] and not b['duplicate'] and b['validation']['status']=='PASS'
    assert b['choices']==[min(r['ranks'],key=lambda a:(r['ranks'][a],a!='original',a)) for r in b['block_records']]
    assert len(b['choices'])==30
    m=b['metrics'];o=B['original']['metrics'];assert m['native_entanglers']<o['native_entanglers'] and m['depth']<=o['depth'] and m['total_error_proxy']<=o['total_error_proxy'] and m['max_two_qubit_error']<=.015
    assert sum(r['ranks'][r['selected']][0] for r in b['block_records'])==m['native_entanglers']
    assert math.isclose(sum(r['ranks'][r['selected']][1] for r in b['block_records']),m['total_error_proxy'],rel_tol=1e-10)
def resource_check(m,cal,place):
    assert sum(m['gate_counts'].get(s,0) for s in ['cz','rzz'])==m['native_entanglers']==sum(x['uses'] for x in m['native_edge_uses'])
    t={(x['gate'],tuple(sorted(x['qargs']))):x['error'] for x in cal['operations']}
    err=sum(t[x['gate'],tuple(x['edge'])]*x['uses'] for x in m['native_edge_uses'])
    assert math.isclose(err,m['two_qubit_error_proxy'],rel_tol=1e-10)
    assert math.isclose(m['one_qubit_error_proxy']+err,m['total_error_proxy'],rel_tol=1e-10)
    assert math.isclose(max(t[x['gate'],tuple(x['edge'])] for x in m['native_edge_uses']),m['max_two_qubit_error'],rel_tol=1e-10)
    assert m['readout_errors']==[t['measure',(p,)] for p in place]
pooled=c.defaultdict(list); stages={}; used=[]; rows_total=0; calhashes=set()
for idx,st in enumerate(['screen','confirm1','confirm2']):
    pre=st+'/';p=J(pre+'PLAN.json');r=J(pre+'RESULTS.json');i=J(pre+'INTENT.json');job=J(pre+'JOB.json')
    assert p['authorization_sha256']==i['authorization_sha256']==H('AUTHORIZATION.json')
    assert p['runner_sha256']==H('run_native_synthesis.py')
    assert i['plan_sha256']==r['plan_sha256']==H(pre+'PLAN.json')
    assert job['intent_sha256']==H(pre+'INTENT.json')
    assert r['job_sha256']==H(pre+'JOB.json') and r['job_id']==job['id']
    assert all(H(pre+k)==v for k,v in p['files'].items())
    assert p['stage']==r['stage']==st and p['rep']==idx and p['shots']==500 and p['used_ru_before']==used
    assert p['max_execution_time_s']==45
    assert p['placement']==[125,126,127,137,147,146,144,143,136,123,124,145]
    cal=J(pre+'CALIBRATION.json');assert cal['missing']==[];calhashes.add(H(pre+'CALIBRATION.json'))
    for arm,m in p['metrics'].items():
        resource_check(m,cal,p['placement'])
        assert all(eq(m[k],B[arm]['metrics'][k]) for k in ['depth','gate_counts','native_entanglers','native_edge_uses','total_error_proxy'])
    arms=p['arms']+['spam_reference'];acc=c.defaultdict(list); inputs=c.defaultdict(set)
    assert len(r['records'])==len(p['rows'])
    for n,(rec,row) in enumerate(zip(r['records'],p['rows'])):
        assert all(rec[k]==v for k,v in row.items()) and row['index']==n and row['expected']==format(row['input'],'012b')
        assert row['input'] not in inputs[row['arm']];inputs[row['arm']].add(row['input'])
        raw=rec['raw_bitstrings'];assert len(raw)==500 and c.Counter(raw)==rec['counts']
        d=decode(raw,row['expected']); assert eq(metrics(d),rec['metrics'])
        acc[row['arm']].extend(d);pooled[row['arm']].extend(d);rows_total+=1
    assert set(acc)==set(arms) and all(v=={0,240,682,819,1228,1365,1807,2047} for v in inputs.values())
    ts={a:metrics(d) for a,d in acc.items()}; assert eq(ts,r['totals'])
    assert p['total']==r['total']==sum(len(d) for d in acc.values())
    z=statistics.NormalDist().inv_cdf(1-.05/4) if idx==0 else 1.95996398454
    assert eq(z,r['confidence_z'])
    ctr={a:contrast(ts['original'],ts[a],z) for a in p['arms'] if a!='original'};assert eq(ctr,r['contrasts'])
    assert ctr['fractional_kak']['difference_pp']>=5 and ctr['fractional_kak']['descriptive_interval_pp'][0]>0
    assert ctr['fractional_kak']['logical_difference_pp']>0
    assert eq(S['completed_stages'][idx],dict(stage=st,job_id=job['id'],usage_ru=r['usage_ru'],contrasts=ctr))
    used.append(r['usage_ru']);stages[st]=dict(job_id=job['id'],totals=ts,contrasts=ctr,usage_ru=r['usage_ru'])
assert len({s['job_id'] for s in stages.values()})==3 and len(calhashes)==1
assert eq(used,S['new_reported_ru']) and eq(sum(used)+A['prior_usage_ru'],S['total_confirmed_reported_ru']) and sum(used)+A['prior_usage_ru']<=3
assert sum(map(len,pooled.values()))==40000 and rows_total==80
for name,b in B.items():resource_check(b['metrics'],J('SEARCH_CALIBRATION.json'),p['placement'])
out=dict(archive_sha256=D(P.read_bytes()),manifest_files=len(manifest),pubs=rows_total,shots=sum(map(len,pooled.values())),stages=stages,pooled={a:metrics(d) for a,d in pooled.items()},resources={a:v['metrics'] for a,v in B.items()},block_choices={a:dict(c.Counter(v['choices'])) for a,v in B.items()},reported_ru=sum(used)+A['prior_usage_ru'],new_ru=sum(used),calibration_sha256=next(iter(calhashes)),status='PASS')
pathlib.Path('native_synthesis_audit/AUDIT_RESULTS.json').write_text(json.dumps(out,indent=2)+'\n')
print('AUDIT PASS:',len(manifest),'files,', rows_total,'PUBs,',sum(map(len,pooled.values())),'shots')
for a,v in out['pooled'].items(): print(a,{k:v[k] for k in ['shots','joint_return','logical_return','routing_wire_zero','mean_hamming_distance']})
for a,m in out['resources'].items(): print(a,{k:m[k] for k in ['depth','native_entanglers','gate_counts','total_error_proxy','duration_s_proxy','max_two_qubit_error']})
print('reported RU',out['reported_ru'],'remaining',3-out['reported_ru'])
