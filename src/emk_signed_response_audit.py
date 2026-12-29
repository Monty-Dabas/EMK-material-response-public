"""Exact screening-only check of declared normalized Onsager readouts."""
from fractions import Fraction as F
import json

def scalar(x):
    if type(x) not in (int,str): raise ValueError("use integer or rational/decimal text")
    return F(x)

def interval(pair):
    if type(pair) not in (tuple,list) or len(pair)!=2: raise ValueError("expected center and error")
    x,e=map(scalar,pair)
    if e<0: raise ValueError("negative error")
    return x-e,x+e

def audit(qq,qe,eq,ee):
    a,b,c,d=map(interval,(qq,qe,eq,ee))
    # L symmetric part has offdiagonal (Lqe+Leq)/2, skew difference Lqe-Leq.
    t=((b[0]+c[0])/2,(b[1]+c[1])/2)
    delta=(b[0]-c[1],b[1]-c[0])
    orientation="POSITIVE" if delta[0]>0 else "NEGATIVE" if delta[1]<0 else "UNRESOLVED"
    if a[0]<0 or d[0]<0:
        robust=False
    else:
        robust=a[0]*d[0]>=max(t[0]**2,t[1]**2)
    return {"signed_gap_range":delta,"absolute_gap_range":[0 if delta[0]<=0<=delta[1] else min(abs(x) for x in delta),max(abs(x) for x in delta)],
            "symmetric_offdiagonal_range":t,"robust_psd":robust,
            "orientation":orientation,"screening_decision":"SIGNED_RESPONSE_SUPPORTED_WITHIN_BOX" if robust and orientation!="UNRESOLVED" else "WITHHOLD_SIGNED_RESPONSE"}

def demo():
    exact=((2,0),(1,0),(-1,0),(2,0))
    swap=(exact[0],exact[2],exact[1],exact[3])
    return {"transpose_pair":[audit(*exact),audit(*swap)],
            "unresolved":audit((2,0),("1/10","1/5"),(0,"1/5"),(2,0)),
            "indefinite":audit((1,0),(3,0),(1,0),(1,0)),
            "bounded_passive":audit((2,"1/10"),(1,"1/10"),(-1,"1/10"),(2,"1/10"))}

def self_test():
    x=demo(); p,n=x["transpose_pair"]
    assert p["orientation"]=="POSITIVE" and n["orientation"]=="NEGATIVE"
    assert p["absolute_gap_range"]==n["absolute_gap_range"]
    assert p["symmetric_offdiagonal_range"]==n["symmetric_offdiagonal_range"]
    assert p["robust_psd"] and n["robust_psd"]
    assert x["unresolved"]["screening_decision"]=="WITHHOLD_SIGNED_RESPONSE"
    assert not x["indefinite"]["robust_psd"]
    assert x["bounded_passive"]["screening_decision"]=="SIGNED_RESPONSE_SUPPORTED_WITHIN_BOX"
    # Inspect the unchanged v1 proxy: opposite signed drives have same
    # generated Onsager response, so they do not validate direction.
    from emk_lambda_material_response_v1 import demo_materials,evaluate_material
    from dataclasses import replace
    for m in demo_materials():
        a=evaluate_material(m)
        b=evaluate_material(replace(m,electric_field=-m.electric_field,
                                    temperature_gradient=-m.temperature_gradient,strain=-m.strain))
        assert a.onsager_matrix==b.onsager_matrix
    from emk_lattice_onsager_v2 import demo_lattice_sites,evaluate_lattice
    sites=demo_lattice_sites()
    x=evaluate_lattice("forward",sites)
    y=evaluate_lattice("reverse",list(reversed(sites)))
    assert abs(x.lattice_directionality-y.lattice_directionality)<1e-14

if __name__=="__main__":
    import sys
    if "--self-test" in sys.argv:
        self_test()
        print("PASS: orientation, passivity, proxy reversal and lattice-order controls")
    else:
        print(json.dumps(demo(),default=str,sort_keys=True,indent=2))
