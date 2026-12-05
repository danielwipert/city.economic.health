"""Search engine and social-sharing helpers for the website.

Everything here is used by generate_site.py, so it rebuilds every Monday with
the data. Nothing here changes scores or write-ups; it only adds:

  - the page title, description, canonical URL and share-preview tags
  - structured data (JSON-LD) that tells Google what each page is
  - sitemap.xml, robots.txt and the CNAME file for the custom domain
  - the "similar metros" links at the bottom of each city page

To change the site's address, edit SITE_URL (and docs/CNAME follows it).
"""

import html
import json
from datetime import datetime
from pathlib import Path

SITE_URL = 'https://metros.danielwipert.com'
SITE_NAME = 'U.S. Metro Economic Health Report'
AUTHOR_NAME = 'Daniel Wipert'
AUTHOR_URL = 'https://danielwipert.com'
OG_IMAGE = 'assets/og-image.png'   # 1200x630, copied from site_assets/

DEFAULT_DESCRIPTION = (
    'The 50 largest U.S. metro areas, graded 0 to 100 on jobs, wages, '
    'unemployment and housing. Updated weekly with BLS, Census and FRED data.'
)


def _attr(text: str) -> str:
    """Escape text for use inside an HTML attribute."""
    return html.escape(text, quote=True)


def page_url(path: str) -> str:
    """Full URL for a site path. 'index.html' becomes the bare domain."""
    if path in ('', 'index.html'):
        return SITE_URL + '/'
    return f'{SITE_URL}/{path}'


# ─── DATES ────────────────────────────────────────────────────────────────────

def updated_dates(data: dict) -> tuple:
    """Return (iso_date, human_date) for when the data was last pulled.

    iso_date   '2026-11-30'    used in the sitemap and structured data
    human_date 'Nov 30, 2026'  shown to readers
    """
    for key, fmt in (('data_collection_date', '%Y-%m-%d %H:%M:%S'),
                     ('calculation_timestamp', None)):
        value = data.get(key)
        if not value:
            continue
        try:
            dt = (datetime.strptime(value, fmt) if fmt
                  else datetime.fromisoformat(value))
        except (TypeError, ValueError):
            continue
        return dt.strftime('%Y-%m-%d'), f'{dt:%b} {dt.day}, {dt.year}'
    return '', ''


def short_month(display_date: str) -> str:
    """'November 2026' -> 'Nov 2026'. Leaves anything else unchanged."""
    try:
        return datetime.strptime(display_date, '%B %Y').strftime('%b %Y')
    except (TypeError, ValueError):
        return display_date


# ─── HEAD TAGS ────────────────────────────────────────────────────────────────

def head_tags(title: str, description: str, path: str,
              og_type: str = 'website', json_ld=None) -> str:
    """Meta description, canonical link, share-preview tags and JSON-LD."""
    url = page_url(path)
    image = page_url(OG_IMAGE)
    lines = [
        f'<meta name="description" content="{_attr(description)}">',
        f'<link rel="canonical" href="{url}">',
        f'<meta property="og:type" content="{og_type}">',
        f'<meta property="og:site_name" content="{_attr(SITE_NAME)}">',
        f'<meta property="og:title" content="{_attr(title)}">',
        f'<meta property="og:description" content="{_attr(description)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{image}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{_attr(title)}">',
        f'<meta name="twitter:description" content="{_attr(description)}">',
        f'<meta name="twitter:image" content="{image}">',
        f'<meta name="author" content="{_attr(AUTHOR_NAME)}">',
    ]
    for block in (json_ld or []):
        # '</' is escaped so the JSON can never close the <script> tag early.
        payload = json.dumps(block, ensure_ascii=False).replace('</', '<\\/')
        lines.append(f'<script type="application/ld+json">{payload}</script>')
    return '\n  '.join(lines)


# ─── STRUCTURED DATA (JSON-LD) ────────────────────────────────────────────────

def _author() -> dict:
    return {'@type': 'Person', 'name': AUTHOR_NAME, 'url': AUTHOR_URL}


def website_ld() -> dict:
    return {
        '@context': 'https://schema.org',
        '@type': 'WebSite',
        'name': SITE_NAME,
        'url': page_url(''),
        'description': DEFAULT_DESCRIPTION,
        'author': _author(),
    }


