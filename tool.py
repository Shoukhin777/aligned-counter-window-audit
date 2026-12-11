# Created and owned by Shoukhin.
"""Join counter measurements without inventing aligned observations."""
import argparse,json
MAX=2**63-1
def integer(x,lo=0,hi=MAX):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def audit(d):
    if not isinstance(d,dict):raise ValueError("object required")
    gap=integer(d.get("max_interval_seconds"),1)
    lanes=d.get("lanes")
    if not isinstance(lanes,list) or not 1<=len(lanes)<=1000:raise ValueError("invalid lanes")
    tables={};total_samples=0
    for lane in lanes:
        if not isinstance(lane,dict):raise ValueError("invalid lane")
        name=lane.get("id");samples=lane.get("samples")
        if not isinstance(name,str) or not name.strip() or len(name)>128 or name in tables:raise ValueError("invalid lane ID")
        if not isinstance(samples,list) or not 2<=len(samples)<=100000:raise ValueError("invalid samples")
        total_samples+=len(samples)
        if total_samples>200000:raise ValueError("too many samples")
        prev=None;windows={}
        for s in samples:
            if not isinstance(s,dict):raise ValueError("invalid sample")
            t,n=integer(s.get("at")),integer(s.get("bytes"))
            if prev is not None:
                a,b=prev
                if t<=a:raise ValueError("timestamps must increase")
                windows[a,t]=None if n<b else n-b
            prev=(t,n)
        tables[name]=windows
    keys=set.intersection(*(set(t) for t in tables.values()))
    union=set.union(*(set(t) for t in tables.values()))
    rows=[];excluded=[]
    for a,b in sorted(keys):
        values={name:tables[name][a,b] for name in sorted(tables)}
        reason="interval_too_long" if b-a>gap else "counter_decreased" if None in values.values() else None
        if reason:excluded.append({"start":a,"end":b,"reason":reason});continue
        n=sum(values.values())
        rows.append({"start":a,"end":b,"lane_bytes":values,"total_bytes":n,"bits_per_second":n*8//(b-a)})
    return {"lane_count":len(tables),"matched_windows":len(keys),"unmatched_windows":len(union-keys),
            "accepted_windows":len(rows),"excluded":excluded,"windows":rows}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as f:r=audit(json.load(f))
        print(json.dumps(r,indent=2))
    except (OSError,ValueError):p.error("invalid counter inventory")
if __name__=="__main__":main()
