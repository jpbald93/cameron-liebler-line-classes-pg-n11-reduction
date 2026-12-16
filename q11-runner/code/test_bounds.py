import sys, time, json
import psdcuts, bounds_ext, soplex_cert
mode = sys.argv[1]
for arg in sys.argv[2:]:
    r, L = map(int, arg.split(','))
    smx = bounds_ext.extend(psdcuts.flag_system(mode, r, L))
    lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]
    t = time.time(); st, y = soplex_cert.farkas(smx, lo, hi, tl=5000)
    print(json.dumps({'mode': mode, 'r': r, 'L': L, 'bounds_rows': smx['bounds_rows'], 'status': st, 'support': len(y) if y else None, 'sec': round(time.time() - t)}), flush=True)
