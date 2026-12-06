"""Builds ru.html (kirayebag.az/ru) from index.html: a Russian copy that Google
can read without running JavaScript. Run after every change to index.html:
    python3 _tools/build_ru.py
Needs: pip install playwright && playwright install chromium"""
import pathlib, re
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto((root / 'index.html').as_uri() + '?lang=ru'); pg.wait_for_timeout(500)
    html = '<!DOCTYPE html>\n' + pg.evaluate('document.documentElement.outerHTML'); b.close()
def rep(o, n):
    global html
    assert html.count(o) == 1, o[:70]; html = html.replace(o, n)
html = re.sub(r'<html lang="[a-z]+"', '<html lang="ru"', html, count=1)
title = re.search(r'<title>([^<]*)</title>', html).group(1)
desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
html = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>' + title, html)
html = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + desc, html)
rep('<meta property="og:url" content="https://kirayebag.az/">', '<meta property="og:url" content="https://kirayebag.az/ru">')
rep('<meta property="og:locale" content="az_AZ">', '<meta property="og:locale" content="ru_RU">')
html = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="https://kirayebag.az/ru">', html, count=1)
html = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>\n?', '', html, flags=re.S)
rep("const start = (qp && I18N[qp]) ? qp : ((saved && I18N[saved]) ? saved : 'az');", "const start = (qp && I18N[qp]) ? qp : 'ru';")
rep("  if (c) c.href = qp === 'ru' ? 'https://kirayebag.az/ru' : 'https://kirayebag.az/' + (qp === 'en' ? '?lang=en' : ''); }", "  if (c) c.href = 'https://kirayebag.az/ru'; }")
(root / 'ru.html').write_text(html, encoding='utf-8')
print('ru.html written:', title)
