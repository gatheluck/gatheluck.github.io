from functools import partial
from hashlib import sha256
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import threading
import unittest
from urllib.request import urlopen

SITE = Path(__file__).resolve().parents[1] / 'site'
PROJECT = 'https://gatheluck.github.io/VisionModelBaselines/'


class Page(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.links = []
        self.ids = set()
        self.images = {}
        self.scripts = []
        self.metadata = {}
        self.text = []
        self.feed(markup)

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if 'id' in attributes:
            self.ids.add(attributes['id'])
        if tag == 'a' and 'href' in attributes:
            self.links.append(attributes['href'])
        if tag == 'img' and 'src' in attributes:
            self.images[attributes['src']] = attributes.get('alt')
        if tag == 'script' and 'src' in attributes:
            self.scripts.append(attributes['src'])
        if tag == 'meta' and 'name' in attributes:
            self.metadata[attributes['name']] = attributes['content']

    def handle_data(self, data):
        if data.strip():
            self.text.append(data.strip())


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


class PublishedSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(SITE)))
        cls.worker = threading.Thread(target=cls.server.serve_forever)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.worker.join()
        cls.server.server_close()

    def read_bytes(self, path):
        with urlopen(f'http://127.0.0.1:{self.server.server_port}{path}', timeout=5) as response:
            self.assertEqual(response.status, 200)
            return response.read()

    def read_path(self, path):
        return self.read_bytes(path).decode()

    def test_account_root_links_to_the_current_project(self):
        page = Page(self.read_path('/'))
        self.assertEqual(page.links, [PROJECT, PROJECT + 'leaderboard.html'])
        self.assertEqual(page.metadata.get('robots'), 'noindex')

    def test_separate_probe_is_readable_and_has_no_redirect(self):
        probe = self.read_path('/pages-migration-probe/')
        page = Page(probe)
        self.assertIn('Vision Model Baselines Pages compatibility check', probe)
        self.assertEqual(page.metadata.get('robots'), 'noindex')
        self.assertEqual(page.links, [])
        self.assertNotIn('<script', probe.lower())
        self.assertNotIn('http-equiv', probe.lower())

    def test_artifact_contains_the_probe_and_frozen_project_files(self):
        manifest = json.loads(Path(__file__).with_name('public_snapshot.json').read_text())
        entries = list(SITE.rglob('*'))
        self.assertFalse(any(path.is_symlink() for path in entries))
        files = {path.relative_to(SITE).as_posix() for path in entries if path.is_file()}
        expected = {'LICENSE', 'index.html', 'pages-migration-probe/index.html'}
        expected.update(f'10YearVisualSSL/{file}' for file in manifest['files'])
        self.assertEqual(files, expected)

    def test_legacy_pages_link_to_the_frontia_acknowledgment_and_logo(self):
        root = '/10YearVisualSSL/'
        overview = Page(self.read_path(root + 'index.html'))
        leaderboard = Page(self.read_path(root + 'leaderboard.html'))
        self.assertIn('acknowledgments', overview.ids)
        self.assertIn('#acknowledgments', overview.links)
        self.assertIn('index.html#acknowledgments', leaderboard.links)
        logo = 'FRONTia_Logo_Blue_600px.png'
        self.assertEqual(overview.images.get(logo), 'FRONTia')
        self.assertTrue(self.read_bytes(root + logo).startswith(b'\x89PNG\r\n\x1a\n'))

    def test_legacy_pages_load_the_forwarder_and_offer_a_static_destination(self):
        destinations = {
            'index.html': 'index.html',
            'leaderboard.html': 'leaderboard.html',
            'paper.html': 'index.html',
            'history.html': 'leaderboard.html#history',
            'control.html': 'leaderboard.html#controlled',
            'extended.html': 'leaderboard.html#figure-five',
        }
        for old, new in destinations.items():
            with self.subTest(file=old):
                page = Page(self.read_path('/10YearVisualSSL/' + old))
                self.assertEqual(page.scripts.count('legacy-redirect.js'), 1)
                self.assertIn('https://gatheluck.github.io/VisionModelBaselines/' + new, page.links)

    def test_current_site_name_on_account_and_legacy_pages(self):
        titles = {
            '/': 'Vision Model Baselines',
            '/pages-migration-probe/': 'Vision Model Baselines Pages compatibility check',
            '/10YearVisualSSL/': 'Overview · Vision Model Baselines',
            '/10YearVisualSSL/leaderboard.html': 'Leaderboard · Vision Model Baselines',
            '/10YearVisualSSL/paper.html': 'Overview · Vision Model Baselines',
            '/10YearVisualSSL/history.html': 'Leaderboard · Vision Model Baselines',
            '/10YearVisualSSL/control.html': 'Leaderboard · Vision Model Baselines',
            '/10YearVisualSSL/extended.html': 'Leaderboard · Vision Model Baselines',
        }
        for route, title in titles.items():
            with self.subTest(route=route):
                page = Page(self.read_path(route))
                self.assertIn(title, page.text)
                self.assertFalse(any('Vision Baselines' in text for text in page.text))
                if route in ('/10YearVisualSSL/', '/10YearVisualSSL/leaderboard.html'):
                    self.assertIn('Vision Model Baselines', page.text)

    def test_legacy_urls_serve_the_exact_published_snapshot(self):
        manifest = json.loads(Path(__file__).with_name('public_snapshot.json').read_text())
        self.assertEqual(len(manifest['files']), 37)
        for file, expected in manifest['files'].items():
            with self.subTest(file=file):
                raw = self.read_bytes(f'/10YearVisualSSL/{file}')
                self.assertEqual(sha256(raw).hexdigest(), expected)
        self.assertEqual(
            sha256(self.read_bytes('/10YearVisualSSL/')).hexdigest(),
            manifest['files']['index.html'],
        )
        self.assertEqual(sha256(self.read_bytes('/LICENSE')).hexdigest(), manifest['license_sha256'])


if __name__ == '__main__':
    unittest.main()
