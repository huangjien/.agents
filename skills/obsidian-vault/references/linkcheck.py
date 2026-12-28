#!/usr/bin/env python3
"""Vault link checker for the Obsidian vault.

Usage: python3 linkcheck.py [vault_or_subdir_path]

A wikilink/embed is alive when its target path or basename exists on disk
(any file type, not just .md). Dead wikilinks are listed; embeds pointing at
existing files are never counted as dead.
"""
import json, pathlib, re, sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
skip = {'.obsidian', '.trash', '.git'}
files = {str(p.relative_to(root)) for p in root.rglob('*')
         if p.is_file() and not (skip & set(p.parts))}
mds = [p for p in root.rglob('*.md')
       if not (skip & set(p.parts)) and 'Templates' not in p.parts]
bases = {p.stem for p in mds}
names = {pathlib.Path(f).name for f in files}
relpaths = {str(p.relative_to(root))[:-3] for p in mds}


def alive(t: str) -> bool:
    t = t.strip()
    if t in files or t in bases or t in relpaths:
        return True
    b = t.rsplit('/', 1)[-1]
    return b in names or b in bases


pat = re.compile(r'(!?)\[\[([^\[\]]+)\]\]')
total = dead = 0
deadlist = []
for p in mds:
    for m in pat.finditer(p.read_text(errors='ignore')):
        total += 1
        t = m.group(2).split('|')[0].split('#')[0].strip()
        if not alive(t):
            dead += 1
            deadlist.append(f"{p.relative_to(root)}: {m.group(0)[:60]}")
print(json.dumps({"md_files": len(mds), "links": total, "dead": dead}))
if deadlist:
    print('\n'.join(deadlist[:30]))
