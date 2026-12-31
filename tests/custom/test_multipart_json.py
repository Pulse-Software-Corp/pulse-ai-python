"""Offline regression tests for JSON parts on the minimum supported HTTPX."""
import asyncio
import json
import unittest
from email import policy
from email.parser import BytesParser

import httpx

from pulse import AsyncPulse, Pulse

URL = "https://example.org/invoice.pdf"
MODEL = {"model": "ultra-2"}
CASES = [
    ("parse", {"file_url": URL}),
    ("parse", {"file_url": URL, "config": MODEL}),
    ("parse", {"file_url": URL, "async_": True}),
    ("parse", {"file": ("invoice.pdf", b"%PDF-test"), "async_": False}),
    ("classify", {"file_url": URL, "config": {"classifications": [{"name": "Facturé"}]}, "async_": True}),
    ("pipeline", {"file_url": URL, "config": {"step": {"type": "parse", "config": MODEL}}}),
    ("batch", {"file_urls": [URL, URL + "?page=2"], "config": MODEL}),
    ("batch", {"folder_url": "s3://example/invoices/", "max_depth": 2}),
]


class TestMultipart(unittest.TestCase):
    def check_request(self, request, fields, resource):
        header = "Content-Type: " + request.headers["content-type"] + "\r\n\r\n"
        message = BytesParser(policy=policy.default).parsebytes(header.encode() + request.content)
        parts = list(message.iter_parts())
        self.assertCountEqual(
            [part.get_param("name", header="content-disposition") for part in parts],
            ["async" if key == "async_" else key for key in fields],
        )
        for part in parts:
            key = part.get_param("name", header="content-disposition")
            data = part.get_payload(decode=True)
            if key == "file":
                self.assertEqual(part.get_filename(), fields[key][0])
                self.assertEqual(data, fields[key][1])
            elif key in ("file_url", "folder_url"):
                self.assertEqual(data.decode(), fields[key])
            else:
                self.assertEqual(part.get_content_type(), "application/json")
                self.assertIsNone(part.get_filename())
                self.assertEqual(json.loads(data), fields["async_" if key == "async" else key])
        return httpx.Response(202, json={resource + "_id": "test", "created_at": "2026-01-01T00:00:00Z"})

    def test_sync(self):
        for resource, fields in CASES:
            with self.subTest(resource=resource, fields=fields):
                transport = httpx.MockTransport(lambda req: self.check_request(req, fields, resource))
                with httpx.Client(transport=transport) as http:
                    client = Pulse(api_key="offline", httpx_client=http)
                    endpoint = client.parse.batch if resource == "batch" else getattr(client, resource)
                    result = endpoint.run(**fields)
                    self.assertEqual(getattr(result, resource + "_id"), "test")

    def test_async(self):
        async def run(resource, fields):
            async def handle(req):
                return self.check_request(req, fields, resource)

            async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as http:
                client = AsyncPulse(api_key="offline", httpx_client=http)
                endpoint = client.parse.batch if resource == "batch" else getattr(client, resource)
                result = await endpoint.run(**fields)
                self.assertEqual(getattr(result, resource + "_id"), "test")

        for resource, fields in CASES:
            with self.subTest(resource=resource, fields=fields):
                asyncio.run(run(resource, fields))


if __name__ == "__main__":
    unittest.main()
