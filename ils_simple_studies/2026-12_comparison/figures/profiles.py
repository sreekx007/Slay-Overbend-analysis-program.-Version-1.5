"""Dump the passage envelope of strain and moment along the pipeline, both
sides of a comparison pair, for the figures. Uses the driver's own pieces."""
import sys, json, math, warnings
REPO='/home/user/Slay-Overbend-analysis-program.-Version-1.5'
for p in (REPO+'/rebuild', REPO, REPO+'/tools'): sys.path.insert(0,p)
import compare_ils_simple as C
import slide, study_simple as ss
from slay.report import passage as rp, regions as rg
from slay.study import sweep
D=C.D
def env(positions, problems, scene, L_comp, centre_x, half):
    kept=[p for p,q in zip(positions,problems) if q is not None and p.converged
          and not (ss._equil_resid(q,p.result,scene) > C.EQUIL_TOL)]
    prob0=next(q for q in problems if q is not None)
    ends=rg._ends(prob0); zs,_=rp.zone(scene); sc=sweep.start_centre(scene,L_comp)
    E,M={},{}
    for pos in kept:
        for (i,_s,e) in pos.result.strains:
            if i in ends and ends[i][1]+pos.shift<zs: E[i]=max(E.get(i,0),abs(e))
        for (i,_s,m) in pos.result.moments:
            if i in ends and ends[i][1]+pos.shift<zs: M[i]=max(M.get(i,0),abs(m))
    x=lambda i:((sc-0.5*sum(ends[i]))-centre_x)/D
    return dict(strain=sorted((x(i),100*v) for i,v in E.items()),
                moment=sorted((x(i),v/1e3) for i,v in M.items()), half=half/D)
cid=sys.argv[1]; c=C.load_cases()[cid]
with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    ils=C.build_actual(c); sm,eq=C.reduce(c,ils); half=0.5*eq['L_body_m']
    sc,L,_r,_j,probs,pos,_d=slide.passage(arch_id='none',ils=ils,R=float(c['R_m']),spacing=9.0,
        tension_mt=float(c['tension_mt']),step=D,verbose=False,emit_unenforced_conn_types=frozenset({'S'}))
    a=env(pos,probs,sc,L,0.0,half)
    r=ss._sweep(sm,R=float(c['R_m']),spacing=9.0,tension_mt=float(c['tension_mt']),step_OD=1.0,mesh_OD=2.0,OD=D,equil_tol=math.inf)
    p2=r['positions']; s=env(p2,[q.problem for q in p2],r['scene'],sm.extent[1]-sm.extent[0],sm.centre_x,half)
json.dump(dict(case=cid,family=c['family'],R=c['R_m'],T=c['tension_mt'],eq=eq,actual=a,simple=s),
          open(f'/tmp/claude-0/s/513509369360/scratchpad/fig/prof_{cid}.json','w'))
print(cid,'done')
