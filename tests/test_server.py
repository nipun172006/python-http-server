import os
import socket
import unittest

import server


class RequestParsingTests(unittest.TestCase):
    def test_parses_request_line_headers_and_body(self):
        request = (
            b"POST /upload HTTP/1.1\r\n"
            b"Host: 127.0.0.1:8080\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: 7\r\n\r\n"
            b'{"x":1}'
        )

        method, path, version, headers, body = server.parse_request(request)

        self.assertEqual((method, path, version), ("POST", "/upload", "HTTP/1.1"))
        self.assertEqual(headers["Content-Type"], "application/json")
        self.assertEqual(body, b'{"x":1}')

    def test_rejects_request_without_header_terminator(self):
        with self.assertRaises(ValueError):
            server.parse_request(b"GET / HTTP/1.1\r\nHost: localhost")


class RoutingAndHeaderTests(unittest.TestCase):
    def test_resolves_home_page_inside_resource_root(self):
        path, error = server.resolve_request_path("/")

        self.assertIsNone(error)
        self.assertEqual(os.path.basename(path), "index.html")

    def test_rejects_parent_directory_traversal(self):
        path, error = server.resolve_request_path("/../server.py")

        self.assertIsNone(path)
        self.assertEqual(error, 403)

    def test_missing_resource_returns_not_found(self):
        path, error = server.resolve_request_path("/does-not-exist.html")

        self.assertIsNone(path)
        self.assertEqual(error, 404)

    def test_html_is_rendered_and_images_are_downloaded(self):
        html_headers, html_error = server.get_content_headers_for_path("index.html")
        image_headers, image_error = server.get_content_headers_for_path("logo.png")

        self.assertIsNone(html_error)
        self.assertEqual(html_headers["Content-Type"], "text/html; charset=utf-8")
        self.assertIsNone(image_error)
        self.assertEqual(image_headers["Content-Type"], "application/octet-stream")
        self.assertIn("attachment", image_headers["Content-Disposition"])

    def test_host_validation_accepts_configured_local_host(self):
        original_host, original_port = server.CURRENT_HOST, server.CURRENT_PORT
        try:
            server.CURRENT_HOST = "127.0.0.1"
            server.CURRENT_PORT = 8080
            valid, code, _ = server.validate_host_header({"Host": "localhost:8080"})
        finally:
            server.CURRENT_HOST, server.CURRENT_PORT = original_host, original_port

        self.assertTrue(valid)
        self.assertEqual(code, 200)


class ConnectionPolicyTests(unittest.TestCase):
    def test_http_11_defaults_to_keep_alive(self):
        self.assertEqual(server.choose_connection("HTTP/1.1", {}, 1), "keep-alive")

    def test_explicit_close_and_request_limit_close_connection(self):
        self.assertEqual(
            server.choose_connection("HTTP/1.1", {"Connection": "close"}, 1),
            "close",
        )
        self.assertEqual(server.choose_connection("HTTP/1.1", {}, server.KEEPALIVE_MAX), "close")

    def test_response_headers_include_length_and_status(self):
        sender, receiver = socket.socketpair()
        try:
            server.send_headers(
                sender,
                200,
                {"Content-Type": "text/plain"},
                content_length=4,
                connection="close",
            )
            response = receiver.recv(4096).decode("utf-8")
        finally:
            sender.close()
            receiver.close()

        self.assertIn("HTTP/1.1 200 OK", response)
        self.assertIn("Content-Length: 4", response)
        self.assertIn("Connection: close", response)


if __name__ == "__main__":
    unittest.main()
