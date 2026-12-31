#!/usr/bin/env python3
"""Build the generated pages of urbancoreai.com.

Sources:
  content/case-studies/*.md  -> case-studies/<slug>.html and case-studies/index.html
  content/pages/*.md         -> <path>.html (services, industries, about, locations)
  content/insights/*.md      -> insights/<slug>.html and insights/index.html

Insights are published on a schedule. A post is built only once its front
matter `date` has arrived in Denver time; until then it appears nowhere on the
site. .github/workflows/publish-insights.yml rebuilds the site every week.
To preview every written post, run:  INCLUDE_FUTURE=1 python3 scripts/build_site.py

Run from the repo root:  python3 scripts/build_site.py
Requires: pip install markdown

Each Markdown file starts with front matter (slug, industry, sector, order,
date, meta_title, meta_description), then an H1 title, a one-line dek, and
the body. The script writes case-studies/<slug>.html, case-studies/index.html,
and refreshes sitemap.xml and llms.txt. Files whose front matter has
`draft: true` are skipped.
"""
import html
import json
import os
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import markdown

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "case-studies"
OUT = ROOT / "case-studies"
SITE = "https://www.urbancoreai.com"
INSIGHTS_SRC = ROOT / "content" / "insights"
TODAY = datetime.now(ZoneInfo("America/Denver")).date().isoformat()
INCLUDE_FUTURE = os.environ.get("INCLUDE_FUTURE") == "1"
CHANGED = set()  # site paths whose HTML changed in this build


def load_insights():
    """Every insight whose publish date has arrived, newest first."""
    posts = [parse_page(p) for p in sorted(INSIGHTS_SRC.glob("*.md"))] if INSIGHTS_SRC.exists() else []
    posts = [p for p in posts if p.get("draft", "false").lower() != "true"
             and (INCLUDE_FUTURE or p["date"] <= TODAY)]
    return sorted(posts, key=lambda p: p["date"], reverse=True)


def long_date(iso):
    d = datetime.strptime(iso, "%Y-%m-%d")
    return f"{d:%B} {d.day}, {d.year}"


