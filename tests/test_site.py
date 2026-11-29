from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import unittest
from urllib.request import urlopen

SITE = Path(__file__).resolve().parents[1] / 'site'
PROJECT = 'https://gatheluck.github.io/10YearVisualSSL/'


class Page(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.links = []
        self.metadata = {}
        self.feed(markup)

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag == 'a':
            self.links.append(attributes['href'])
        if tag == 'meta' and 'name' in attributes:
            self.metadata[attributes['name']] = attributes['content']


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

    def read_path(self, path):
        with urlopen(f'http://127.0.0.1:{self.server.server_port}{path}', timeout=5) as response:
            self.assertEqual(response.status, 200)
            return response.read().decode()

    def test_account_root_links_to_the_current_project(self):
        page = Page(self.read_path('/'))
        self.assertEqual(page.links, [PROJECT, PROJECT + 'leaderboard.html'])
        self.assertEqual(page.metadata.get('robots'), 'noindex')

    def test_separate_probe_is_readable_and_has_no_redirect(self):
        probe = self.read_path('/pages-migration-probe/')
        page = Page(probe)
        self.assertIn('Vision Baselines Pages compatibility check', probe)
        self.assertEqual(page.metadata.get('robots'), 'noindex')
        self.assertEqual(page.links, [])
        self.assertNotIn('<script', probe.lower())
        self.assertNotIn('http-equiv', probe.lower())

    def test_initial_artifact_is_only_the_root_and_probe(self):
        files = sorted(p.relative_to(SITE).as_posix() for p in SITE.rglob('*') if p.is_file())
        self.assertEqual(files, ['index.html', 'pages-migration-probe/index.html'])


if __name__ == '__main__':
    unittest.main()
