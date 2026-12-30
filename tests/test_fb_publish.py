import io
import json
import unittest
from unittest.mock import patch

from tools.fb_publish import page_id


class PageIdTests(unittest.TestCase):
    @patch('tools.fb_publish.urllib.request.urlopen')
    def test_resolves_page_id_from_page_token(self, urlopen):
        urlopen.return_value = io.BytesIO(json.dumps({'id': '123456789'}).encode())

        self.assertEqual(page_id('test-token'), '123456789')
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, 'https://graph.facebook.com/v21.0/me?fields=id')
        self.assertEqual(request.get_header('Authorization'), 'Bearer ' + 'test-token')

    @patch('tools.fb_publish.urllib.request.urlopen')
    def test_reports_token_that_does_not_resolve_to_page(self, urlopen):
        urlopen.return_value = io.BytesIO(b'{}')

        with self.assertRaisesRegex(SystemExit, 'could not resolve FB_PAGE_TOKEN'):
            page_id('test-token')


if __name__ == '__main__':
    unittest.main()