def write(path, text):
    """Write a page and remember whether it changed, so lastmod stays honest."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text:
        path.write_text(text)
        rel = path.relative_to(ROOT).as_posix()
        CHANGED.add("/" + re.sub(r"(/?index)?\.html$", "", rel))
SECTORS = [
    ("cre", "Commercial Real Estate"),
    ("aec", "Architecture, Engineering &amp; Construction"),
    ("other", "Other Industries"),
]


def base_css():
    """Reuse the homepage stylesheet so every page matches the site."""
    src = (ROOT / "index.html").read_text()
    blocks = re.findall(r"<style>(.*?)</style>", src, re.S)
    # The "How It Connects" infographic only appears on the homepage.
    return "".join(b for b in blocks if "/* HOW IT CONNECTS */" not in b)


ARTICLE_CSS = """
    .crumbs { font-size: 0.8rem; color: var(--text-light); margin-bottom: 28px; }
    .crumbs a { color: var(--text-secondary); text-decoration: none; }
    .crumbs a:hover { color: var(--text); }
    .cs-hero { padding: 72px 60px 48px; max-width: 860px; margin: 0 auto; }
    .cs-hero h1 { font-size: clamp(2rem, 3.6vw, 3rem); letter-spacing: -1px; max-width: 820px; margin-bottom: 20px; }
    .cs-dek { font-size: 1.15rem; color: var(--text-secondary); line-height: 1.75; max-width: 720px; }
    .glance { max-width: 860px; margin: 0 auto 8px; padding: 0 60px; }
    .glance-card { background: var(--warm-white); border: 1px solid var(--border); border-radius: 12px; padding: 28px 32px; }
    .glance-card h2 { font-size: 0.72rem; font-weight: 700; letter-spacing: 2.5px; text-transform: uppercase; color: var(--taupe-dark); margin-bottom: 16px; }
    .glance-card dl { display: grid; grid-template-columns: 170px 1fr; gap: 10px 24px; font-size: 0.92rem; }
    .glance-card dt { font-weight: 600; color: var(--text); }
    .glance-card dd { color: var(--text-secondary); }
    .glance-card .key-result dd { color: var(--text); font-weight: 600; }
    .cs-body { max-width: 860px; margin: 0 auto; padding: 48px 60px 88px; }
    .cs-body h2 { font-size: clamp(1.4rem, 2.2vw, 1.8rem); letter-spacing: -0.5px; margin: 48px 0 16px; }
    .cs-body p, .cs-body li { font-size: 1.02rem; line-height: 1.85; color: var(--text); }
    .cs-body p { margin-bottom: 18px; }
    .cs-body ul, .cs-body ol { margin: 0 0 22px 22px; }
    .cs-body li { margin-bottom: 10px; padding-left: 4px; }
    .cs-body strong { color: var(--text); }
    .related { background: var(--warm-white); }
    .site-links { display: grid; grid-template-columns: repeat(5, 1fr); gap: 32px; padding: 56px 60px 40px; border-top: 1px solid var(--border); background: #fff; }
    .site-links h4 { font-size: 0.7rem; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; color: var(--taupe-dark); margin-bottom: 14px; }
    .site-links a { display: block; font-size: 0.88rem; color: var(--text-secondary); text-decoration: none; padding: 4px 0; }
    .site-links a:hover { color: var(--text); }
    .cs-body table { width: 100%; border-collapse: collapse; margin: 8px 0 28px; font-size: 0.92rem; display: block; overflow-x: auto; }
    .cs-body th, .cs-body td { text-align: left; vertical-align: top; padding: 10px 12px; border-bottom: 1px solid var(--border); line-height: 1.55; }
    .cs-body th { font-size: 0.72rem; letter-spacing: 1.5px; text-transform: uppercase; color: var(--taupe-dark); background: var(--warm-white); }
    .cs-body em { font-style: italic; color: var(--text-secondary); }
    .faq { border-top: 1px solid var(--border); margin-top: 8px; }
    .faq details { border-bottom: 1px solid var(--border); padding: 18px 0; }
    .faq summary { cursor: pointer; font-weight: 600; font-size: 1.02rem; list-style: none; display: flex; justify-content: space-between; gap: 16px; }
    .faq summary::after { content: "+"; color: var(--taupe-dark); font-weight: 400; font-size: 1.3rem; line-height: 1; }
    .faq details[open] summary::after { content: "\\2013"; }
    .faq details p { margin: 12px 0 0; }
    .page-cta { margin-top: 36px; }
    .hub-group { margin-top: 64px; }
    .hub-group:first-of-type { margin-top: 32px; }
    .hub-group h2 { font-size: 1.4rem; margin-bottom: 0; }
    @media (max-width: 768px) {
      .cs-hero { padding: 48px 24px 32px; }
      .glance, .cs-body { padding-left: 24px; padding-right: 24px; }
      .glance-card dl { grid-template-columns: 1fr; gap: 2px 0; }
      .glance-card dd { margin-bottom: 10px; }
      .site-links { grid-template-columns: 1fr 1fr; padding: 40px 24px 24px; }
    }
"""

NAV = """  <a href="#main" class="skip-link">Skip to content</a>

  <nav aria-label="Main">
    <a href="/" class="logo-wrap">
      <span class="logo-text" style="font-size:1.25rem;font-weight:700;letter-spacing:-0.4px;color:#2d3a47;white-space:nowrap;">Urban Core <span style="color:#5a6b7a;font-weight:600;">AI Consulting</span></span>
    </a>
    <button class="nav-toggle" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav-links">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
    </button>
    <div class="nav-links" id="nav-links">
      <div class="nav-group">
        <button class="nav-drop" type="button" aria-expanded="false" aria-controls="menu-services">Services<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4.5 6 7.5l3-3"/></svg></button>
        <div class="nav-menu" id="menu-services">
          <a href="/services/ai-strategy">AI Strategy &amp; Readiness</a>
          <a href="/services/ai-agents">AI Agents &amp; Automation</a>
          <a href="/services/agent-lab">Agent Lab</a>
          <a href="/services/business-development-automation">BD Automation</a>
          <a href="/services/pre-rfp-intelligence">Pre-RFP Intelligence</a>
          <a href="/services/crm-implementation">CRM Implementation</a>
        </div>
      </div>
      <div class="nav-group">
        <button class="nav-drop" type="button" aria-expanded="false" aria-controls="menu-industries">Industries<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4.5 6 7.5l3-3"/></svg></button>
        <div class="nav-menu" id="menu-industries">
          <a href="/industries/aec">AEC Firms</a>
          <a href="/industries/architecture">Architecture</a>
          <a href="/industries/engineering">Engineering</a>
          <a href="/industries/construction">Construction</a>
          <a href="/industries/commercial-real-estate">Commercial Real Estate</a>
          <a href="/industries/developers">Real Estate Developers</a>
        </div>
      </div>
      <a href="/case-studies">Case Studies</a>
      <div class="nav-group">
        <button class="nav-drop" type="button" aria-expanded="false" aria-controls="menu-resources">Resources<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4.5 6 7.5l3-3"/></svg></button>
        <div class="nav-menu" id="menu-resources">
          <!--insights-->
          <a href="/use-cases">Use Cases</a>
          <a href="/guides">Guides</a>
          <a href="/workshops">Workshops</a>
          <a href="/ai-readiness-scorer">Free AI Readiness Scorer</a>
        </div>
      </div>
      <a href="/about">About</a>
      <a href="/contact" class="nav-cta">Get In Touch</a>
    </div>
  </nav>
"""

CTA = """  <div class="cta-section">
    <div class="container">
      <h2>Facing something similar?</h2>
      <p>Tell us about your business development or operations problem, the tools you use today and what you want to change. We'll start by understanding the work.</p>
      <a href="/contact" class="btn-light">Email the Urban Core team</a>
      <p class="cta-alt">Prefer email? <a href="mailto:hello@urbancoreai.com" class="cta-email-link">hello@urbancoreai.com</a></p>
      <div class="cta-locations">Offices in Denver, CO &nbsp;·&nbsp; Vancouver, BC</div>
    </div>
  </div>
"""

SITE_LINKS = """  <div class="site-links">
    <div><h4>Services</h4><a href="/services/ai-strategy">AI Strategy &amp; Readiness</a><a href="/services/ai-agents">AI Agents &amp; Automation</a><a href="/services/agent-lab">Agent Lab</a><a href="/services/business-development-automation">BD Automation</a><a href="/services/pre-rfp-intelligence">Pre-RFP Intelligence</a><a href="/services/crm-implementation">CRM Implementation</a></div>
    <div><h4>Industries</h4><a href="/industries/aec">AEC Firms</a><a href="/industries/architecture">Architecture</a><a href="/industries/engineering">Engineering</a><a href="/industries/construction">Construction</a><a href="/industries/commercial-real-estate">Commercial Real Estate</a><a href="/industries/developers">Real Estate Developers</a></div>
    <div><h4>Resources</h4><!--insights--><a href="/use-cases">Use Cases</a><a href="/guides">Guides</a><a href="/workshops">Workshops</a><a href="/ai-readiness-scorer">Free AI Readiness Scorer</a></div>
    <div><h4>Company</h4><a href="/about">About</a><a href="/case-studies">Case Studies</a><a href="/contact">Contact</a></div>
    <div><h4>Locations</h4><a href="/ai-consultant-denver">Denver, CO</a><a href="/ai-consultant-vancouver">Vancouver, BC</a></div>
  </div>
"""

FOOTER = SITE_LINKS + """  <footer>
    <span>© {YEAR} Urban Core AI Consulting · Denver, CO &amp; Vancouver, BC</span>
    <span>
      <a href="mailto:hello@urbancoreai.com">hello@urbancoreai.com</a>
      &nbsp;·&nbsp;
      <a href="/outreachpolicy">Outreach Policy</a>
      &nbsp;·&nbsp;
      <a href="/privacy">Privacy Policy</a>
      &nbsp;·&nbsp;
      <a href="/terms">Terms &amp; Conditions</a>
    </span>
  </footer>

  <script>
    (function () {
      var btn = document.querySelector('.nav-toggle');
      var menu = document.getElementById('nav-links');
      if (!btn || !menu) return;
      var groups = [].slice.call(menu.querySelectorAll('.nav-group'));
      var wide = window.matchMedia('(min-width: 1081px)');
      function setGroup(group, open) {
        group.classList.toggle('open', open);
        group.hovered = false;
        group.querySelector('.nav-drop').setAttribute('aria-expanded', open ? 'true' : 'false');
      }
      function closeGroups(except) {
        groups.forEach(function (g) { if (g !== except) setGroup(g, false); });
      }
      function setOpen(open) {
        menu.classList.toggle('open', open);
        btn.setAttribute('aria-expanded', open ? 'true' : 'false');
        if (!open) closeGroups();
      }
      groups.forEach(function (g) {
        var drop = g.querySelector('.nav-drop');
        drop.addEventListener('click', function () {
          // A click on a menu the mouse already opened keeps it open.
          var open = g.hovered || !g.classList.contains('open');
          closeGroups(g);
          setGroup(g, open);
        });
        g.addEventListener('pointerenter', function (e) {
          if (e.pointerType !== 'mouse' || !wide.matches || g.classList.contains('open')) return;
          closeGroups(g);
          setGroup(g, true);
          g.hovered = true;
        });
        g.addEventListener('pointerleave', function (e) {
          if (e.pointerType === 'mouse' && wide.matches) setGroup(g, false);
        });
        g.addEventListener('focusout', function (e) {
          if (wide.matches && e.relatedTarget && !g.contains(e.relatedTarget)) setGroup(g, false);
        });
      });
      var here = location.pathname.replace(/[/]$/, '') || '/';
      menu.querySelectorAll('a').forEach(function (a) {
        if (a.getAttribute('href') !== here) return;
        a.setAttribute('aria-current', 'page');
        var g = a.closest('.nav-group');
        if (g) g.classList.add('current');
      });
      btn.addEventListener('click', function () { setOpen(!menu.classList.contains('open')); });
      menu.addEventListener('click', function (e) { if (e.target.tagName === 'A') setOpen(false); });
      document.addEventListener('click', function (e) { if (wide.matches && !menu.contains(e.target)) closeGroups(); });
      document.addEventListener('keydown', function (e) {
        if (e.key !== 'Escape') return;
        var g = document.activeElement.closest('.nav-group.open');
        if (g) { g.querySelector('.nav-drop').focus(); setGroup(g, false); return; }
        if (menu.contains(document.activeElement) && menu.classList.contains('open')) btn.focus();
        setOpen(false);
      });
    })();
  </script>
"""


def finish_chrome(has_insights):
    """Fill the year, and link Insights only once a post is live."""
    global NAV, SITE_LINKS, FOOTER
    link = '<a href="/insights">Insights</a>'
    NAV = NAV.replace("          <!--insights-->\n", f"          {link}\n" if has_insights else "")
    SITE_LINKS = SITE_LINKS.replace("<!--insights-->", link if has_insights else "")
    FOOTER = FOOTER.replace("<!--insights-->", link if has_insights else "").replace("{YEAR}", TODAY[:4])


def sync_static_pages():
    """Keep the menu, footer links and year on hand-written pages in step."""
    nav = re.search(r'<nav aria-label="Main">.*?</nav>', NAV, re.S).group(0)
    for name in ("index", "contact", "privacy", "terms", "outreachpolicy"):
        path = ROOT / f"{name}.html"
        text = path.read_text()
        text = re.sub(r'<nav aria-label="Main">.*?</nav>', lambda m: nav, text, flags=re.S)
        text = re.sub(r'  <div class="site-links">.*?\n  </div>\n', lambda m: SITE_LINKS, text, flags=re.S)
        text = re.sub(r"© 20\d\d Urban", f"© {TODAY[:4]} Urban", text)
        write(path, text)


def head(title, description, url, schema, css):
    t, d = html.escape(title), html.escape(description)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-M3NN5VW4PH"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-M3NN5VW4PH');
  </script>
  <!-- Vercel Web Analytics -->
  <script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
  <script defer src="/_vercel/insights/script.js"></script>
  <title>{t}</title>
  <meta name="description" content="{d}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{url}" />
  <meta property="og:site_name" content="Urban Core AI Consulting" />
  <meta property="og:title" content="{t}" />
  <meta property="og:description" content="{d}" />
  <meta property="og:image" content="{SITE}/social-card.png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{t}" />
  <meta name="twitter:description" content="{d}" />
  <meta name="twitter:image" content="{SITE}/social-card.png" />
  <link rel="canonical" href="{url}" />
  <link rel="icon" href="/favicon.png" type="image/png" />
  <link rel="icon" href="/favicon.ico" sizes="any" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
  <script type="application/ld+json">
{json.dumps(schema, indent=2)}
  </script>
  <link rel="preload" href="/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin />
  <style>{css}{ARTICLE_CSS}  </style>
</head>
<body>
"""


def parse(path):
    text = path.read_text()
    fm_raw, body = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S).groups()
    fm = dict(line.split(": ", 1) for line in fm_raw.strip().splitlines())
    lines = body.strip().splitlines()
    title = lines[0].lstrip("# ").strip()
    dek = lines[1].strip()
    rest = "\n".join(lines[2:])
    # Split out the "At a Glance" list.
    m = re.search(r"## At a Glance\n(.*?)\n(?=## )", rest, re.S)
    glance = []
    for item in re.findall(r"^- (.+)$", m.group(1), re.M):
        k, v = item.split(": ", 1)
        glance.append((k.strip(), v.strip()))
    rest = rest[: m.start()] + rest[m.end():]
    # Blank line before lists and headings so Markdown parses them.
    rest = re.sub(r"\n(## )", r"\n\n\1", rest)
    rest = re.sub(r"([^\n])\n(- |1\. )", r"\1\n\n\2", rest)
    body_html = markdown.markdown(rest, extensions=["sane_lists", "tables"])
    return dict(fm, title=title, dek=dek, glance=glance, body=body_html,
                key_result=dict(glance).get("Key result", ""))


