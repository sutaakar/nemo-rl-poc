#!/usr/bin/env python3
"""Patch pyproject.toml files: strip [tool.uv*] sections, relax requires-python."""
import re, glob, sys

for pattern in sys.argv[1:]:
    for f in glob.glob(pattern, recursive=True):
        t = open(f).read()
        t2 = re.sub(r'\n\[{1,2}tool\.uv[^\n]*\].*?(?=\n\[(?!\[?tool\.uv)|\Z)', '', t, flags=re.DOTALL)
        t2 = re.sub(r'requires-python\s*=\s*"[^"]*"', 'requires-python = ">=3.12"', t2)
        if t2 != t:
            open(f, 'w').write(t2)
            print(f'patched: {f}')
