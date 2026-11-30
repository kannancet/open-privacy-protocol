"""MkDocs hook: SEO defaults. Gives every page a meta description (from its first paragraph when it has
none), FAQ structured data for pages with question admonitions, and writes robots.txt, llms.txt and the
social card after the build."""
import re
import shutil
import html as _html
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _plain(md: str) -> str:
    md = re.sub(r"<[^>]+>", " ", md)
    md = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    md = re.sub(r"[`*_]", "", md)
    return re.sub(r"\s+", " ", md).strip()


def _first_paragraph(md: str) -> str:
    for block in re.split(r"\n\s*\n", md):
        b = block.strip()
        if not b or b.startswith(("#", "```", "<!--", "|", "-", "!!!", "???", "<div", "<p class=\"opp-uc-kicker")):
            continue
        text = _plain(b)
        if len(text) > 60:
            return text
    return ""


def on_page_markdown(markdown, page, config, files, **kwargs):
    if "__OPP_CONTACT_EMAIL__" in markdown:
        import os
        email = os.environ.get("OPP_CONTACT_EMAIL", "").strip()
        if not email and os.environ.get("CI"):
            email = "contact@example.invalid"   # CI only checks that the site builds
        if not email:
            raise SystemExit("Set OPP_CONTACT_EMAIL to the public contact address before building the site.")
        markdown = markdown.replace("__OPP_CONTACT_EMAIL__", email)
    if not page.meta.get("description"):
        d = _first_paragraph(markdown)
        if d:
            page.meta["description"] = (d[:157].rsplit(" ", 1)[0] + "...") if len(d) > 160 else d
    faq = re.findall(r'^\?\?\?\+? question "([^"]+)"\n((?:    .*\n?)+)', markdown, flags=re.M)
    if faq:
        page.meta["opp_faq"] = [(q, _plain(a)) for q, a in faq]
    return markdown


def on_post_build(config, **kwargs):
    site = Path(config["site_dir"])
    url = config["site_url"].rstrip("/")
    (site / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {url}/sitemap.xml\n")
    (site / "llms.txt").write_text((HERE / "llms.txt").read_text().replace("{SITE}", url))
    shutil.copy(HERE / "social-card.png", site / "assets" / "social-card.png")
