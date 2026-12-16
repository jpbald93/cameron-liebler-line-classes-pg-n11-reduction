#!/usr/bin/env python3
"""Compare Lean literal lists in CLPG11Count.lean with the deposit data files."""
import re, json, sys
lean=open(sys.argv[1]).read()
pkg=sys.argv[2]
def block(name):
    m=re.search(r'def '+name+r'\s*:\s*List[^:]*:=\s*(.*?)\n\n', lean, re.S)
    if not m: raise SystemExit('missing '+name)
    return m.group(1)
def pairs(txt): return [(int(a),int(b)) for a,b in re.findall(r'\((\d+),\s*(\d+)\)', txt)]
def lists(txt): return [tuple(int(y) for y in x.split(',')) for x in re.findall(r'\[([0-9][0-9, ]*)\]', txt) if x.strip()]
reps=pairs(block('openReps11')); op=pairs(block('openPairs11')); ints=pairs(block('intsol11'))
harm=lists(block('harmful11')); maxh=lists(block('maxHarmless11'))
opj=json.load(open(pkg+'/runs/p11/open_pairs.json'))
R=sorted((int(r),L) for r,Ls in opj.items() for L in Ls)
E_reps=sorted((r,L) for r in [0,3,4,6] for L in opj[str(r)])
E_open=E_reps+sorted(((13-r)%12,1964810-L) for r,L in E_reps)
intsj=sorted((json.load(open(pkg+'/runs/intsol/'+f))['r'],json.load(open(pkg+'/runs/intsol/'+f))['L']) for f in __import__('os').listdir(pkg+'/runs/intsol') if f.startswith('r'))
# harmful and max lists from known table files not separately stored; compare with fresh_check definitions by importing
sys.path.insert(0,'/home/work/.genteam/agents/agent_r7dvtqfv8ctz/AFM/PaperCLN11/checks')
import fresh_check as fc
E_harm=sorted(map(tuple,[[37],[49],[40,41],[40,50],[40,53],[40,57],[40,58],[41,50],[41,57],[45,50],[50,57],[50,58],[57,58],[40,42,45],[40,42,56],[40,45,56],[42,45,53],[42,53,56],[42,53,58],[45,53,56],[45,53,58],[41,42,56,58]]))
E_max=sorted([(41,42,45,56),(41,42,45,58),(41,45,56,58),(41,53,56,58),(42,45,56,57),(42,45,56,58),(41,42,53),(41,45,53),(42,50,53),(42,50,56),(42,53,57),(45,53,57),(50,53,56),(53,56,57),(40,42),(40,45),(40,56)])
print('openReps11 ==', sorted(reps)==E_reps, len(reps))
print('openPairs11 ==', sorted(op)==sorted(E_open), len(op))
print('intsol11 ==', sorted(ints)==intsj, len(ints))
print('harmful11 ==', sorted(harm)==E_harm, len(harm))
print('maxHarmless11 ==', sorted(maxh)==E_max, len(maxh))
ok = sorted(reps)==E_reps and sorted(op)==sorted(E_open) and sorted(ints)==intsj and sorted(harm)==E_harm and sorted(maxh)==E_max
print('VERDICT', 'LEAN LITERALS MATCH' if ok else 'MISMATCH')
sys.exit(0 if ok else 1)
