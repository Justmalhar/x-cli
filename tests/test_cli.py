import unittest
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace

from x_agent_cli.cli import cmd_post, resolve_request_url


class ResolveRequestUrlTests(unittest.TestCase):
    def test_resolves_relative_api_path(self):
        self.assertEqual(
            resolve_request_url('/2/users/me'),
            'https://api.x.com/2/users/me',
        )

    def test_accepts_absolute_url_on_configured_origin(self):
        self.assertEqual(
            resolve_request_url('https://api.x.com/2/users/me'),
            'https://api.x.com/2/users/me',
        )

    def test_rejects_absolute_url_on_another_origin(self):
        with self.assertRaisesRegex(ValueError, 'configured API origin'):
            resolve_request_url('https://example.com/collect')

    def test_rejects_relative_path_without_leading_slash(self):
        with self.assertRaisesRegex(ValueError, 'must start'):
            resolve_request_url('2/users/me')

    def test_post_dry_run_does_not_require_credentials(self):
        output = StringIO()
        args = SimpleNamespace(
            config='/missing/config.json',
            text='Preview only',
            reply_to=None,
            quote_id=None,
            dry_run=True,
        )

        with redirect_stdout(output):
            cmd_post(args)

        self.assertIn('"status": "dry_run"', output.getvalue())
        self.assertIn('"text": "Preview only"', output.getvalue())


if __name__ == '__main__':
    unittest.main()
