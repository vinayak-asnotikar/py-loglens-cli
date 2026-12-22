import unittest
from loglens.analyzer import analyze_lines, render_markdown


class TestLogLens(unittest.TestCase):
    def test_parses_mixed_clf_and_jsonl(self):
        lines = [
            '10.0.0.1 - - [22/Dec/2026:10:00:00 +0300] "GET /home?ref=1 HTTP/1.1" 200 500',
            '{"method":"POST","path":"/api/pay","status":500,"latency_ms":250.0}',
            '{"method":"GET","path":"/home","status":200,"latency_ms":20.0}',
            "corrupted log line",
        ]
        res = analyze_lines(lines, top_n=3)
        self.assertEqual(res["total_requests"], 3)
        self.assertEqual(res["skipped_lines"], 1)
        self.assertEqual(res["status_buckets"]["2xx"], 2)
        self.assertEqual(res["status_buckets"]["5xx"], 1)
        self.assertEqual(res["latency_ms"]["p95"], 250.0)
        self.assertEqual(res["top_endpoints"][0], ("GET /home", 2))
        md = render_markdown(res)
        self.assertIn("LogLens Summary", md)


if __name__ == "__main__":
    unittest.main()
