# -*- coding: utf-8 -*-
"""
Multi-Service API Key and Credential Manager for Accessible n8n.
Manages n8n instance credentials and external third-party API service keys
(OpenAI, Anthropic, Gemini, Telegram, Discord, Slack, GitHub, Custom Bearer tokens).
"""

import os
import json
from typing import Dict, Any, List, Optional

try:
    import globalVars
    NVDA_CONFIG_DIR = globalVars.appArgs.configPath if hasattr(globalVars, "appArgs") else None
except Exception:
    NVDA_CONFIG_DIR = None

DEFAULT_CONFIG_PATH = os.path.join(
    NVDA_CONFIG_DIR or os.path.expanduser("~"),
    "accessible_n8n_config.json"
)

# Supported API Service Profiles
API_SERVICE_PROFILES = [
    {
        "id": "n8n_instance",
        "name": "n8n Instance API",
        "category": "Core Server",
        "fields": [
            {"key": "url", "label": "n8n Base URL", "default": "http://localhost:5678"},
            {"key": "api_key", "label": "n8n API Key", "default": "", "secret": True}
        ]
    },
    {
        "id": "openai",
        "name": "OpenAI API",
        "category": "AI Services",
        "fields": [
            {"key": "api_key", "label": "OpenAI API Key (sk-...)", "default": "", "secret": True},
            {"key": "org_id", "label": "Organization ID (optional)", "default": "", "secret": False}
        ]
    },
    {
        "id": "anthropic",
        "name": "Anthropic Claude API",
        "category": "AI Services",
        "fields": [
            {"key": "api_key", "label": "Anthropic API Key (sk-ant-...)", "default": "", "secret": True}
        ]
    },
    {
        "id": "gemini",
        "name": "Google Gemini / AI Studio API",
        "category": "AI Services",
        "fields": [
            {"key": "api_key", "label": "Gemini API Key (AIzaSy...)", "default": "", "secret": True}
        ]
    },
    {
        "id": "telegram",
        "name": "Telegram Bot API",
        "category": "Messaging",
        "fields": [
            {"key": "bot_token", "label": "Telegram Bot Token", "default": "", "secret": True},
            {"key": "default_chat_id", "label": "Default Chat ID", "default": "", "secret": False}
        ]
    },
    {
        "id": "discord",
        "name": "Discord Webhook",
        "category": "Messaging",
        "fields": [
            {"key": "webhook_url", "label": "Discord Webhook URL", "default": "", "secret": True}
        ]
    },
    {
        "id": "slack",
        "name": "Slack Webhook / Bot Token",
        "category": "Messaging",
        "fields": [
            {"key": "webhook_url", "label": "Slack Webhook URL / Bearer Token", "default": "", "secret": True}
        ]
    },
    {
        "id": "github",
        "name": "GitHub Personal Access Token",
        "category": "Developer Tools",
        "fields": [
            {"key": "token", "label": "GitHub Token (ghp_...)", "default": "", "secret": True}
        ]
    },
    {
        "id": "generic_bearer",
        "name": "Generic REST API Bearer Token",
        "category": "Custom APIs",
        "fields": [
            {"key": "service_name", "label": "Service Name", "default": "MyCustomAPI", "secret": False},
            {"key": "endpoint_base", "label": "Base URL", "default": "https://api.myservice.com/v1", "secret": False},
            {"key": "auth_header", "label": "Header Name", "default": "Authorization", "secret": False},
            {"key": "auth_token", "label": "Token / Key Value", "default": "", "secret": True}
        ]
    }
]


class CredentialHub:
    """Central store for all API services and credentials."""

    def __init__(self, storage_path: Optional[str] = None):
        self.storage_path = storage_path or DEFAULT_CONFIG_PATH
        self.services: Dict[str, Dict[str, Any]] = {}
        self.custom_api_services: List[Dict[str, Any]] = []
        self.load()

    def load(self):
        """Load configured credentials from disk."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.services = data.get("services", {})
                    self.custom_api_services = data.get("custom_api_services", [])
            except Exception:
                self.services = {}
                self.custom_api_services = []
        else:
            self._init_defaults()

    def _init_defaults(self):
        """Initialize with default local n8n instance settings."""
        self.services = {
            "n8n_instance": {
                "url": "http://localhost:5678",
                "api_key": ""
            }
        }
        self.custom_api_services = []

    def save(self):
        """Persist credentials securely to disk."""
        try:
            os.makedirs(os.path.dirname(os.path.abspath(self.storage_path)), exist_ok=True)
            data = {
                "services": self.services,
                "custom_api_services": self.custom_api_services
            }
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving credentials: {e}")

    # n8n Core Instance Accessors
    def get_n8n_url(self) -> str:
        return self.services.get("n8n_instance", {}).get("url", "http://localhost:5678")

    def get_n8n_api_key(self) -> str:
        return self.services.get("n8n_instance", {}).get("api_key", "")

    def set_n8n_instance(self, url: str, api_key: str):
        if "n8n_instance" not in self.services:
            self.services["n8n_instance"] = {}
        self.services["n8n_instance"]["url"] = url.strip()
        self.services["n8n_instance"]["api_key"] = api_key.strip()
        self.save()

    # Service Key Accessors
    def get_service_credential(self, service_id: str) -> Dict[str, Any]:
        return self.services.get(service_id, {})

    def set_service_credential(self, service_id: str, data: Dict[str, Any]):
        self.services[service_id] = data
        self.save()

    def delete_service_credential(self, service_id: str):
        if service_id in self.services:
            del self.services[service_id]
            self.save()

    def list_all_services(self) -> List[Dict[str, Any]]:
        """List all pre-defined service profiles with their configuration state."""
        results = []
        for profile in API_SERVICE_PROFILES:
            item = dict(profile)
            configured_data = self.services.get(profile["id"], {})
            has_keys = any(bool(v) for k, v in configured_data.items() if k != "url")
            item["is_configured"] = has_keys or (profile["id"] == "n8n_instance" and bool(configured_data.get("url")))
            item["current_values"] = configured_data
            results.append(item)
        return results

    def export_config(self, filepath: str, include_secrets: bool = True):
        """Export credential profile definitions for backup or transfer."""
        data_to_export = {
            "services": self.services if include_secrets else {
                k: {fk: ("***" if "key" in fk or "token" in fk or "secret" in fk else fv) for fk, fv in v.items()}
                for k, v in self.services.items()
            },
            "custom_api_services": self.custom_api_services
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data_to_export, f, indent=2)

    def import_config(self, filepath: str):
        """Import credential profiles from backup JSON file."""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.services.update(data.get("services", {}))
            self.custom_api_services.extend(data.get("custom_api_services", []))
            self.save()