def card(cs, show_result=True):
    res = f'<div class="result"><strong>Result:</strong> {html.escape(cs["key_result"])}</div>' if show_result and cs["key_result"] else ""
    return (f'        <a class="cs-card" href="/case-studies/{cs["slug"]}">\n'
            f'          <div class="tag">{html.escape(cs["industry"])}</div>\n'
            f'          <h3>{html.escape(cs["title"])}</h3>\n'
            f'          <p>{html.escape(cs["dek"])}</p>\n'
            f'          {res}\n'
            f'          <div class="more">Read the case study →</div>\n'
            f'        </a>\n')


def org_ref():
    return {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "Urban Core AI Consulting", "url": f"{SITE}/"}


def build_article(cs, all_cs, css):
    url = f"{SITE}/case-studies/{cs['slug']}"
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": cs["title"], "description": cs["meta_description"],
         "datePublished": cs["date"], "dateModified": cs["date"], "url": url,
         "mainEntityOfPage": url, "image": f"{SITE}/social-card.png",
         "author": {"@type": "Person", "@id": f"{SITE}/#founder", "name": "Stephanie Cohen"},
         "publisher": org_ref(), "about": cs["industry"]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Case Studies", "item": f"{SITE}/case-studies"},
            {"@type": "ListItem", "position": 3, "name": cs["title"], "item": url}]}]}
    rows = "\n".join(
        f'          <div{" class=\"key-result\"" if k == "Key result" else ""}><dt>{html.escape(k)}</dt><dd>{html.escape(v)}</dd></div>'
        for k, v in cs["glance"])
    others = [o for o in all_cs if o["slug"] != cs["slug"]]
    others.sort(key=lambda o: (o["sector"] != cs["sector"], int(o["order"])))
    related = "".join(card(o, show_result=False) for o in others[:3])
    return (head(cs["meta_title"], cs["meta_description"], url, schema, css) + NAV +
f"""
  <main id="main">
  <article>
    <header class="cs-hero">
      <div class="crumbs"><a href="/">Home</a> / <a href="/case-studies">Case Studies</a> / {html.escape(cs["industry"])}</div>
      <div class="hero-label">Case Study · {html.escape(cs["industry"])}</div>
      <h1>{html.escape(cs["title"])}</h1>
      <p class="cs-dek">{html.escape(cs["dek"])}</p>
    </header>
    <div class="glance">
      <div class="glance-card">
        <h2>At a Glance</h2>
        <dl>
{rows.replace("<div", "<div style=\"display:contents\"")}
        </dl>
      </div>
    </div>
    <div class="cs-body">
{cs["body"]}
    </div>
  </article>

  <section class="related">
    <div class="container">
      <div class="section-label">More Case Studies</div>
      <h2>Related work</h2>
      <div class="card-grid">
{related}      </div>
    </div>
  </section>

{CTA}
  </main>

{FOOTER}
</body>
</html>
""")