def dataset_ld(iso_date: str) -> dict:
    """Describes the weekly rankings as a dataset (eligible for Dataset Search)."""
    ld = {
        '@context': 'https://schema.org',
        '@type': 'Dataset',
        'name': 'U.S. Metro Economic Health Rankings',
        'description': DEFAULT_DESCRIPTION,
        'url': page_url('rankings.html'),
        'creator': _author(),
        'spatialCoverage': {'@type': 'Place', 'name': 'United States'},
        'isAccessibleForFree': True,
        'keywords': ['metro economy', 'jobs', 'wages', 'unemployment',
                     'housing', 'cost of living', 'city rankings'],
    }
    if iso_date:
        ld['dateModified'] = iso_date
    return ld


def city_ld(city: dict, title: str, description: str, path: str,
            iso_date: str) -> list:
    """An Article about the metro, plus breadcrumbs (Home > Rankings > City)."""
    article = {
        '@context': 'https://schema.org',
        '@type': 'Article',
        'headline': title,
        'description': description,
        'url': page_url(path),
        'image': page_url(OG_IMAGE),
        'author': _author(),
        'publisher': {'@type': 'Person', 'name': AUTHOR_NAME, 'url': AUTHOR_URL},
        'about': {'@type': 'Place', 'name': f"{city['metro_name']} metro area"},
        'isPartOf': {'@type': 'WebSite', 'name': SITE_NAME, 'url': page_url('')},
    }
    if iso_date:
        article['dateModified'] = iso_date
    crumbs = {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': page_url('')},
            {'@type': 'ListItem', 'position': 2, 'name': 'Rankings',
             'item': page_url('rankings.html')},
            {'@type': 'ListItem', 'position': 3, 'name': city['primary_city'],
             'item': page_url(path)},
        ],
    }
    return [article, crumbs]


# ─── CITY PAGE WORDING ────────────────────────────────────────────────────────

def city_title(city: dict, display_date: str) -> str:
    """Matches how people search, e.g.
    'Chicago Economy: Jobs, Wages & Housing Grade (Nov 2026)'."""
    return (f"{city['primary_city']} Economy: Jobs, Wages & Housing Grade "
            f"({short_month(display_date)})")


def city_description(city: dict, total: int) -> str:
    return (f"{city['primary_city']} ranks #{city['rank']} of {total} U.S. metros "
            f"with a {city['grade']} grade ({city['score']:.0f}/100). See how its "
            f"jobs, wages, unemployment and housing compare. Updated weekly.")


def similar_metros(city: dict, all_cities: list, count: int = 4) -> list:
    """The metros with the closest overall scores, best first."""
    others = [c for c in all_cities if c['slug'] != city['slug']]
    others.sort(key=lambda c: abs(c['score'] - city['score']))
    return sorted(others[:count], key=lambda c: c['rank'])


def similar_metros_html(city: dict, all_cities: list) -> str:
    items = ''.join(
        f'<li><a href="{c["slug"]}.html">{html.escape(c["primary_city"])}</a> '
        f'<span class="cp-related-meta">#{c["rank"]} &middot; grade {c["grade"]}'
        f' &middot; {c["score"]:.0f}/100</span></li>'
        for c in similar_metros(city, all_cities)
    )
    return f'''\
<section class="cp-related">
  <h2>Metros with similar scores</h2>
  <p>See how {html.escape(city["primary_city"])} compares with metros that scored close to it.</p>
  <ul>{items}</ul>
</section>'''


# ─── SITE FILES ───────────────────────────────────────────────────────────────

def write_site_files(site_dir: Path, paths: list, iso_date: str):
    """Write sitemap.xml, robots.txt and CNAME into the published folder."""
    lastmod = f'<lastmod>{iso_date}</lastmod>' if iso_date else ''
    urls = ''.join(f'  <url><loc>{page_url(p)}</loc>{lastmod}</url>\n'
                   for p in paths)
    (site_dir / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'{urls}</urlset>\n', encoding='utf-8')
    (site_dir / 'robots.txt').write_text(
        f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n',
        encoding='utf-8')
    # GitHub Pages reads this file to serve the site on the custom domain.
    (site_dir / 'CNAME').write_text(SITE_URL.split('://', 1)[1] + '\n',
                                    encoding='utf-8')
    print(f'  ✓ sitemap.xml ({len(paths)} pages), robots.txt, CNAME')
