from http.client import HTTPConnection
from pathlib import Path
import json
import threading
import unittest
from server import make_server


class HttpTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(port=0)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.server.db.close()

    def test_collection(self):
        path = Path(__file__).resolve().parents[1] / "booking.postman_collection.json"
        cases = json.loads(path.read_text())["item"]
        for item in cases:
            with self.subTest(case=item["name"]):
                request = item["request"]
                status, reason = item["name"].split()[:2]
                client = HTTPConnection(*self.server.server_address, timeout=3)
                try:
                    client.request(request["method"], request["url"].replace("{{baseUrl}}",""),
                                   request.get("body",{}).get("raw"),
                                   {h["key"]:h["value"] for h in request["header"]})
                    response = client.getresponse()
                    self.assertEqual(response.status, int(status))
                    self.assertEqual(json.load(response), {"reason": reason})
                finally:
                    client.close()
