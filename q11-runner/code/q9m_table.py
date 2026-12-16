import json, gzip
import cert_flags, marshall_ext, mod3_ext, degree_ext, cert_two
rows = []
for A, d in (('26+30+32+36', '../runs/q9/q9m_26+30+32+36'), ('26+30+32+37', '../runs/q9/q9m_26+30+32+37')):
    mode = f'pg3test:40+41+{A}'
    for kind, fn, r, L in [('M', 'marshall_5_325130', 5, 325130), ('T', 'two_5_336610', 5, 336610), ('M', 'marshall_5_347270', 5, 347270),
                           ('X', 'mod3_5_335790', 5, 335790), ('X', 'mod3_6_268632', 6, 268632)]:
        try: c = json.load(gzip.open(f'{d}/{fn}.json.gz', 'rt'))
        except OSError: continue
        smx = cert_flags.flag_system(mode, r, L, with_bounds=True)
        if kind == 'M': smx = marshall_ext.extend(smx)
        elif kind == 'X': smx = degree_ext.extend(mod3_ext.extend(smx), mode)
        else: smx = cert_two.two_system(mode, r, L, -1, 2) if r == 5 else None
        extra = sorted(set(l for l in c['labels'].values() if l.startswith(('M3', 'D_', 'two'))))
        bits = max(abs(int(v)).bit_length() for v in c['y'].values())
        rows.append(dict(A=A, r=r, L=L, kind=kind, unknowns=len(smx['vars']), equations=len(smx['rows']), support=len(c['y']), bits=bits, extra=extra))
        print(json.dumps(rows[-1]), flush=True)
json.dump(rows, open('../logs/q9m/q9m_table.json', 'w'), indent=1)
