# -*- coding: utf-8 -*-
"""
Catalog of n8n node types, default parameter schemas, and metadata.
Provides accessible descriptions and sensible defaults for screen reader users.
"""

from typing import Dict, Any, List, Optional


NODE_CATEGORIES = [
    "Triggers",
    "Actions & HTTP",
    "Logic & Flow Control",
    "Data Transformation",
    "AI & LLM Services",
    "Messaging & Notifications",
    "Databases & Storage"
]

NODE_DEFINITIONS: Dict[str, Dict[str, Any]] = {
    # ------------------ TRIGGERS ------------------
    "n8n-nodes-base.scheduleTrigger": {
        "name": "Schedule Trigger",
        "category": "Triggers",
        "description": "Triggers the workflow at scheduled intervals or specified times (cron).",
        "typeVersion": 1.2,
        "defaultParameters": {
            "rule": {
                "interval": [{"field": "hours", "hoursInterval": 1}]
            }
        },
        "fields": [
            {"key": "interval_type", "label": "Interval Type", "type": "choice", "choices": ["hours", "minutes", "days", "cronExpression"], "default": "hours"},
            {"key": "interval_value", "label": "Interval Value (number or cron string)", "type": "string", "default": "1"}
        ],
        "outputs": 1,
        "inputs": 0
    },
    "n8n-nodes-base.webhook": {
        "name": "Webhook Trigger",
        "category": "Triggers",
        "description": "Starts workflow upon receiving an HTTP GET, POST, or PUT request from an external service.",
        "typeVersion": 2.0,
        "defaultParameters": {
            "httpMethod": "POST",
            "path": "webhook-endpoint",
            "responseMode": "onReceived",
            "responseData": "allEntries"
        },
        "fields": [
            {"key": "httpMethod", "label": "HTTP Method", "type": "choice", "choices": ["GET", "POST", "PUT", "DELETE", "PATCH"], "default": "POST"},
            {"key": "path", "label": "Webhook URL Path", "type": "string", "default": "webhook-endpoint"},
            {"key": "responseMode", "label": "Response Mode", "type": "choice", "choices": ["onReceived", "lastNode", "responseNode"], "default": "onReceived"}
        ],
        "outputs": 1,
        "inputs": 0
    },
    "n8n-nodes-base.manualTrigger": {
        "name": "Manual / Test Trigger",
        "category": "Triggers",
        "description": "Trigger used when testing workflow runs manually from NVDA.",
        "typeVersion": 1.0,
        "defaultParameters": {},
        "fields": [],
        "outputs": 1,
        "inputs": 0
    },
    "n8n-nodes-base.errorTrigger": {
        "name": "Error Trigger",
        "category": "Triggers",
        "description": "Triggers automatically when an error occurs in another monitored workflow.",
        "typeVersion": 1.0,
        "defaultParameters": {},
        "fields": [],
        "outputs": 1,
        "inputs": 0
    },

    # ------------------ ACTIONS & HTTP ------------------
    "n8n-nodes-base.httpRequest": {
        "name": "HTTP Request",
        "category": "Actions & HTTP",
        "description": "Makes custom HTTP requests to any REST API endpoint with headers, query params, and JSON body.",
        "typeVersion": 4.2,
        "defaultParameters": {
            "method": "GET",
            "url": "https://api.example.com/data",
            "sendHeaders": False,
            "sendBody": False
        },
        "fields": [
            {"key": "method", "label": "HTTP Method", "type": "choice", "choices": ["GET", "POST", "PUT", "DELETE", "PATCH"], "default": "GET"},
            {"key": "url", "label": "API Request URL", "type": "string", "default": "https://api.example.com/data"},
            {"key": "authentication", "label": "Authentication", "type": "choice", "choices": ["none", "genericCredentialType", "predefinedCredentialType"], "default": "none"},
            {"key": "bodyParametersJson", "label": "JSON Body (for POST/PUT)", "type": "text", "default": "{\n  \"key\": \"value\"\n}"}
        ],
        "outputs": 1,
        "inputs": 1
    },
    "n8n-nodes-base.respondToWebhook": {
        "name": "Respond to Webhook",
        "category": "Actions & HTTP",
        "description": "Sends back a custom HTTP response body, status code, and headers to the calling webhook client.",
        "typeVersion": 1.1,
        "defaultParameters": {
            "respondWith": "json",
            "responseBody": "{\n  \"status\": \"success\"\n}",
            "options": {"responseCode": 200}
        },
        "fields": [
            {"key": "respondWith", "label": "Response Format", "type": "choice", "choices": ["json", "text", "binary", "noData"], "default": "json"},
            {"key": "responseBody", "label": "Response Content", "type": "text", "default": "{\n  \"status\": \"success\"\n}"},
            {"key": "responseCode", "label": "HTTP Status Code", "type": "string", "default": "200"}
        ],
        "outputs": 1,
        "inputs": 1
    },
    "n8n-nodes-base.executeCommand": {
        "name": "Execute Command",
        "category": "Actions & HTTP",
        "description": "Executes shell / command line commands on the host machine running n8n.",
        "typeVersion": 1.0,
        "defaultParameters": {
            "command": "echo Hello from n8n"
        },
        "fields": [
            {"key": "command", "label": "Terminal Command", "type": "string", "default": "echo Hello from n8n"}
        ],
        "outputs": 1,
        "inputs": 1
    },

    # ------------------ DATA TRANSFORMATION ------------------
    "n8n-nodes-base.set": {
        "name": "Edit Fields (Set)",
        "category": "Data Transformation",
        "description": "Sets, renames, modifies, or removes JSON properties on items passing through the workflow.",
        "typeVersion": 3.4,
        "defaultParameters": {
            "mode": "manual",
            "fields": {
                "values": [
                    {"name": "status", "stringValue": "processed"},
                    {"name": "timestamp", "stringValue": "={{ $now.toISO() }}"}
                ]
            },
            "options": {}
        },
        "fields": [
            {"key": "mode", "label": "Mode", "type": "choice", "choices": ["manual", "rawJson"], "default": "manual"},
            {"key": "rawJson", "label": "Raw JSON / Expressions", "type": "text", "default": "{\n  \"status\": \"processed\",\n  \"timestamp\": \"={{ $now.toISO() }}\"\n}"}
        ],
        "outputs": 1,
        "inputs": 1
    },
    "n8n-nodes-base.code": {
        "name": "Code (JavaScript / Python)",
        "category": "Data Transformation",
        "description": "Runs custom JavaScript or Python code for custom data transformations and business logic.",
        "typeVersion": 2.0,
        "defaultParameters": {
            "language": "javaScript",
            "jsCode": "// Access input items with $input.all()\nconst items = $input.all();\nreturn items.map(item => ({\n  json: {\n    ...item.json,\n    processedAt: new Date().toISOString()\n  }\n}));"
        },
        "fields": [
            {"key": "language", "label": "Language", "type": "choice", "choices": ["javaScript", "python"], "default": "javaScript"},
            {"key": "code", "label": "Source Code", "type": "text", "default": "return $input.all();"}
        ],
        "outputs": 1,
        "inputs": 1
    },
    "n8n-nodes-base.itemLists": {
        "name": "Item Lists / Split in Batches",
        "category": "Data Transformation",
        "description": "Splits array items into individual rows, batches, or aggregates items into lists.",
        "typeVersion": 3.0,
        "defaultParameters": {
            "operation": "splitIntoItems",
            "fieldToSplitOut": "data"
        },
        "fields": [
            {"key": "operation", "label": "Operation", "type": "choice", "choices": ["splitIntoItems", "aggregateItems", "concatenateItems", "sort", "limit"], "default": "splitIntoItems"},
            {"key": "fieldToSplitOut", "label": "Target Array Field Name", "type": "string", "default": "data"}
        ],
        "outputs": 1,
        "inputs": 1
    },

    # ------------------ LOGIC & FLOW CONTROL ------------------
    "n8n-nodes-base.if": {
        "name": "If Condition",
        "category": "Logic & Flow Control",
        "description": "Branches workflow execution into True (output 0) and False (output 1) paths based on conditions.",
        "typeVersion": 2.0,
        "defaultParameters": {
            "conditions": {
                "options": {"caseSensitive": True, "leftValue": ""},
                "conditions": [
                    {
                        "leftValue": "={{ $json.status }}",
                        "rightValue": "success",
                        "operator": {
                            "type": "string",
                            "operation": "equals"
                        }
                    }
                ],
                "combinator": "and"
            }
        },
        "fields": [
            {"key": "leftValue", "label": "Left Expression (e.g. {{ $json.status }})", "type": "string", "default": "={{ $json.status }}"},
            {"key": "operation", "label": "Comparison Operator", "type": "choice", "choices": ["equals", "notEquals", "contains", "greaterThan", "lessThan", "isEmpty", "isNotEmpty"], "default": "equals"},
            {"key": "rightValue", "label": "Right Value", "type": "string", "default": "success"}
        ],
        "outputs": 2, # Output 0: True, Output 1: False
        "inputs": 1
    },
    "n8n-nodes-base.filter": {
        "name": "Filter",
        "category": "Logic & Flow Control",
        "description": "Filters input items, letting only items that match specified criteria continue down the pipeline.",
        "typeVersion": 2.0,
        "defaultParameters": {
            "conditions": {
                "conditions": [
                    {
                        "leftValue": "={{ $json.active }}",
                        "rightValue": True,
                        "operator": {"type": "boolean", "operation": "equals"}
                    }
                ]
            }
        },
        "fields": [
            {"key": "leftValue", "label": "Item Field Expression", "type": "string", "default": "={{ $json.active }}"},
            {"key": "rightValue", "label": "Expected Value", "type": "string", "default": "true"}
        ],
        "outputs": 1,
        "inputs": 1
    },
    "n8n-nodes-base.wait": {
        "name": "Wait / Delay",
        "category": "Logic & Flow Control",
        "description": "Pauses workflow execution for a designated duration or until a webhook callback is received.",
        "typeVersion": 1.1,
        "defaultParameters": {
            "resume": "afterTimeInterval",
            "amount": 5,
            "unit": "seconds"
        },
        "fields": [
            {"key": "resume", "label": "Resume Condition", "type": "choice", "choices": ["afterTimeInterval", "atSpecifiedTime", "webhook"], "default": "afterTimeInterval"},
            {"key": "amount", "label": "Duration Amount", "type": "string", "default": "5"},
            {"key": "unit", "label": "Unit", "type": "choice", "choices": ["seconds", "minutes", "hours", "days"], "default": "seconds"}
        ],
        "outputs": 1,
        "inputs": 1
    },

    # ------------------ AI & LLM SERVICES ------------------
    "@n8n/n8n-nodes-langchain.agent": {
        "name": "AI Agent (LangChain)",
        "category": "AI & LLM Services",
        "description": "Autonomous AI agent that reasons, uses tools, and answers complex queries via LLMs.",
        "typeVersion": 1.7,
        "defaultParameters": {
            "promptType": "define",
            "text": "={{ $json.query }}"
        },
        "fields": [
            {"key": "text", "label": "User Query / Prompt Expression", "type": "string", "default": "={{ $json.query }}"},
            {"key": "systemPrompt", "label": "System Instructions", "type": "text", "default": "You are a helpful and accessible assistant."}
        ],
        "outputs": 1,
        "inputs": 1
    },
    "@n8n/n8n-nodes-langchain.openAi": {
        "name": "OpenAI / ChatGPT Model",
        "category": "AI & LLM Services",
        "description": "Generates text, completions, summaries, or structured extraction via OpenAI GPT-4o / GPT-3.5.",
        "typeVersion": 1.4,
        "defaultParameters": {
            "model": "gpt-4o",
            "options": {"temperature": 0.7}
        },
        "fields": [
            {"key": "model", "label": "Model Name", "type": "choice", "choices": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"], "default": "gpt-4o"},
            {"key": "temperature", "label": "Temperature (0.0 to 1.0)", "type": "string", "default": "0.7"}
        ],
        "outputs": 1,
        "inputs": 1
    },

    # ------------------ MESSAGING & NOTIFICATIONS ------------------
    "n8n-nodes-base.telegram": {
        "name": "Telegram Bot",
        "category": "Messaging & Notifications",
        "description": "Sends messages, documents, alerts, or media to Telegram channels and chats.",
        "typeVersion": 1.2,
        "defaultParameters": {
            "operation": "sendMessage",
            "chatId": "",
            "text": "Alert: Workflow finished successfully."
        },
        "fields": [
            {"key": "chatId", "label": "Telegram Chat ID / Channel Name", "type": "string", "default": ""},
            {"key": "text", "label": "Message Text", "type": "text", "default": "Alert: Notification from n8n."}
        ],
        "outputs": 1,
        "inputs": 1
    },
    "n8n-nodes-base.discord": {
        "name": "Discord Webhook / Bot",
        "category": "Messaging & Notifications",
        "description": "Posts automated notifications, rich embeds, or messages into Discord channels.",
        "typeVersion": 2.0,
        "defaultParameters": {
            "webhookUri": "",
            "content": "Notification from Accessible n8n"
        },
        "fields": [
            {"key": "webhookUri", "label": "Discord Webhook URL", "type": "string", "default": ""},
            {"key": "content", "label": "Message Content", "type": "text", "default": "Workflow completed successfully."}
        ],
        "outputs": 1,
        "inputs": 1
    },
    "n8n-nodes-base.emailSend": {
        "name": "Send Email (SMTP)",
        "category": "Messaging & Notifications",
        "description": "Sends emails with custom HTML/plain text body and file attachments via SMTP.",
        "typeVersion": 2.1,
        "defaultParameters": {
            "toEmail": "user@example.com",
            "subject": "n8n Notification",
            "text": "Automated email from n8n workflow."
        },
        "fields": [
            {"key": "toEmail", "label": "Recipient Email (To)", "type": "string", "default": "user@example.com"},
            {"key": "subject", "label": "Email Subject", "type": "string", "default": "n8n Notification"},
            {"key": "text", "label": "Email Plain Text Body", "type": "text", "default": "Automated workflow notification."}
        ],
        "outputs": 1,
        "inputs": 1
    }
}


def get_nodes_by_category(category: str) -> List[Dict[str, Any]]:
    """Return all node definitions belonging to a specific category."""
    res = []
    for node_type, info in NODE_DEFINITIONS.items():
        if info.get("category") == category:
            item = dict(info)
            item["node_type"] = node_type
            res.append(item)
    return res


def get_node_definition(node_type: str) -> Optional[Dict[str, Any]]:
    """Retrieve definition for a specific node type, or return generic schema."""
    if node_type in NODE_DEFINITIONS:
        return NODE_DEFINITIONS[node_type]

    # Fallback generic node definition
    base_name = node_type.split(".")[-1]
    return {
        "name": base_name,
        "category": "Custom / Community",
        "description": f"Node type: {node_type}",
        "typeVersion": 1.0,
        "defaultParameters": {},
        "fields": [
            {"key": "rawParametersJson", "label": "Raw Node Parameters (JSON)", "type": "text", "default": "{}"}
        ],
        "outputs": 1,
        "inputs": 1
    }
