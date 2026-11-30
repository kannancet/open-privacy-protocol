"""MkDocs hook: give the site's own stylesheets and scripts content-hashed file names, so a CDN never
serves a stale copy next to new HTML after a deploy."""
import hashlib
import re
from pathlib import Path


def on_post_build(config, **kwargs):
    site = Path(config["site_dir"])
    renamed = {}
    for rel in ("stylesheets", "javascripts"):
        for f in sorted((site / rel).glob("*")):
            if f.suffix not in (".css", ".js") or re.search(r"\.[0-9a-f]{10}\.(css|js)$", f.name):
                continue
            h = hashlib.sha256(f.read_bytes()).hexdigest()[:10]
            new = f.with_name(f"{f.stem}.{h}{f.suffix}")
            f.rename(new)
            renamed[f"{rel}/{f.name}"] = f"{rel}/{new.name}"
    if not renamed:
        return
    pat = re.compile("|".join(re.escape(k) for k in renamed))
    for page in site.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        out = pat.sub(lambda m: renamed[m.group(0)], text)
        if out != text:
            page.write_text(out, encoding="utf-8")