def build_hub(all_cs, css):
    url = f"{SITE}/case-studies"
    title = "Case Studies: AI, CRM and Automation for AEC and CRE Firms | Urban Core AI"
    desc = ("Client case studies from Urban Core AI Consulting: CRM migrations, data verification, "
            "BD automation and AI workflows for commercial real estate, architecture and engineering firms.")
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": "Case Studies", "url": url, "description": desc,
         "isPartOf": {"@id": f"{SITE}/#website"}, "publisher": org_ref(),
         "hasPart": [{"@type": "Article", "headline": c["title"], "url": f"{SITE}/case-studies/{c['slug']}"} for c in all_cs]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Case Studies", "item": url}]}]}
    groups = ""
    for key, label in SECTORS:
        items = [c for c in all_cs if c["sector"] == key]
        if not items:
            continue
        groups += (f'      <div class="hub-group">\n        <h2>{label}</h2>\n        <div class="card-grid">\n'
                   + "".join(card(c) for c in items) + "        </div>\n      </div>\n")
    return (head(title, desc, url, schema, css) + NAV +
f"""
  <main id="main">
  <div class="hero">
    <div class="crumbs"><a href="/">Home</a> / Case Studies</div>
    <div class="hero-label">Case Studies</div>
    <h1>Work for firms where <em>relationships win work.</em></h1>
    <p class="hero-sub">CRM migrations, data verification, business development automation and AI workflows for commercial real estate, architecture and engineering firms. Clients are anonymized; the numbers are real.</p>
  </div>
  <hr class="divider"/>
  <section>
    <div class="container">
{groups}    </div>
  </section>

{CTA}
  </main>

{FOOTER}
</body>
</html>
""")


