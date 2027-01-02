"""Official public SEO pages must not change game/room operation or expose private URLs."""
import asyncio
import json
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

from aiohttp.test_utils import TestClient, TestServer
from partygrid.online_server import create_app

ORIGIN='https://partygrid.onrender.com'
HOST={'Host':'partygrid.onrender.com'}

class HeadParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta={}; self.links={}
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='meta' and ('name' in a or 'property' in a):
            self.meta[a.get('name',a.get('property'))]=a.get('content')
        elif tag=='link':
            self.links[a.get('rel')]=a.get('href')

async def verify():
    async with TestClient(TestServer(create_app())) as client:
        for path in ('/','/tv'):
            page=await client.get(path,headers=HOST)
            assert page.status==200 and 'X-Robots-Tag' not in page.headers
            raw=await page.text()
            parsed=HeadParser();parsed.feed(raw)
            assert parsed.links['canonical']==ORIGIN+path
            assert 50<len(parsed.meta['description'])<200
            assert parsed.meta['og:url']==ORIGIN+path
            assert parsed.meta['og:image']==ORIGIN+'/assets/partygrid-social.jpg'
            assert parsed.meta['twitter:card']=='summary_large_image'
            assert '<title>PartyGrid' in raw
            if path=='/':
                assert 'partygrid-guide' in raw and 'Bomb Tag' in raw and 'href="/tv"' in raw
                assert 'id="create"' in raw and 'id="join"' in raw
                assert 'application/ld+json' in raw
            else:
                assert 'id="create"' in raw and 'id="board"' in raw
        robots=await client.get('/robots.txt',headers=HOST)
        assert robots.status==200 and robots.content_type=='text/plain'
        text=await robots.text()
        assert 'Allow: /' in text and 'Disallow: /api' in text
        assert 'Sitemap: '+ORIGIN+'/sitemap.xml' in text
        assert 'Disallow: /?' not in text  # invite pages must be crawlable to see noindex
        sitemap=await client.get('/sitemap.xml',headers=HOST)
        assert sitemap.status==200 and sitemap.content_type=='application/xml'
        root=ET.fromstring(await sitemap.read())
        ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
        assert {e.text for e in root.findall('s:url/s:loc',ns)}=={ORIGIN+'/',ORIGIN+'/tv'}
        for path in ('/?room=QZJYXW','/tv?room=QZJYXW','/?room=QZJYXW&controller=1'):
            r=await client.get(path,headers=HOST)
            assert r.status==200 and r.headers.get('X-Robots-Tag')=='noindex'
            assert 'QZJYXW' not in await r.text()
        image=await client.get('/assets/partygrid-social.jpg',headers=HOST)
        assert image.status==200 and image.content_type=='image/jpeg'
        assert (await image.read()).startswith(b'\xff\xd8')
        for path in ('/health','/api/catalog','/metrics'):
            r=await client.get(path,headers=HOST)
            assert r.status==200 and r.headers.get('X-Robots-Tag')=='noindex'
            data=await r.json()
            if path=='/health':
                assert data['ok'] is True and data['version']=='14.1.0'
            if path=='/api/catalog':
                assert len(data)==32
        # Local/unofficial hostname must not impersonate the public sitemap.
        local=await client.get('/')
        assert local.status==200 and local.headers.get('X-Robots-Tag')=='noindex'
        local=await client.get('/robots.txt')
        assert local.status==200 and 'Disallow: /' in await local.text()
        local=await client.get('/sitemap.xml')
        assert local.status==404

def test_public_seo_contract():
    asyncio.run(verify())
