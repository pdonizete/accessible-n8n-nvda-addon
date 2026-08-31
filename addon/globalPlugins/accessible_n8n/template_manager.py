# -*- coding: utf-8 -*-
"""
Workflow Automation Template Hub and Custom Template Creator for Accessible n8n.
Includes comprehensive pre-built automation templates spanning all major n8n workflows,
and allows users to design, save, import, and export custom templates.
"""

import os
import json
import uuid
from typing import Dict, Any, List, Optional

try:
    from .workflow_builder import WorkflowBuilder
except (ImportError, ValueError):
    from workflow_builder import WorkflowBuilder


BUILTIN_TEMPLATES: List[Dict[str, Any]] = [
    {
        "id": "template_scheduled_api_sync",
        "name": "Scheduled API Polling, Filtering & Notification",
        "category": "Scheduled Sync & Polling",
        "description": "Polls an external REST API every hour, filters items matching specific conditions, and sends an automated notification alert.",
        "tags": ["Schedule", "HTTP Request", "Filter", "Notification", "Automation"],
        "workflow": {
            "name": "Scheduled API Polling & Notification",
            "nodes": [
                {
                    "name": "Hourly Schedule",
                    "type": "n8n-nodes-base.scheduleTrigger",
                    "typeVersion": 1.2,
                    "position": [240, 300],
                    "parameters": {
                        "rule": {"interval": [{"field": "hours", "hoursInterval": 1}]}
                    }
                },
                {
                    "name": "Fetch API Data",
                    "type": "n8n-nodes-base.httpRequest",
                    "typeVersion": 4.2,
                    "position": [460, 300],
                    "parameters": {
                        "method": "GET",
                        "url": "https://jsonplaceholder.typicode.com/posts"
                    }
                },
                {
                    "name": "Filter Active Items",
                    "type": "n8n-nodes-base.filter",
                    "typeVersion": 2.0,
                    "position": [680, 300],
                    "parameters": {
                        "conditions": {
                            "conditions": [
                                {
                                    "leftValue": "={{ $json.id }}",
                                    "rightValue": 10,
                                    "operator": {"type": "number", "operation": "lessOrEqual"}
                                }
                            ]
                        }
                    }
                },
                {
                    "name": "Send Discord Alert",
                    "type": "n8n-nodes-base.discord",
                    "typeVersion": 2.0,
                    "position": [900, 300],
                    "parameters": {
                        "content": "Sync Alert: Found new items from scheduled API check at {{ $now.toISO() }}."
                    }
                }
            ],
            "connections": {
                "Hourly Schedule": {
                    "main": [[{"node": "Fetch API Data", "type": "main", "index": 0}]]
                },
                "Fetch API Data": {
                    "main": [[{"node": "Filter Active Items", "type": "main", "index": 0}]]
                },
                "Filter Active Items": {
                    "main": [[{"node": "Send Discord Alert", "type": "main", "index": 0}]]
                }
            }
        }
    },
    {
        "id": "template_webhook_data_processor",
        "name": "Webhook Data Ingestion & Synchronous Response",
        "category": "Webhooks & APIs",
        "description": "Receives JSON payload via incoming HTTP Webhook, transforms the payload using JavaScript, and returns a formatted HTTP response.",
        "tags": ["Webhook", "Code", "Respond to Webhook", "API"],
        "workflow": {
            "name": "Webhook Data Ingestion Pipeline",
            "nodes": [
                {
                    "name": "Incoming Webhook",
                    "type": "n8n-nodes-base.webhook",
                    "typeVersion": 2.0,
                    "position": [240, 300],
                    "parameters": {
                        "httpMethod": "POST",
                        "path": "data-receiver",
                        "responseMode": "responseNode"
                    }
                },
                {
                    "name": "Transform Payload",
                    "type": "n8n-nodes-base.code",
                    "typeVersion": 2.0,
                    "position": [460, 300],
                    "parameters": {
                        "language": "javaScript",
                        "jsCode": "const items = $input.all();\nreturn items.map(item => ({\n  json: {\n    receivedPayload: item.json,\n    status: 'success',\n    processedAt: new Date().toISOString()\n  }\n}));"
                    }
                },
                {
                    "name": "Respond to Caller",
                    "type": "n8n-nodes-base.respondToWebhook",
                    "typeVersion": 1.1,
                    "position": [680, 300],
                    "parameters": {
                        "respondWith": "json",
                        "responseBody": "={{ JSON.stringify($json) }}",
                        "options": {"responseCode": 200}
                    }
                }
            ],
            "connections": {
                "Incoming Webhook": {
                    "main": [[{"node": "Transform Payload", "type": "main", "index": 0}]]
                },
                "Transform Payload": {
                    "main": [[{"node": "Respond to Caller", "type": "main", "index": 0}]]
                }
            }
        }
    },
    {
        "id": "template_ai_agent_pipeline",
        "name": "AI Agent & LLM Query Processor",
        "category": "AI & Machine Learning",
        "description": "Processes incoming queries through an AI Agent using OpenAI/LLM models, with instructions and automated answer formatting.",
        "tags": ["AI", "OpenAI", "LangChain", "LLM", "Agent"],
        "workflow": {
            "name": "AI Agent Query Automation",
            "nodes": [
                {
                    "name": "User Query Webhook",
                    "type": "n8n-nodes-base.webhook",
                    "typeVersion": 2.0,
                    "position": [240, 300],
                    "parameters": {
                        "httpMethod": "POST",
                        "path": "ask-ai",
                        "responseMode": "responseNode"
                    }
                },
                {
                    "name": "AI Agent",
                    "type": "@n8n/n8n-nodes-langchain.agent",
                    "typeVersion": 1.7,
                    "position": [480, 300],
                    "parameters": {
                        "text": "={{ $json.body.query || 'Hello' }}"
                    }
                },
                {
                    "name": "Format Response",
                    "type": "n8n-nodes-base.set",
                    "typeVersion": 3.4,
                    "position": [700, 300],
                    "parameters": {
                        "mode": "manual",
                        "fields": {
                            "values": [
                                {"name": "answer", "stringValue": "={{ $json.output }}"},
                                {"name": "timestamp", "stringValue": "={{ $now.toISO() }}"}
                            ]
                        }
                    }
                },
                {
                    "name": "Send AI Response",
                    "type": "n8n-nodes-base.respondToWebhook",
                    "typeVersion": 1.1,
                    "position": [920, 300],
                    "parameters": {
                        "respondWith": "json",
                        "responseBody": "={{ JSON.stringify($json) }}"
                    }
                }
            ],
            "connections": {
                "User Query Webhook": {
                    "main": [[{"node": "AI Agent", "type": "main", "index": 0}]]
                },
                "AI Agent": {
                    "main": [[{"node": "Format Response", "type": "main", "index": 0}]]
                },
                "Format Response": {
                    "main": [[{"node": "Send AI Response", "type": "main", "index": 0}]]
                }
            }
        }
    },
    {
        "id": "template_error_monitoring",
        "name": "Workflow Error Monitoring & Incident Dispatcher",
        "category": "Reliability & DevOps",
        "description": "Acts as global error handler for your n8n instance, capturing failing workflow errors and dispatching email and Telegram alerts.",
        "tags": ["Error Trigger", "Incident Alert", "Telegram", "Email", "DevOps"],
        "workflow": {
            "name": "Global Error Monitoring & Incident Dispatcher",
            "nodes": [
                {
                    "name": "Error Trigger",
                    "type": "n8n-nodes-base.errorTrigger",
                    "typeVersion": 1.0,
                    "position": [240, 300],
                    "parameters": {}
                },
                {
                    "name": "Format Error Details",
                    "type": "n8n-nodes-base.set",
                    "typeVersion": 3.4,
                    "position": [460, 300],
                    "parameters": {
                        "mode": "manual",
                        "fields": {
                            "values": [
                                {"name": "failedWorkflow", "stringValue": "={{ $json.workflow.name }}"},
                                {"name": "errorMessage", "stringValue": "={{ $json.execution.error.message }}"},
                                {"name": "executionId", "stringValue": "={{ $json.execution.id }}"}
                            ]
                        }
                    }
                },
                {
                    "name": "Send Telegram Incident Alert",
                    "type": "n8n-nodes-base.telegram",
                    "typeVersion": 1.2,
                    "position": [680, 300],
                    "parameters": {
                        "text": "CRITICAL: Workflow {{ $json.failedWorkflow }} failed with error: {{ $json.errorMessage }} (Execution ID: {{ $json.executionId }})"
                    }
                }
            ],
            "connections": {
                "Error Trigger": {
                    "main": [[{"node": "Format Error Details", "type": "main", "index": 0}]]
                },
                "Format Error Details": {
                    "main": [[{"node": "Send Telegram Incident Alert", "type": "main", "index": 0}]]
                }
            }
        }
    },
    {
        "id": "template_multi_branch_logic",
        "name": "Conditional Logic & Multi-Branch Router",
        "category": "Logic & Routing",
        "description": "Evaluates incoming data conditions and routes high-priority vs standard items down separate processing pipelines.",
        "tags": ["If Condition", "Branching", "Routing", "Logic"],
        "workflow": {
            "name": "Conditional Priority Router",
            "nodes": [
                {
                    "name": "Incoming Request",
                    "type": "n8n-nodes-base.webhook",
                    "typeVersion": 2.0,
                    "position": [240, 300],
                    "parameters": {"path": "priority-router"}
                },
                {
                    "name": "Check Priority",
                    "type": "n8n-nodes-base.if",
                    "typeVersion": 2.0,
                    "position": [460, 300],
                    "parameters": {
                        "conditions": {
                            "conditions": [
                                {
                                    "leftValue": "={{ $json.priority }}",
                                    "rightValue": "high",
                                    "operator": {"type": "string", "operation": "equals"}
                                }
                            ]
                        }
                    }
                },
                {
                    "name": "High Priority Urgent Webhook",
                    "type": "n8n-nodes-base.httpRequest",
                    "typeVersion": 4.2,
                    "position": [680, 200],
                    "parameters": {
                        "method": "POST",
                        "url": "https://api.example.com/urgent-queue"
                    }
                },
                {
                    "name": "Standard Log Set",
                    "type": "n8n-nodes-base.set",
                    "typeVersion": 3.4,
                    "position": [680, 420],
                    "parameters": {
                        "fields": {
                            "values": [{"name": "routedTo", "stringValue": "standardQueue"}]
                        }
                    }
                }
            ],
            "connections": {
                "Incoming Request": {
                    "main": [[{"node": "Check Priority", "type": "main", "index": 0}]]
                },
                "Check Priority": {
                    "main": [
                        [{"node": "High Priority Urgent Webhook", "type": "main", "index": 0}],
                        [{"node": "Standard Log Set", "type": "main", "index": 0}]
                    ]
                }
            }
        }
    },
    {
        "id": "template_etl_batch_processing",
        "name": "ETL Batch Data Processor & File Builder",
        "category": "ETL & Data Transformation",
        "description": "Splits array lists into batches, transforms rows using custom Python or JS code, and aggregates results into final summary.",
        "tags": ["ETL", "Batching", "Item Lists", "Code", "Data"],
        "workflow": {
            "name": "ETL Batch Data Processor",
            "nodes": [
                {
                    "name": "Manual Start",
                    "type": "n8n-nodes-base.manualTrigger",
                    "typeVersion": 1.0,
                    "position": [240, 300]
                },
                {
                    "name": "Fetch Records",
                    "type": "n8n-nodes-base.httpRequest",
                    "typeVersion": 4.2,
                    "position": [460, 300],
                    "parameters": {"url": "https://jsonplaceholder.typicode.com/users"}
                },
                {
                    "name": "Split in Batches",
                    "type": "n8n-nodes-base.itemLists",
                    "typeVersion": 3.0,
                    "position": [680, 300],
                    "parameters": {
                        "operation": "splitIntoItems"
                    }
                },
                {
                    "name": "Cleanse and Normalize Data",
                    "type": "n8n-nodes-base.code",
                    "typeVersion": 2.0,
                    "position": [900, 300],
                    "parameters": {
                        "language": "javaScript",
                        "jsCode": "const items = $input.all();\nreturn items.map(item => ({\n  json: {\n    userId: item.json.id,\n    fullName: item.json.name,\n    emailLower: (item.json.email || '').toLowerCase(),\n    city: item.json.address?.city || 'Unknown'\n  }\n}));"
                    }
                }
            ],
            "connections": {
                "Manual Start": {
                    "main": [[{"node": "Fetch Records", "type": "main", "index": 0}]]
                },
                "Fetch Records": {
                    "main": [[{"node": "Split in Batches", "type": "main", "index": 0}]]
                },
                "Split in Batches": {
                    "main": [[{"node": "Cleanse and Normalize Data", "type": "main", "index": 0}]]
                }
            }
        }
    }
]


