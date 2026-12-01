"""Offline own-study replay audit; invoke with python -I and directory arguments."""
import sys,json,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import league_scan as ls

def main():
    rows=[]
    for directory in sys.argv[1:]:
        for p in sorted(Path(directory).glob('*.acmi')):
            try:
                d=ls.read(str(p),me_callsign='BlackMamba')
            except LookupError:
                continue
            if not d['result'] or d['result'][1]!='no_contact':continue
            r={'file':p.name,'result':d['result'],'passes':ls.metrics(d)['passes'],'sides':{}}
            for side in ('me','op'):
                bins=[]
                for lo,hi,angle in ((0,60,10),(60,180,20),(180,301,30)):
                    samples=[s for t,s in zip(d['t'],d[side]) if lo<=t<hi]
                    band=[s for s in samples if 500<=s['rng']<=3000]
                    bins.append({'interval':[lo,hi],'samples':len(samples),'nodes':collections.Counter(s['node'] for s in samples),
                                 'gun_range_samples':len(band),'legal_angle_samples':sum(s['ata']<angle for s in band),
                                 'min_ata_in_range':min((s['ata'] for s in band),default=None),
                                 'min_alt':min((s['z'] for s in samples),default=None),
                                 'range_nodes':collections.Counter(s['node'] for s in band)})
                r['sides'][side]=bins
            rows.append(r)
    Path('lab/results/stalemate_replay_audit.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
    for r in rows:
        print(r['file'], 'passes',len(r['passes']))
        for side,bins in r['sides'].items():
            print(side,json.dumps(bins))

if __name__=='__main__':main()
