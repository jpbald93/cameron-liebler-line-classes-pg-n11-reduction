import sys, time, json
import psdcuts, bounds_ext, pi_embed, soplex_cert
mode = sys.argv[1]
for arg in sys.argv[2:]:
    r, L = map(int, arg.split(','))
    smx = pi_embed.extend(bounds_ext.extend(psdcuts.flag_system(mode, r, L)))
    lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]
    t = time.time(); st, y = soplex_cert.farkas(smx, lo, hi, tl=8000)
    print(json.dumps({'mode': mode, 'r': r, 'L': L, 'vars': len(smx['vars']), 'rows': len(smx['rows']), 'embed': {str(k): v for k, v in smx['pi_embed'].items()}, 'status': st, 'support': len(y) if y else None, 'sec': round(time.time() - t)}), flush=True)
