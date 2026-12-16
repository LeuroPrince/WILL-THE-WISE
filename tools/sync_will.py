#!/usr/bin/env python3
"""Pull-only Will text deployment. Python 3.9+. Review and keep a trusted copy outside the checkout for scheduling."""
import argparse, datetime, hashlib, json, os, re, subprocess, tempfile
from pathlib import Path

BEGIN, END = '<!-- BEGIN WILL THE WISE -->', '<!-- END WILL THE WISE -->'
NAMES = ('AGENTS.will.md', 'SKILL.md', 'will.md')
ORIGIN = 'https://github.com/LeuroPrince/WILL-THE-WISE.git'
KNOWN = {
 'AGENTS.will.md': {'928ff321dddf00d44d3eabdeb6a39cfaa791bdb98cda67073b4bcb4b6555e9ef', 'fd65529a8c784821527ae40b1e4742623f9fa57af999c905bbdb105bdd406b0d'},
 'SKILL.md': {'36a3d77db815bea8a29bda17477f258b4b4bc0d8d3672a36c97d3a05608c7967','969c5f2890c808a00bad3c8abadfa7505b768ecde9cc920830e6246e025a96ed'},
 'will.md': {'efa782bfa2e36e264054cc8a26f4f787d9f95ba60b5f880fe35c44342916345d','d319c4b63d0b986d7fe1618efbd06ad98fb294136f347008019e06f9908a460e'},
}

def norm(b):
    return (b.decode('utf-8-sig').replace('\r\n','\n').rstrip('\n')+'\n').encode('utf-8')
