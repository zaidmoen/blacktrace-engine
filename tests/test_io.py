import json
import hashlib
import tempfile
import unittest
from pathlib import Path
from blacktrace.io import load_jsonl


class IoTests(unittest.TestCase):
    def test_hash_and_duplicates(self):
        obj = {"artifact_id": "x", "observed_at": "2024-01-01T00:00:00Z",
               "families": {"behavior": ["signal"]}}
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "fixture.jsonl"
            b = (json.dumps(obj) + "\n").encode()
            p.write_bytes(b)
            records, sha = load_jsonl(p)
            self.assertEqual(records[0].artifact_id, "x")
            self.assertEqual(sha, hashlib.sha256(b).hexdigest())
            p.write_bytes(b+b)
            with self.assertRaises(ValueError):
                load_jsonl(p)
