#!/usr/bin/env python3
"""Security, SSRF, XSS, Host/Origin, Body Cap & Real-Pipeline Verification Tests."""

from __future__ import annotations

import http.client
import json
import threading
import time
import unittest
from http.server import ThreadingHTTPServer

from deepsearch_research_agent.crawler import WebCrawler
from deepsearch_research_agent.evidence_graph import EvidenceGraph
from deepsearch_research_agent.mcp_server import (
    SERVER_VERSION,
    deepsearch_execute,
    deepsearch_export_report,
    deepsearch_fetch,
)
from deepsearch_research_agent.report_engine import SVGChartGenerator
from deepsearch_research_agent.ui_server import DeepSearchRequestHandler
from deepsearch_research_agent.url_guard import SSRFBlockedError, validate_fetch_url


class TestSecurityAndSSRF(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), DeepSearchRequestHandler)
        cls.port = cls.server.server_port
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        time.sleep(0.05)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def _raw_request(self, method: str, path: str, body: bytes = b"", headers: dict | None = None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        req_headers = {"Host": f"127.0.0.1:{self.port}"}
        if headers:
            req_headers.update(headers)
        try:
            conn.request(method, path, body=body if body else None, headers=req_headers)
            resp = conn.getresponse()
            data = resp.read()
            hdrs = {k.lower(): v for k, v in resp.getheaders()}
            return resp.status, hdrs, data
        except (BrokenPipeError, ConnectionResetError):
            # Server may close socket early after sending 413 on huge upload
            resp = conn.getresponse()
            data = resp.read()
            hdrs = {k.lower(): v for k, v in resp.getheaders()}
            return resp.status, hdrs, data
        finally:
            conn.close()

    def test_host_dns_rebinding_blocked_403(self):
        status, hdrs, body = self._raw_request("GET", "/health", headers={"Host": "evil.example.invalid"})
        self.assertEqual(status, 403)
        self.assertIn("application/json", hdrs.get("content-type", ""))
        self.assertEqual(hdrs.get("x-frame-options"), "SAMEORIGIN")
        self.assertEqual(hdrs.get("x-content-type-options"), "nosniff")
        self.assertEqual(hdrs.get("referrer-policy"), "strict-origin-when-cross-origin")
        self.assertIn("default-src 'self'", hdrs.get("content-security-policy", ""))
        self.assertIn("error", json.loads(body.decode("utf-8")))

    def test_security_headers_and_head_endpoints(self):
        for ep in ("/", "/health", "/api/health", "/api/stats"):
            status, hdrs, body = self._raw_request("HEAD", ep)
            self.assertEqual(status, 200, ep)
            self.assertEqual(body, b"", ep)
            self.assertEqual(hdrs.get("x-frame-options"), "SAMEORIGIN")
            self.assertEqual(hdrs.get("x-content-type-options"), "nosniff")
            self.assertEqual(hdrs.get("referrer-policy"), "strict-origin-when-cross-origin")
            self.assertIn("frame-ancestors 'self' http://127.0.0.1:* http://localhost:*", hdrs.get("content-security-policy", ""))
            self.assertEqual(hdrs.get("vary"), "Origin")

    def test_cors_exact_port_and_port_suffix_blocked(self):
        spoof_origin = f"http://127.0.0.1:{self.port}0"
        evil_origin = "https://evil.example.invalid"

        for bad in (spoof_origin, evil_origin, "http://127.0.0.1:8080", "http://localhost:9000"):
            st_opt, h_opt, _ = self._raw_request("OPTIONS", "/api/plan", headers={"Origin": bad})
            self.assertEqual(st_opt, 403, bad)
            self.assertIsNone(h_opt.get("access-control-allow-origin"))

            st_post, h_post, _ = self._raw_request(
                "POST",
                "/api/plan",
                body=json.dumps({"topic": "test"}).encode("utf-8"),
                headers={"Origin": bad, "Content-Type": "application/json"},
            )
            self.assertEqual(st_post, 403, bad)
            self.assertIsNone(h_post.get("access-control-allow-origin"))

            st_get, h_get, _ = self._raw_request("GET", "/health", headers={"Origin": bad})
            self.assertEqual(st_get, 200)
            self.assertIsNone(h_get.get("access-control-allow-origin"))
            self.assertEqual(h_get.get("vary"), "Origin")

        # Studio :3000 origin is allowed
        st_studio, h_studio, _ = self._raw_request(
            "OPTIONS", "/api/research", headers={"Origin": "http://127.0.0.1:3000"}
        )
        self.assertEqual(st_studio, 204)
        self.assertEqual(h_studio.get("access-control-allow-origin"), "http://127.0.0.1:3000")

    def test_traversal_directory_and_404_json(self):
        for p in ("/../package.json", "/%2e%2e/package.json", "/assets/", "/assets"):
            status, hdrs, body = self._raw_request("GET", p)
            self.assertEqual(status, 403, p)
            self.assertIn("application/json", hdrs.get("content-type", ""))
            self.assertIn("error", json.loads(body.decode("utf-8")))

        st_404, h_404, b_404 = self._raw_request("GET", "/does-not-exist-xyz")
        self.assertEqual(st_404, 404)
        self.assertIn("application/json", h_404.get("content-type", ""))
        self.assertIn("error", json.loads(b_404.decode("utf-8")))

    def test_post_body_cap_1mib_413_and_topic_length_cap(self):
        # 1.2 MiB payload -> 413 Payload Too Large
        big_payload = b'{"topic":"' + (b"a" * (1200 * 1024)) + b'"}'
        status, hdrs, body = self._raw_request(
            "POST",
            "/api/plan",
            body=big_payload,
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(status, 413)
        self.assertIn("application/json", hdrs.get("content-type", ""))
        self.assertIn("error", json.loads(body.decode("utf-8")))

        # Topic > 500 chars -> 400 Bad Request
        long_topic = json.dumps({"topic": "x" * 501}).encode("utf-8")
        st_400, _, b_400 = self._raw_request(
            "POST",
            "/api/plan",
            body=long_topic,
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(st_400, 400)
        self.assertIn("500", json.loads(b_400.decode("utf-8"))["error"])

    def test_ssrf_and_file_scheme_blocked_everywhere(self):
        for blocked_url in (
            f"http://127.0.0.1:{self.port}/health",
            "http://localhost:8122/health",
            "http://169.254.169.254/latest/meta-data/",
            "http://10.0.0.1/admin",
            "http://192.168.1.1/",
            "http://100.64.0.1/",
            "http://[::1]:8122/health",
        ):
            with self.assertRaises(SSRFBlockedError, msg=blocked_url):
                validate_fetch_url(blocked_url)
            st, _, body = self._raw_request(
                "POST",
                "/api/fetch",
                body=json.dumps({"url": blocked_url}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            self.assertEqual(st, 403, blocked_url)

        for bad_scheme in ("file:///etc/hostname", "ftp://example.com/a", "javascript:alert(1)"):
            with self.assertRaises(ValueError, msg=bad_scheme):
                deepsearch_fetch(bad_scheme)
            st, _, _ = self._raw_request(
                "POST",
                "/api/fetch",
                body=json.dumps({"url": bad_scheme}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            self.assertEqual(st, 400, bad_scheme)

        crawler = WebCrawler()
        cr = crawler.fetch("file:///etc/hostname")
        self.assertEqual(cr.text, "")
        self.assertIsNotNone(cr.error)

    def test_http_export_rejects_remote_output_path(self):
        payload = {
            "report": {"topic": "Test", "executive_summary": "Summary"},
            "format": "markdown",
            "output_path": "/tmp/pwned-via-http.md",
        }
        status, _, body = self._raw_request(
            "POST",
            "/api/export",
            body=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(status, 403)
        self.assertIn("output_path", json.loads(body.decode("utf-8"))["error"])

        # MCP helper also blocks path traversal and system paths
        with self.assertRaises(PermissionError):
            deepsearch_export_report({"topic": "X"}, output_path="/etc/evil.md")
        with self.assertRaises(PermissionError):
            deepsearch_export_report({"topic": "X"}, output_path="../escape.md")

    def test_content_disposition_header_sanitization(self):
        payload = {
            "report": {"topic": 'evil"\r\nX-Injected: pwn'},
            "topic": 'evil"\r\nX-Injected: pwn',
        }
        status, hdrs, _ = self._raw_request(
            "POST",
            "/api/export-bundle",
            body=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(status, 200)
        self.assertIsNone(hdrs.get("x-injected"))
        cd = hdrs.get("content-disposition", "")
        self.assertNotIn("\r", cd)
        self.assertNotIn("\n", cd)
        self.assertRegex(cd, r'^attachment; filename="deepsearch-[a-z0-9_-]+-bundle\.zip"$')

    def test_svg_and_html_xss_escaped_and_javascript_href_blocked(self):
        xss = '<script>alert(1)</script>'

        # 1. EvidenceGraph SVG via HTTP API
        st, _, body = self._raw_request(
            "POST",
            "/api/evidence-graph",
            body=json.dumps({
                "nodes": [
                    {"id": "n1", "node_type": xss, "label": xss},
                    {"id": "n2", "node_type": "claim", "label": "Safe"},
                ],
                "edges": [{"source": "n1", "target": "n2", "relation": xss}],
                "include_svg": True,
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(st, 200)
        svg = json.loads(body.decode("utf-8"))["svg"]
        self.assertNotIn("<script>", svg.lower())

        # 2. SVGChartGenerator bar/radar/donut
        bar = SVGChartGenerator.render_bar_chart([(xss, 42.0)], title=xss)
        radar = SVGChartGenerator.render_radar_chart([(xss, 80.0), ("B", 70.0), ("C", 90.0)], title=xss)
        donut = SVGChartGenerator.render_donut_chart([(xss, 3.0, "#34d399")], title=xss)
        for chart in (bar, radar, donut):
            self.assertNotIn("<script>", chart.lower())

        # 3. HTML export escapes metrics/confidence/source_id and strips javascript: href
        html_out = deepsearch_export_report(
            {
                "topic": xss,
                "executive_summary": xss,
                "metrics": {"sources_analyzed": xss, "confidence_score": 0.9, "verification_rate": 0.9},
                "corroboration_matrix": {"confidence_level": xss},
                "sources": [{"source_id": xss, "title": xss, "url": "javascript:alert(1)", "snippet": xss}],
            },
            format="html",
        )["content"]
        self.assertNotIn("<script>", html_out.lower())
        self.assertNotIn("javascript:alert", html_out.lower())
        self.assertIn('href="#"', html_out)

    def test_real_five_stage_pipeline_no_archive_org_fabrication(self):
        res = deepsearch_execute("eBPF XDP Zero-Trust Networking", depth="quick", format="json", max_sources=4)
        serialized = json.dumps(res)
        self.assertNotIn("research.archive.org", serialized)
        self.assertEqual(res["pipeline_mode"], "deterministic_local_corpus")
        self.assertIn("evidence_graph", res)
        self.assertIn("contradictions", res)
        self.assertIn("bibtex", res)
        self.assertIn("@", res["bibtex"])
        self.assertEqual(SERVER_VERSION, "2.6.0")


if __name__ == "__main__":
    unittest.main()
