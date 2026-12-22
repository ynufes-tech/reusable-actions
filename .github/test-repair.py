import os
import tempfile
import unittest
from unittest.mock import patch, Mock
from pathlib import Path
import repair


class Tests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(work.name)
        Path('pnpm-lock.yaml').write_text('original')

    @patch('repair.run')
    def test_registry_error(self, run):
        run.return_value.stdout = '{"error":"registry down"}'
        with self.assertRaises(KeyError):
            repair.repair()

    @patch('repair.run')
    def test_clean(self, run):
        run.return_value = Mock(stdout='{"metadata":{"vulnerabilities":{"high":0}},"advisories":{}}', returncode=0)
        repair.repair()
        run.assert_called_once_with('audit','--json')

    @patch.dict(os.environ, PUBLISH='true')
    @patch('repair.publish')
    @patch('repair.audit')
    @patch('repair.run')
    def test_partial(self, run, audit, publish):
        audit.side_effect = [(3,['a','b']), (1,['b']), (2,['a']), (2,['a'])]
        def fake(*args):
            if args[0] == 'update':
                Path('pnpm-lock.yaml').write_text(' '.join(args[-2:]))
            return Mock(returncode=0)
        run.side_effect = fake
        with self.assertRaisesRegex(RuntimeError,'Partial'):
            repair.repair()
        publish.assert_called_once()
        self.assertEqual(publish.call_args.args[1]['pnpm-lock.yaml'], b'a b')

    @patch.dict(os.environ, PUBLISH='true')
    @patch('repair.publish')
    @patch('repair.audit', side_effect=[(2,['a']), (0,[])])
    @patch('repair.run')
    def test_failed_frozen_install(self, run, audit, publish):
        run.side_effect = [Mock(returncode=0), Mock(returncode=1), Mock(returncode=1), Mock(returncode=1)]
        with self.assertRaisesRegex(RuntimeError,'Manual'):
            repair.repair()
        publish.assert_not_called()


unittest.main()
