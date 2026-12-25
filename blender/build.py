"""python build.py <set> [ids...] [--res N] [--spp N] [--no-export]

Builds models from a set (squish, crispy, frost, glass, asmr) into build/raw/*.glb
and build/png/*.png, and writes one meta json per model.
"""
import sys, os, json, time, importlib, traceback, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import core
from core import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build')


def main():
    a = sys.argv[1:]
    opt = lambda k, d: (a.pop(a.index(k) + 1), a.remove(k))[0] if k in a else d
    res = int(opt('--res', 440)); spp = int(opt('--spp', 40)); shard = opt('--shard', '0/1')
    noexp = '--no-export' in a; skip = '--skip' in a
    a = [x for x in a if not x.startswith('--')]
    st = a[0]; ids = [int(x) for x in a[1:]]
    mod = importlib.import_module(st)
    items = mod.ITEMS
    k, n = map(int, shard.split('/'))
    os.makedirs(OUT + '/raw', exist_ok=True); os.makedirs(OUT + '/png', exist_ok=True); os.makedirs(OUT + '/meta', exist_ok=True)
    reset()
    for i, it in enumerate(items, 1):
        if ids and i not in ids:
            continue
        if i % n != k:
            continue
        key = f'{st}-{i:03d}'
        if skip and os.path.exists(f'{OUT}/meta/{key}.json'):
            continue
        t = time.time()
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                clear_model()
                info = mod.build(i, it, key, OUT, res, spp, noexp)
            json.dump(info, open(f'{OUT}/meta/{key}.json', 'w'), ensure_ascii=False)
            print(f"{key} {info['name']} v={info['verts']} {time.time() - t:.1f}s", flush=True)
        except Exception:
            print('FAIL', key, it[0] if isinstance(it, (tuple, list)) else it, flush=True)
            traceback.print_exc()


if __name__ == '__main__':
    main()
