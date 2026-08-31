# -*- coding: utf-8 -*-
"""Unit tests for CredentialHub and API Service Management."""

import unittest
import sys
import os
import tempfile
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "addon", "globalPlugins", "accessible_n8n")))

from credential_hub import CredentialHub, API_SERVICE_PROFILES


class TestCredentialHub(unittest.TestCase):

    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.temp_file.close()
        self.hub = CredentialHub(storage_path=self.temp_file.name)

    def tearDown(self):
        if os.path.exists(self.temp_file.name):
            try:
                os.remove(self.temp_file.name)
            except Exception:
                pass

    def test_n8n_instance_settings(self):
        self.hub.set_n8n_instance("http://127.0.0.1:5678", "secret-test-api-key")
        self.assertEqual(self.hub.get_n8n_url(), "http://127.0.0.1:5678")
        self.assertEqual(self.hub.get_n8n_api_key(), "secret-test-api-key")

    def test_third_party_service_credential(self):
        self.hub.set_service_credential("openai", {"api_key": "sk-1234567890"})
        cred = self.hub.get_service_credential("openai")
        self.assertEqual(cred.get("api_key"), "sk-1234567890")

        # Test listing services with configured status
        services = self.hub.list_all_services()
        openai_svc = next((s for s in services if s["id"] == "openai"), None)
        self.assertIsNotNone(openai_svc)
        self.assertTrue(openai_svc["is_configured"])

    def test_export_and_import(self):
        self.hub.set_service_credential("gemini", {"api_key": "AIzaSyTestKey"})
        export_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        export_file.close()

        try:
            self.hub.export_config(export_file.name, include_secrets=True)
            # Create fresh hub and import
            new_hub_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
            new_hub_file.close()
            new_hub = CredentialHub(storage_path=new_hub_file.name)
            new_hub.import_config(export_file.name)

            self.assertEqual(new_hub.get_service_credential("gemini").get("api_key"), "AIzaSyTestKey")
            os.remove(new_hub_file.name)
        finally:
            if os.path.exists(export_file.name):
                os.remove(export_file.name)


if __name__ == "__main__":
    unittest.main()
