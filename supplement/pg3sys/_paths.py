"""Put ../code (system.py, soplex_cert.py) and ../pg3 (pg3.py, data) on sys.path after this directory."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.normpath(os.path.join(HERE, '..', 'code'))
PG3 = os.path.normpath(os.path.join(HERE, '..', 'pg3'))
for p in (PG3, CODE):
    if p not in sys.path: sys.path.insert(1, p)
