import http.client
import json
import threading
import unittest
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from service import Handler, MAX_BODY_BYTES, OrderService, make_server


class QuietHandler(Handler):
    def log_message(self, *args):
        pass


class TestHttpContract(unittest.TestCase):
    """Exercises the real HTTP layer on a loopback port chosen by the OS."""

    def setUp(self):
        self.service = OrderService()
        self.server = make_server(0, self.service, QuietHandler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.service.close)
        self.addCleanup(self.stop)
        self.order = {"sku": "SKU-001", "quantity": 3, "unit_price_cents": 2999}

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def call(self, method, path, body=None, key=None):
        headers = {"Content-Type": "application/json"}
        if key is not None:
            headers["Idempotency-Key"] = key
        data = body if isinstance(body, bytes) else (None if body is None else json.dumps(body).encode())
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, json.loads(response.read()), response.headers
        except urllib.error.HTTPError as error:
            with error:
                return error.code, json.loads(error.read()), error.headers

    def test_health_check_and_security_header(self):
        status, body, headers = self.call("GET", "/health")
        self.assertEqual((status, body), (200, {"status": "ok", "sample": True}))
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertTrue(headers["Content-Type"].startswith("application/json"))

    def test_create_replay_and_conflict_over_http(self):
        status, created, _ = self.call("POST", "/v1/orders", self.order, key="demo-001")
        self.assertEqual((status, created["amount_cents"], created["replayed"]), (201, 8997, False))
        status, repeated, _ = self.call("POST", "/v1/orders", self.order, key="demo-001")
        self.assertEqual((status, repeated["replayed"], repeated["id"]), (200, True, created["id"]))
        status, _, _ = self.call("POST", "/v1/orders", {**self.order, "quantity": 4}, key="demo-001")
        self.assertEqual(status, 409)
        status, second, _ = self.call("POST", "/v1/orders", self.order, key="demo-002")
        self.assertEqual((status, second["id"] != created["id"]), (201, True))
        self.assertEqual(self.service.count(), 2)

    def test_rejects_bad_requests_without_creating_orders(self):
        cases = [
            ("missing idempotency key", self.order, None, 400),
            ("key with a space", self.order, "bad key", 400),
            ("invalid payload", {**self.order, "quantity": 0}, "key-a", 400),
            ("not json", b"{nope", "key-b", 400),
            ("empty body", b"", "key-c", 400),
        ]
        for label, body, key, expected in cases:
            with self.subTest(label):
                self.assertEqual(self.call("POST", "/v1/orders", body, key=key)[0], expected)
        self.assertEqual(self.service.count(), 0)

    def test_oversized_declared_body_is_413(self):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        self.addCleanup(connection.close)
        connection.putrequest("POST", "/v1/orders")
        connection.putheader("Idempotency-Key", "key-big")
        connection.putheader("Content-Length", str(MAX_BODY_BYTES + 1))
        connection.endheaders()
        response = connection.getresponse()
        self.assertEqual(response.status, 413)
        response.read()

    def test_unknown_paths_are_404(self):
        self.assertEqual(self.call("GET", "/nope")[0], 404)
        self.assertEqual(self.call("POST", "/v1/nope", self.order, key="key-d")[0], 404)


class TestOrderService(unittest.TestCase):
    def setUp(self):
        self.s = OrderService()
        self.addCleanup(self.s.close)
        self.order = {"sku": "SKU-001", "quantity": 3, "unit_price_cents": 2999}

    def test_create_replay_and_conflict(self):
        code, created = self.s.submit("key-1", self.order)
        self.assertEqual(code, 201)
        self.assertEqual(created["amount_cents"], 8997)
        code, repeated = self.s.submit("key-1", dict(reversed(list(self.order.items()))))
        self.assertEqual(code, 200)
        self.assertTrue(repeated["replayed"])
        self.assertEqual(repeated["id"], created["id"])
        self.assertEqual(self.s.submit("key-1", {**self.order, "quantity": 4})[0], 409)
        self.assertEqual(self.s.count(), 1)

    def test_validates_input(self):
        for body in [{}, [], None, {"sku": "BAD", "quantity": True, "unit_price_cents": 1},
                     {"sku": "BAD", "quantity": 0, "unit_price_cents": 1},
                     {"sku": "BAD", "quantity": 1, "unit_price_cents": -1}]:
            with self.subTest(body=body):
                self.assertEqual(self.s.submit("key-2", body)[0], 400)
        self.assertEqual(self.s.submit("space key", self.order)[0], 400)
        self.assertEqual(self.s.count(), 0)

    def test_concurrent_replay_is_at_most_once(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            responses = list(pool.map(lambda _: self.s.submit("same-key", self.order), range(40)))
        self.assertEqual(sum(status == 201 for status, _ in responses), 1)
        self.assertEqual(sum(status == 200 for status, _ in responses), 39)
        self.assertEqual(self.s.count(), 1)

if __name__ == "__main__":
    unittest.main()
