import sys, os, time, json, gzip, os, math
import cert_flags, marshall_ext, soplex_cert, soplex_logged
mode, outdir = sys.argv[1], sys.argv[2]
for arg in sys.argv[3:]:
    r, L = map(int, arg.split(','))
    smx = marshall_ext.extend(cert_flags.flag_system(mode, r, L, with_bounds=True))
    lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]
    t = time.time(); st, y = soplex_logged.farkas(smx, lo, hi, f'{os.path.basename(__file__)[:-3]}_{mode.split(":")[1]}_{r}_{L}', tl=30000, extra=os.environ.get('SPX', '').split())
    if st != 'cert': print(json.dumps({'mode': mode, 'r': r, 'L': L, 'status': st if st != 'fail' else 'fail', 'sec': round(time.time() - t)}), flush=True); continue
    D = 1
    for v in y.values(): D = D*v.denominator//math.gcd(D, v.denominator)
    yi = {i: int(v*D) for i, v in y.items() if v}; g = 0
    for v in yi.values(): g = math.gcd(g, v)
    yi = {i: v//g for i, v in yi.items()}
    nM = sum(1 for i in yi if smx['rows'][i][3].startswith('M3_'))
    json.dump({'type': 'M', 'mode': mode, 'r': r, 'L': L, 'with_bounds': True, 'marshall_pairs': {str(x): p for x, p in smx['marshall_pairs'].items()},
               'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): smx['rows'][i][3] for i in sorted(yi)}},
              gzip.open(f'{outdir}/marshall_{r}_{L}.json.gz', 'wt'))
    print(json.dumps({'mode': mode, 'r': r, 'L': L, 'status': 'cert', 'rows': len(yi), 'marshall_rows_used': nM, 'bits': max(abs(v).bit_length() for v in yi.values()), 'sec': round(time.time() - t)}), flush=True)
