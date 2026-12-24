from collections import defaultdict
from .rules import CLOSED_STATUSES, evaluate_deal, deal_score
def build_dashboard(deals, today, cfg=None):
    active=[d for d in deals if d.get("status") not in CLOSED_STATUSES]
    risky, by_mgr = [], defaultdict(lambda: {"deals":0,"amount":0.0,"risky":0})
    for d in active:
        sig=evaluate_deal(d,today,cfg)
        m=by_mgr[d["manager"]]; m["deals"]+=1; m["amount"]+=d["amount"]
        if sig: m["risky"]+=1; risky.append((deal_score(sig),d,sig))
    risky.sort(key=lambda x:-x[0])
    total=sum(d["amount"] for d in active)
    return {"active":len(active),"pipeline":total,
            "avg":total/len(active) if active else 0,
            "risky_count":len(risky),
            "risky_amount":sum(d["amount"] for _,d,_ in risky),
            "top":risky[:10],"by_manager":dict(by_mgr)}
