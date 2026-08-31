# -*- coding: utf-8 -*-
"""Unit tests for N8nApiClient."""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "addon", "globalPlugins", "accessible_n8n")))

from api_client import N8nApiClient, N8nApiError


class TestN8nApiClient(unittest.TestCase):

    def setUp(self):
        self.client = N8nApiClient(base_url="http://localhost:5678", api_key="test-key")

    def test_client_init_and_credentials(self):
        self.assertEqual(self.client.base_url, "http://localhost:5678")
        self.assertEqual(self.client.api_key, "test-key")

        self.client.set_credentials("https://n8n.mycompany.com/", "new-key")
        self.assertEqual(self.client.base_url, "https://n8n.mycompany.com")
        self.assertEqual(self.client.api_key, "new-key")

    def test_unreachable_server_handles_gracefully(self):
        bad_client = N8nApiClient(base_url="http://127.0.0.1:59999", timeout=1)
        success, msg = bad_client.test_connection()
        self.assertFalse(success)
        self.assertTrue(len(msg) > 0)


if __name__ == "__main__":
    unittest.main()
