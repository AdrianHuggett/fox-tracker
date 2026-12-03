"""Keeps the Content-Security-Policy of the iframe pages in step with their inline script.

Each page (layout, foundry, canyon, events) carries one inline <script> and no inline event handlers, so its policy
allows exactly that script by hash and nothing else: injected markup (an onerror=, an <img>, a <script>) cannot run.
Change a page's script and the hash changes: run `python tools/csp.py` to rewrite the hashes, or `--check` (used by
tools/smoke_test.py) to fail when one is stale.

    python tools/csp.py          # rewrite
    python tools/csp.py --check  # exit 1 when a hash is stale
"""
import base64, hashlib, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ['layout.html', 'foundry.html', 'canyon.html', 'events.html']
SCRIPT = re.compile(r'<script>(.*?)</script>', re.S)
META = re.compile(r'(<meta http-equiv="Content-Security-Policy" content="[^"]*?script-src [^"]*?)\'sha256-[A-Za-z0-9+/=]+\'')


def digest(text):
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode('utf-8')).digest()).decode() + "'"


def main(check):
    stale = []
    for name in PAGES:
        path = ROOT / name
        html = path.read_text(encoding='utf-8')
        scripts = SCRIPT.findall(html)
        if len(scripts) != 1:
            print(f'{name}: expected one inline script, found {len(scripts)}')
            stale.append(name)
            continue
        want = digest(scripts[0])
        if not META.search(html):
            print(f'{name}: no Content-Security-Policy meta with a script hash')
            stale.append(name)
            continue
        new = META.sub(lambda m: m.group(1) + want, html, count=1)
        if new != html:
            stale.append(name)
            print(f'{name}: hash {"stale" if check else "updated"}')
            if not check:
                path.write_text(new, encoding='utf-8', newline='\n')
    if check and stale:
        sys.exit(1)
    if not stale:
        print('CSP hashes are current')


main('--check' in sys.argv)
