import sys, os, time, json, gzip, math
import cert_flags, marshall_ext, mod3_ext, degree_ext, soplex_cert, soplex_logged
mode, outdir, use_m = sys.argv[1], sys.argv[2], sys.argv[3] == 'M'
for arg in sys.argv[4:]:
    r, L = map(int, arg.split(','))
    smx = cert_flags.flag_system(mode, r, L, with_bounds=True)
    if use_m: smx = mod3_ext.extend(smx)
    smx = degree_ext.extend(smx, mode)
    print('degree rows:', [rw[3] for rw in smx['rows'] if rw[3].startswith('D_')], flush=True)
    lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]
    t = time.time(); st, y = soplex_logged.farkas(smx, lo, hi, f'{os.path.basename(__file__)[:-3]}_{mode.split(":")[1]}_{r}_{L}', tl=30000, extra=os.environ.get('SPX', '').split())
    if st != 'cert': print(json.dumps({'mode': mode, 'r': r, 'L': L, 'marshall': use_m, 'status': st, 'sec': round(time.time() - t)}), flush=True); continue
    D = 1
    for v in y.values(): D = D*v.denominator//math.gcd(D, v.denominator)
    yi = {i: int(v*D) for i, v in y.items() if v}; g = 0
    for v in yi.values(): g = math.gcd(g, v)
    yi = {i: v//g for i, v in yi.items()}
    nM = sum(1 for i in yi if smx['rows'][i][3].startswith('M3')); nD = sum(1 for i in yi if smx['rows'][i][3].startswith('D_'))
    tag = 'mod3' if use_m else 'deg'
    json.dump({'type': tag, 'mode': mode, 'r': r, 'L': L, 'with_bounds': True, 'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): smx['rows'][i][3] for i in sorted(yi)}},
              gzip.open(f'{outdir}/{tag}_{r}_{L}.json.gz', 'wt'))
    print(json.dumps({'mode': mode, 'r': r, 'L': L, 'marshall': use_m, 'status': 'cert', 'rows': len(yi), 'marshall_rows_used': nM, 'degree_rows_used': nD, 'bits': max(abs(v).bit_length() for v in yi.values()), 'sec': round(time.time() - t)}), flush=True)
