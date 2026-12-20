"""Behaviour tests: the offline simulator (hours of life) must run without invariant violations, for every scenario."""
import json
import os
import subprocess
import sys
import threading
import unittest
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sim(*args):
    return subprocess.run([sys.executable, os.path.join(ROOT, "tools", "simulate.py"), *args],
                          capture_output=True, text=True, cwd=ROOT)


class BrainTests(unittest.TestCase):
    def test_every_scenario_runs(self):
        from roommate_server.brain.scenarios import SCENARIOS
        for sid in SCENARIOS:
            r = sim("--hours", "2", "--scenario", sid, "--seed", "5")
            self.assertEqual(r.returncode, 0, f"{sid}: {r.stdout}{r.stderr}")

    def test_day_and_night(self):
        for hour in ("3", "9", "15", "21"):
            r = sim("--hours", "10", "--seed", "7", "--start-hour", hour, "--lang", "en")
            self.assertEqual(r.returncode, 0, f"{hour}: {r.stdout}{r.stderr}")

    def test_registered(self):
        from roommate_server.brain.activity import ACTIVITIES, EVENTS
        from roommate_server.content_schema import ACTIVITY_IDS, EVENT_IDS
        self.assertTrue(set(ACTIVITY_IDS) <= set(ACTIVITIES), set(ACTIVITY_IDS) - set(ACTIVITIES))
        self.assertEqual(set(EVENT_IDS), set(EVENTS))

    def test_content_complete(self):
        from roommate_server.content_schema import check
        self.assertEqual(check("de") + check("en"), [])

    def test_http_chat(self):
        from roommate_server import ollama_api
        from roommate_server.config import Config
        from roommate_server.engine import Engine
        cfg = Config(port=0, host="127.0.0.1", seed=1, stream_delay=0)
        eng = Engine(cfg)
        srv = ollama_api.serve(cfg, eng.reply)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        port = srv.server_address[1]
        body = json.dumps({"model": "x", "stream": False, "messages": [
            {"role": "system", "content": "Language: speak English"},
            {"role": "user", "content": "[world]\n  pose=stand emotion=neutral x=50% facing=left\n  wearing:\n  props: none\n[events]\n  startup: screen 1920x1080"}]}).encode()
        rq = urllib.request.Request(f"http://127.0.0.1:{port}/api/chat", body, {"Content-Type": "application/json"})
        out = json.loads(urllib.request.urlopen(rq, timeout=10).read().decode().splitlines()[-1])
        srv.shutdown()
        self.assertTrue(out.get("done"))


if __name__ == "__main__":
    unittest.main()