PAGES_SRC = ROOT / "content" / "pages"


def parse_page(path):
    text = path.read_text()
    fm_raw, body = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S).groups()
    fm = dict((line.split(": ", 1) + [""])[:2] for line in fm_raw.strip().splitlines())
    faqs = []
    m = re.search(r"\n## Frequently Asked Questions\n(.*)$", body, re.S)
    if m:
        for q, a in re.findall(r"### (.+?)\n(.*?)(?=\n### |\Z)", m.group(1), re.S):
            faqs.append((q.strip(), a.strip()))
        body = body[: m.start()]
    body = re.sub(r"([^\n])\n(- |1\. )", r"\1\n\n\2", body)
    fm["body"] = markdown.markdown(body, extensions=["sane_lists", "tables"])
    fm["faqs"] = faqs
    return fm


def build_page(pg, all_cs, css):
    url = f"{SITE}/{pg['path']}"
    graph = [{"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": pg["crumb"], "item": url}]}]
    kind = pg.get("schema", "WebPage")
    if kind == "Service":
        graph.append({"@type": "Service", "name": pg["service_name"], "serviceType": pg["service_name"],
                      "description": pg["meta_description"], "url": url, "provider": org_ref(),
                      "areaServed": [{"@type": "Country", "name": "United States"}, {"@type": "Country", "name": "Canada"}],
                      "audience": {"@type": "BusinessAudience", "name": pg.get("audience", "AEC and commercial real estate firms")}})
        if pg.get("price"):
            spec = {"@type": "UnitPriceSpecification" if pg.get("price_unit") else "PriceSpecification",
                    "price": pg["price"], "priceCurrency": "USD"}
            if pg.get("price_unit"):
                spec["unitCode"] = pg["price_unit"]
            if pg["path"] != "services/ai-strategy":
                spec["minPrice"] = pg["price"]
            graph[-1]["offers"] = {"@type": "Offer", "name": pg.get("price_label", pg["service_name"]),
                                   "priceSpecification": spec, "url": url}
    elif kind == "Article":
        graph.append({"@type": "Article", "headline": re.sub(r"<[^>]+>", "", pg["h1"]), "description": pg["meta_description"],
                      "datePublished": pg.get("date", "2026-12-16"),
                      "dateModified": pg.get("updated", pg.get("date", "2026-12-16")),
                      "url": url, "mainEntityOfPage": url, "image": f"{SITE}/social-card.png",
                      "author": {"@type": "Person", "@id": f"{SITE}/#founder", "name": "Stephanie Cohen",
                                 "jobTitle": "Founder, Urban Core AI Consulting", "url": f"{SITE}/about",
                                 "sameAs": ["https://www.linkedin.com/in/stephaniecohenco/"]},
                      "publisher": org_ref()})
    elif kind == "AboutPage":
        graph.append({"@type": "AboutPage", "name": pg["meta_title"], "url": url,
                      "mainEntity": {"@id": f"{SITE}/#founder"}, "about": org_ref()})
    else:
        graph.append({"@type": "WebPage", "name": pg["meta_title"], "url": url, "description": pg["meta_description"],
                      "isPartOf": {"@id": f"{SITE}/#website"}, "about": org_ref()})
    if pg["faqs"]:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", markdown.markdown(a))}}
            for q, a in pg["faqs"]]})
    schema = {"@context": "https://schema.org", "@graph": graph}
    faq_html = ""
    if pg["faqs"]:
        items = "".join(f"      <details><summary>{html.escape(q)}</summary>{markdown.markdown(a)}</details>\n" for q, a in pg["faqs"])
        faq_html = f"    <h2>Frequently asked questions</h2>\n    <div class=\"faq\">\n{items}    </div>\n"
    related = ""
    sectors = [x.strip() for x in pg.get("related", "").split(",") if x.strip()]
    if sectors:
        picks = [c for c in all_cs if c["sector"] in sectors or c["slug"] in sectors]
        picks.sort(key=lambda c: (c["slug"] not in sectors, int(c["order"])))
        if picks:
            related = (f"""  <section class="related">
    <div class="container">
      <div class="section-label">Case Studies</div>
      <h2>{html.escape(pg.get("related_heading", "Related work"))}</h2>
      <div class="card-grid">
""" + "".join(card(c) for c in picks[:3]) + """      </div>
    </div>
  </section>
""")
    crumb_mid = ""
    if "/" in pg["path"]:
        sec = pg["path"].split("/")[0]
        hubs = {"use-cases": "Use Cases", "guides": "Guides", "insights": "Insights"}
        crumb_mid = (f'<a href="/{sec}">{hubs[sec]}</a> / ' if sec in hubs else f'{sec.capitalize()} / ')
    return (head(pg["meta_title"], pg["meta_description"], url, schema, css) + NAV +
f"""
  <main id="main">
  <header class="cs-hero">
    <div class="crumbs"><a href="/">Home</a> / {crumb_mid}{html.escape(pg["crumb"])}</div>
    <div class="hero-label">{pg["label"]}</div>
    <h1>{pg["h1"]}</h1>
    <p class="cs-dek">{pg["dek"]}</p>
    <p class="page-cta"><a href="/contact" class="btn-primary">Email the Urban Core team</a><a href="/case-studies" class="btn-outline">See case studies</a></p>
  </header>
  <div class="cs-body" style="padding-top:8px;">
{pg["body"]}
{faq_html}  </div>

{related}
{CTA}
  </main>

{FOOTER}
</body>
</html>
""")