def digest(b): return hashlib.sha256(norm(b)).hexdigest()
def atomic(p, b):
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(b)
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def git(repo, *args): return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.STDOUT)
def block(text):
    if text.count(BEGIN)!=1 or text.count(END)!=1: raise ValueError('Missing or ambiguous Will markers')
    a, b = text.index(BEGIN), text.index(END)+len(END)
    if text.index(END)<a: raise ValueError('Reversed Will markers')
    return a,b

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--codex-home',type=Path,default=Path(os.environ.get('CODEX_HOME',str(Path.home()/'.codex'))))
    p.add_argument('--home',type=Path,default=Path.home())
    p.add_argument('--branch',default='main')
    p.add_argument('--remote',default=ORIGIN)
    p.add_argument('--no-fetch',action='store_true')
    p.add_argument('--dry-run',action='store_true')
    p.add_argument('--update-checkout',action='store_true')
    a=p.parse_args(); root=a.repo.resolve()
    actual=git(root,'remote','get-url','origin').decode().strip()
    if actual.casefold()!=a.remote.casefold(): raise ValueError('Origin mismatch')
    git(root,'check-ref-format','--branch',a.branch)
    if not a.no_fetch: git(root,'fetch','--no-tags','origin',a.branch)
    ref='refs/remotes/origin/'+a.branch
    commit=git(root,'rev-parse','--verify',ref+'^{commit}').decode().strip()
    payload={n:norm(git(root,'show',commit+':'+n)) for n in NAMES}
    version=git(root,'show',commit+':VERSION').decode('utf-8').strip()
    if not re.fullmatch(r'\d+\.\d+\.\d+',version): raise ValueError('Unexpected VERSION format')
    if a.update_checkout:
        if git(root,'status','--porcelain','--untracked-files=all').strip(): raise ValueError('Dedicated checkout is not clean')
        if git(root,'symbolic-ref','--short','HEAD').decode().strip()!=a.branch: raise ValueError('Dedicated checkout is on a different branch')
        git(root,'merge-base','--is-ancestor','HEAD',commit)
    incoming=payload[NAMES[0]].decode(); start,end=block(incoming)
    if incoming[:start].strip() or incoming[end:].strip(): raise ValueError('Unexpected text outside global block')
    if not payload['SKILL.md'].startswith(b'---\n') or b'name: will-the-wise\n' not in payload['SKILL.md'] or not payload['will.md'].startswith(b'# Will the Wise\n'):
        raise ValueError('Unexpected payload format')
    codex=a.codex_home.resolve(); skill=a.home.resolve()/'.agents/skills/will-the-wise'
    state_path=codex/'will-sync-state.json'; state=json.loads(state_path.read_text()) if state_path.exists() else {}
    if state and (state.get('origin','').casefold()!=actual.casefold() or state.get('branch')!=a.branch): raise ValueError('Installed source differs; review manually')
    if state.get('commit') and state['commit']!=commit:
        git(root,'merge-base','--is-ancestor',state['commit'],commit)
    target=codex/'AGENTS.override.md' if (codex/'AGENTS.override.md').is_file() else codex/'AGENTS.md'
    existing=target.read_bytes() if target.exists() else b''; text=existing.decode('utf-8-sig')
    def allowed(n,b): return digest(b) in (KNOWN[n] | {digest(payload[n]), state.get('hashes',{}).get(n,'')})
    newblock=incoming[start:end]
    if BEGIN in text or END in text:
        i,j=block(text)
        if not allowed(NAMES[0],text[i:j].encode()): raise ValueError('Local global block customized: '+str(target))
        newtext=text[:i]+newblock.replace('\n','\r\n' if '\r\n' in text[i:j] else '\n')+text[j:]
    else:
        if re.search(r'will the wise|will-the-wise',text,re.I): raise ValueError('Unmarked Will instructions: '+str(target))
        sep='\r\n' if '\r\n' in text else '\n'
        newtext=text+(sep*2 if text and not text.endswith(sep*2) else '')+newblock.replace('\n',sep)+sep
    newglobal=(b'\xef\xbb\xbf' if existing.startswith(b'\xef\xbb\xbf') else b'')+newtext.encode()
    plans={target:newglobal}
    for n,dst in [('SKILL.md',skill/'SKILL.md'),('will.md',skill/'references/will.md')]:
        if dst.exists() and not allowed(n,dst.read_bytes()): raise ValueError('Local file customized: '+str(dst))
        plans[dst]=payload[n]
    for path in [*plans,state_path]:
        if path.is_symlink(): raise ValueError('Symlink target refused: '+str(path))
    old={path:path.read_bytes() if path.exists() else None for path in plans}
    changed={path:b for path,b in plans.items() if b!=old[path]}
    for path in changed: print('Update:',path)
    if a.dry_run: print('DRY RUN, no config writes; source commit:',commit); return
    if a.update_checkout:
        if git(root,'status','--porcelain','--untracked-files=all').strip(): raise ValueError('Concurrent checkout edits')
        git(root,'merge','--ff-only',commit)
        if git(root,'rev-parse','HEAD').decode().strip()!=commit: raise ValueError('Checkout readback failed')
    if changed:
        backup=codex/'will-backups'/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d-%H%M%S-%f')
        backup.mkdir(parents=True)
        manifest={}
        for i,path in enumerate(changed):
            name=f'{i}-{path.name}'; manifest[name]=str(path)
            if old[path] is not None: (backup/name).write_bytes(old[path])
        (backup/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
        print('Backup:',backup)
    applied=[]
    try:
        for path,b in changed.items():
            if (path.read_bytes() if path.exists() else None)!=old[path]: raise ValueError('Concurrent local edit: '+str(path))
            atomic(path,b); applied.append(path)
        for path,b in plans.items():
            if path.read_bytes()!=b: raise ValueError('Readback failed: '+str(path))
        atomic(state_path,(json.dumps({'origin':actual,'branch':a.branch,'commit':commit,'version':version,'hashes':{n:digest(payload[n]) for n in NAMES}},indent=2)+'\n').encode())
    except Exception:
        for path in reversed(applied):
            if path.read_bytes()!=changed[path]: continue
            if old[path] is None: path.unlink()
            else: atomic(path,old[path])
        raise
    print('Verified deployed version:',version,'commit:',commit)
    print('Start a new Codex session to load the updated configuration.')
if __name__=='__main__':
    try: main()
    except (OSError,ValueError,subprocess.CalledProcessError) as exc:
        raise SystemExit('Will sync stopped: '+str(exc))
