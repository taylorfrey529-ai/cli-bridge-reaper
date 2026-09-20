#!/usr/bin/env python3
"""Exercise the real client and resident without requiring a running DAW."""
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.runtime = Path(self.tmp.name)
        self.client = runpy.run_path(str(ROOT / 'bin/reaper-cli'))
        self.globals = self.client['request'].__globals__
        self.override = patch.dict(self.globals, runtime_root=lambda: self.runtime)
        self.override.start()
        self.addCleanup(self.override.stop)

    def test_timeout_removes_pending_command(self):
        with self.assertRaises(TimeoutError):
            self.client['request']('transport.play', {}, .02)
        self.assertEqual(list((self.runtime / 'inbox').glob('*.req')), [])

    def test_invalid_timeout_does_not_queue(self):
        for timeout in (0, -1, float('nan'), float('inf')):
            with self.subTest(timeout=timeout), self.assertRaises(ValueError):
                self.client['request']('project.save', {}, timeout)
        self.assertFalse((self.runtime / 'inbox').exists())

    def test_invalid_cursor_does_not_queue(self):
        for seconds in (float('nan'), float('inf'), -float('inf')):
            with self.assertRaises(ValueError):
                self.client['request']('cursor.set', {'seconds': seconds}, 3)
        self.assertFalse((self.runtime / 'inbox').exists())

    def test_response_correlation_and_consumption(self):
        response = self.runtime / 'responses' / 'expected.json'
        response.parent.mkdir()
        for payload in ({'ok': True, 'request_id': 'wrong'}, [], 'bad json'):
            response.write_text(json.dumps(payload))
            with self.assertRaises(ValueError):
                self.client['wait_response']('expected', 1)
            self.assertFalse(response.exists())
        response.write_text(json.dumps({'ok': True, 'request_id': 'expected'}))
        self.assertTrue(self.client['wait_response']('expected', 1)['ok'])

    def test_request_contains_expiry(self):
        self.client['write_request']('a'*32, 'ping', {}, 1234.5)
        text = (self.runtime / 'inbox' / ('a'*32 + '.req')).read_text()
        self.assertIn('expires_at\t1234.5\n', text)


LUA = os.environ.get('LUA') or shutil.which('lua5.4') or shutil.which('lua')


@unittest.skipUnless(LUA, 'Lua interpreter required for resident tests')
class ResidentTests(unittest.TestCase):
    def exercise(self, command, expiry, extra='', request_id=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'reference').mkdir()
            shutil.copy(ROOT / 'reference/reaper_cli_bridge.lua', root / 'reference')
            inbox = root / '.runtime/inbox'
            inbox.mkdir(parents=True)
            (root / '.runtime/responses').mkdir()
            file_id = 'a'*32
            body = f'id\t{request_id or file_id}\ncommand\t{command}\n'
            if expiry is not None:
                body += f'expires_at\t{expiry}\n'
            (inbox / (file_id + '.req')).write_text(body + extra)
            harness = root / 'harness.lua'
            harness.write_text('''
local mutations = 0
local function mutate() mutations = mutations + 1 end
reaper = {
 RecursiveCreateDirectory=function() end,
 time_precise=function() return 123.0 end,
 EnumProjects=function() return 0, '/test.RPP' end,
 GetAppVersion=function() return 'mock-7.79' end,
 IsProjectDirty=function() return 0 end,
 GetPlayState=function() return 0 end,
 GetCursorPosition=function() return 0 end,
 CountTracks=function() return 12 end,
 OnPlayButton=mutate, OnPauseButton=mutate, OnStopButton=mutate,
 SetEditCurPos=mutate, Main_SaveProject=mutate,
 EnumerateFiles=function(_, i) if i == 0 then return string.rep('a',32)..'.req' end end,
 atexit=function() end, defer=function() end
}
dofile(arg[1])
print(mutations)
''')
            run = subprocess.run([LUA, str(harness), str(root / 'reference/reaper_cli_bridge.lua')],
                                 text=True, capture_output=True, check=True)
            response = json.loads((root / '.runtime/responses' / (file_id+'.json')).read_text())
            self.assertFalse((inbox / (file_id+'.req')).exists())
            return response, int(run.stdout.strip())

    def test_expired_mutations_never_execute(self):
        for command in ('transport.play', 'transport.pause', 'transport.stop',
                        'transport.goto_start', 'cursor.set', 'project.save'):
            for expiry in (time.time()-10, None, 'nan', 'inf'):
                with self.subTest(command=command, expiry=expiry):
                    response, calls = self.exercise(command, expiry, 'seconds\t1.234\n')
                    self.assertFalse(response['ok'])
                    self.assertEqual(calls, 0)

    def test_valid_command_executes_once(self):
        response, calls = self.exercise('cursor.set', time.time()+30, 'seconds\t1.234\n')
        self.assertTrue(response['ok'])
        self.assertEqual(calls, 1)

    def test_nonfinite_cursor_rejected(self):
        response, calls = self.exercise('cursor.set', time.time()+30, 'seconds\t1e999\n')
        self.assertFalse(response['ok'])
        self.assertEqual(calls, 0)

    def test_id_mismatch_cannot_escape_responses(self):
        response, calls = self.exercise('project.save', time.time()+30, request_id='../../outside')
        self.assertFalse(response['ok'])
        self.assertEqual(response['request_id'], 'a'*32)
        self.assertEqual(calls, 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