class TemplateManager:
    """Manages built-in and user-created custom workflow templates."""

    def __init__(self, custom_templates_file: Optional[str] = None):
        self.custom_templates_file = custom_templates_file or os.path.join(
            os.path.expanduser("~"), "accessible_n8n_custom_templates.json"
        )
        self.custom_templates: List[Dict[str, Any]] = []
        self.load_custom_templates()

    def load_custom_templates(self):
        """Load user-saved custom workflow templates."""
        if os.path.exists(self.custom_templates_file):
            try:
                with open(self.custom_templates_file, "r", encoding="utf-8") as f:
                    self.custom_templates = json.load(f)
            except Exception:
                self.custom_templates = []
        else:
            self.custom_templates = []

    def save_custom_templates(self):
        """Persist custom templates to disk."""
        try:
            os.makedirs(os.path.dirname(os.path.abspath(self.custom_templates_file)), exist_ok=True)
            with open(self.custom_templates_file, "w", encoding="utf-8") as f:
                json.dump(self.custom_templates, f, indent=2)
        except Exception as e:
            print(f"Error saving custom templates: {e}")

    def list_all_templates(self, category_filter: Optional[str] = None, search_query: Optional[str] = None) -> List[Dict[str, Any]]:
        """Return combined list of built-in and user-created templates."""
        all_tpls = []
        for t in BUILTIN_TEMPLATES:
            item = dict(t)
            item["is_custom"] = False
            all_tpls.append(item)

        for t in self.custom_templates:
            item = dict(t)
            item["is_custom"] = True
            all_tpls.append(item)

        results = []
        q = (search_query or "").lower().strip()
        for t in all_tpls:
            if category_filter and category_filter.lower() != "all" and t.get("category", "").lower() != category_filter.lower():
                continue
            if q:
                match_name = q in t.get("name", "").lower()
                match_desc = q in t.get("description", "").lower()
                match_tags = any(q in tag.lower() for tag in t.get("tags", []))
                if not (match_name or match_desc or match_tags):
                    continue
            results.append(t)

        return results

    def get_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        """Find a template by ID."""
        for t in BUILTIN_TEMPLATES:
            if t["id"] == template_id:
                return t
        for t in self.custom_templates:
            if t["id"] == template_id:
                return t
        return None

    def instantiate_template(self, template_id: str, new_name: Optional[str] = None) -> Optional[WorkflowBuilder]:
        """Create a fresh WorkflowBuilder instance from a template."""
        t = self.get_template(template_id)
        if not t:
            return None
        wf_data = dict(t["workflow"])
        if new_name:
            wf_data["name"] = new_name
        return WorkflowBuilder.from_dict(wf_data)

    def create_custom_template_from_workflow(
        self,
        workflow_builder: WorkflowBuilder,
        template_name: str,
        category: str = "Custom",
        description: str = "",
        tags: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Save an existing workflow as a new reusable custom template."""
        template_id = f"custom_{uuid.uuid4().hex[:8]}"
        tpl = {
            "id": template_id,
            "name": template_name.strip(),
            "category": category.strip() or "Custom",
            "description": description.strip() or f"Custom template based on {workflow_builder.name}",
            "tags": tags or ["Custom"],
            "workflow": workflow_builder.to_dict()
        }
        self.custom_templates.append(tpl)
        self.save_custom_templates()
        return tpl

    def delete_custom_template(self, template_id: str) -> bool:
        """Delete a user-created custom template."""
        before_count = len(self.custom_templates)
        self.custom_templates = [t for t in self.custom_templates if t["id"] != template_id]
        if len(self.custom_templates) != before_count:
            self.save_custom_templates()
            return True
        return False

    def export_template_to_file(self, template_id: str, file_path: str) -> bool:
        """Export a template definition to a shareable JSON file."""
        tpl = self.get_template(template_id)
        if not tpl:
            return False
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(tpl, f, indent=2)
        return True

    def import_template_from_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Import a template definition from a JSON file."""
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not data.get("name") or not data.get("workflow"):
            raise ValueError("Invalid template file format. Missing name or workflow object.")

        tpl_id = f"custom_imp_{uuid.uuid4().hex[:8]}"
        data["id"] = tpl_id
        self.custom_templates.append(data)
        self.save_custom_templates()
        return data