def insight_card(p):
    return (f'        <a class="cs-card" href="/{p["path"]}">\n'
            f'          <div class="tag">{p["topic"]}</div>\n'
            f'          <h3>{html.escape(p["title"])}</h3>\n'
            f'          <p>{p["dek"]}</p>\n'
            f'          <div class="more">{long_date(p["date"])} · Read →</div>\n'
            f'        </a>\n')


def prepare_insight(p):
    p["path"] = f"insights/{p['slug']}"
    p["schema"] = "Article"
    p["h1"] = p["title"]
    p["crumb"] = re.sub(r"<[^>]+>", "", p["title"])
    p["label"] = f"Insights · {p['topic']}"
    byline = (f'<p><em>By <a href="/about">Stephanie Cohen</a>, founder of Urban Core AI Consulting, with a '
              f'background at national architecture firms and general contractors. Published {long_date(p["date"])}.</em></p>\n')
    p["body"] = byline + p["body"]
    return p


def build_insights_hub(posts, css):
    url = f"{SITE}/insights"
    title = "Insights: Practical AI for AEC and Commercial Real Estate | Urban Core AI"
    desc = ("Weekly articles on AI agents, automation, data and winning work for architecture, "
            "engineering, construction and commercial real estate firms, by Stephanie Cohen.")
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": "Insights", "url": url, "description": desc,
         "isPartOf": {"@id": f"{SITE}/#website"}, "publisher": org_ref(),
         "hasPart": [{"@type": "Article", "headline": p["title"], "url": f"{SITE}/{p['path']}"} for p in posts]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Insights", "item": url}]}]}
    return (head(title, desc, url, schema, css) + NAV +
f"""
  <main id="main">
  <div class="hero">
    <div class="crumbs"><a href="/">Home</a> / Insights</div>
    <div class="hero-label">Insights</div>
    <h1>Practical AI <em>for the built environment.</em></h1>
    <p class="hero-sub">One article a week for architecture, engineering, construction and commercial real estate leaders, with sources you can check.</p>
  </div>
  <hr class="divider"/>
  <section>
    <div class="container">
      <div class="card-grid">
{"".join(insight_card(p) for p in posts)}      </div>
    </div>
  </section>

{CTA}
  </main>

{FOOTER}
</body>
</html>
""")


