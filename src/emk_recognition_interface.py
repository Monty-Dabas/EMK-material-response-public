"""Purpose-specific typed reading of the existing normalized response audit."""
import argparse
from fractions import Fraction as F
import json

if __package__:
    from .emk_signed_response_audit import interval,audit
    from .rkf_representation import load_representation
else:
    from emk_signed_response_audit import interval,audit
    from rkf_representation import load_representation

NAMES=("qq","qe","eq","ee")


def recognize(readings,purpose,*,rkf_checkout):
    """Plan missing real readings; apply the existing audit only when supplied."""
    if purpose not in ("signed-gap","screening") or not set(readings)<=set(NAMES):
        raise ValueError("unknown purpose or readout")
    bounds={k:interval(v) for k,v in readings.items()}
    revision,rep=load_representation(rkf_checkout)
    from applications.recognition_unified import purpose_network as pn
    unit="normalized_onsager_coefficient"
    axes=tuple(rep.Axis(k,unit) for k in NAMES)
    carrier=rep.Schema("declared-onsager-readouts",axes)
    I=tuple(tuple(int(i==j) for j in range(4)) for i in range(4))
    facts={k:rep.make_view(carrier,k,(axes[i],),(I[i],)) for i,k in enumerate(NAMES)}
    req=((0,1,-1,0),) if purpose=="signed-gap" else (
        I[0],I[3],(0,1,-1,0),(0,F(1,2),F(1,2),0))
    target=rep.make_view(carrier,purpose,tuple(rep.Axis(str(i),unit) for i in range(len(req))),req)
    network=pn.Network(facts,tuple(pn.Recipe(k,(),(k,),1,"read") for k in NAMES))
    plan=network.plan(pn.compile_purpose(target),tuple(bounds))
    result={"engine_revision":revision,"purpose":purpose,"supplied":sorted(bounds),
            "requested_observations":list(plan.order),"evidence_class":"DECLARED_NORMALIZED_BOX"}
    if plan.status!="PASS":
        result["status"]="WITHHOLD"
        return result
    if plan.order:
        result["status"]="REQUEST_EVIDENCE"
        return result
    # Do not assign a value to absent diagonal coefficients in a sign-only query.
    cross=rep.Schema("cross-coefficients",tuple(rep.Axis(k,unit) for k in ("qe","eq")))
    view=rep.make_view(cross,"signed-and-symmetric",(
        rep.Axis("signed_gap",unit),rep.Axis("symmetric_cross",unit)),((1,-1),(F(1,2),F(1,2))))
    gap,sym=rep.box_read(view,(bounds["qe"],bounds["eq"]))
    orientation="POSITIVE" if gap[0]>0 else "NEGATIVE" if gap[1]<0 else "UNRESOLVED"
    result.update(status="READOUT",signed_gap_range=gap,
                  symmetric_offdiagonal_range=sym,orientation=orientation)
    if purpose=="screening":
        conventional=audit(*(readings[k] for k in NAMES))
        if (gap!=conventional["signed_gap_range"] or sym!=conventional["symmetric_offdiagonal_range"]
                or orientation!=conventional["orientation"]):
            raise RuntimeError("shared engine and original audit disagree")
        result["audit"]=conventional
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rkf-checkout",required=True)
    p.add_argument("--purpose",required=True,choices=("signed-gap","screening"))
    for k in NAMES:p.add_argument("--"+k,nargs=2,metavar=("CENTER","ERROR"))
    a=p.parse_args()
    readings={k:getattr(a,k) for k in NAMES if getattr(a,k) is not None}
    print(json.dumps(recognize(readings,a.purpose,rkf_checkout=a.rkf_checkout),
                     default=str,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
