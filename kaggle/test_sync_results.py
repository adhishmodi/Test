import unittest

from sync_results import next_run_id

class Response:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload
        self.ok = 200 <= status_code < 300
        self.text = ""

    def json(self):
        return self._payload

class Session:
    def __init__(self, response):
        self.response = response

    def get(self, *args, **kwargs):
        return self.response

class RunIdTests(unittest.TestCase):
    def test_first_run_when_directory_does_not_exist(self):
        self.assertEqual(next_run_id(Session(Response(404, {})), "owner", "repo"), "run_001")

    def test_increments_highest_existing_run_directory(self):
        entries = [
            {"name": "run_001", "type": "dir"},
            {"name": "run_007", "type": "dir"},
            {"name": "run_006", "type": "file"},
            {"name": "notes", "type": "dir"},
        ]
        self.assertEqual(next_run_id(Session(Response(200, entries)), "owner", "repo"), "run_008")

if __name__ == "__main__":
    unittest.main()