def build_scorer(css):
    src = ROOT / "content" / "scorer.html"
    if not src.exists():
        return False
    url = f"{SITE}/ai-readiness-scorer"
    title = "Free AI Readiness Scorer for AEC & CRE Firms | Urban Core AI"
    desc = ("Score your firm's AI readiness in about five minutes across five dimensions: strategy, data, "
            "systems, workflow and people. Free for architecture, engineering, construction and CRE firms.")
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": title, "url": url, "description": desc,
         "isPartOf": {"@id": f"{SITE}/#website"}, "about": org_ref()},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "AI Readiness Scorer", "item": url}]}]}
    page = head(title, desc, url, schema, css) + NAV + '\n  <main id="main">\n' + src.read_text() + "\n  </main>\n\n" + FOOTER + "</body>\n</html>\n"
    write(ROOT / "ai-readiness-scorer.html", page)
    return True


def refresh_sitemap(all_cs, pages=(), posts=()):
    path = ROOT / "sitemap.xml"
    old = dict(re.findall(r"<loc>(.*?)</loc>\s*<lastmod>(.*?)</lastmod>", path.read_text())) if path.exists() else {}
    urls = ["/", "/ai-readiness-scorer", "/case-studies"]
    urls += [f"/case-studies/{c['slug']}" for c in all_cs]
    urls += [f"/{p['path']}" for p in pages]
    urls += (["/insights"] if posts else []) + [f"/{p['path']}" for p in posts]
    urls += ["/contact", "/privacy", "/terms"]
    body = ""
    for u in urls:
        # lastmod moves only when the page itself changed.
        mod = TODAY if u in CHANGED else old.get(SITE + u, TODAY)
        body += f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{mod}</lastmod>\n  </url>\n"
    path.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")


def refresh_llms(all_cs, pages=(), posts=()):
    lines = ["# Urban Core AI Consulting", "",
             "> AI consulting and automation for AEC and commercial real estate firms: AI agents, "
             "business development automation, project intelligence and CRM implementation. "
             "Offices in Denver, CO and Vancouver, BC.", "",
             "## Pages", "",
             f"- [Home]({SITE}/)", f"- [Free AI Readiness Scorer]({SITE}/ai-readiness-scorer)", f"- [Case Studies]({SITE}/case-studies)", f"- [Contact]({SITE}/contact)"]
    lines += [f"- [{p['crumb']}]({SITE}/{p['path']}): {p['meta_description']}" for p in pages]
    lines += ["", "## Case Studies", ""]
    lines += [f"- [{c['title']}]({SITE}/case-studies/{c['slug']}): {c['key_result']}" for c in all_cs]
    if posts:
        lines += ["", "## Insights", ""]
        lines += [f"- [{p['title']}]({SITE}/{p['path']}): {p['meta_description']}" for p in posts]
    lines += ["", "## Policies", "", f"- [Privacy Policy]({SITE}/privacy)", f"- [Terms & Conditions]({SITE}/terms)", ""]
    (ROOT / "llms.txt").write_text("\n".join(lines))


def main():
    posts = [prepare_insight(p) for p in load_insights()]
    finish_chrome(bool(posts))
    sync_static_pages()
    css = base_css()
    all_cs = [parse(p) for p in sorted(SRC.glob("*.md"))]
    all_cs = [c for c in all_cs if c.get("draft", "false").lower() != "true"]
    all_cs.sort(key=lambda c: int(c["order"]))
    OUT.mkdir(exist_ok=True)
    for cs in all_cs:
        write(OUT / f"{cs['slug']}.html", build_article(cs, all_cs, css))
    write(OUT / "index.html", build_hub(all_cs, css))
    pages = [parse_page(p) for p in sorted(PAGES_SRC.glob("*.md"))] if PAGES_SRC.exists() else []
    pages.sort(key=lambda p: int(p.get("order", 99)))
    for pg in pages:
        out = ROOT / (f"{pg['path']}/index.html" if pg.get("hub") == "true" else f"{pg['path']}.html")
        write(out, build_page(pg, all_cs, css))
    live = {f"{p['slug']}.html" for p in posts} | ({"index.html"} if posts else set())
    for stale in (ROOT / "insights").glob("*.html"):
        if stale.name not in live:
            stale.unlink()
    for p in posts:
        write(ROOT / f"{p['path']}.html", build_page(p, all_cs, css))
    if posts:
        write(ROOT / "insights" / "index.html", build_insights_hub(posts, css))
    build_scorer(css)
    refresh_sitemap(all_cs, pages, posts)
    refresh_llms(all_cs, pages, posts)
    print(f"Built {len(all_cs)} case studies + hub, {len(pages)} pages, {len(posts)} insights")


if __name__ == "__main__":
    main()
