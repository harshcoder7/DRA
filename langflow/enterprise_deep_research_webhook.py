from typing import Dict, Optional, Any
import requests
import json
from langflow.base.models.model import LCModelComponent
from langflow.field_typing import LanguageModel
from langflow.inputs import MessageTextInput
from langflow.field_typing.range_spec import RangeSpec
from langflow.inputs import IntInput, StrInput, DropdownInput, SecretStrInput
from langflow.io import Output
from langflow.schema.message import Message


class EnterpriseDeepResearchWebhookComponent(LCModelComponent):
    display_name = "Enterprise Deep Research (Async Webhook)"
    description = "Triggers async deep research with webhook callback. Research results will be POSTed to your Langflow webhook when complete."
    icon = "🔗"
    name = "EnterpriseDeepResearchWebhook"

    inputs = [
        MessageTextInput(
            name="query",
            display_name="Research Query",
            info="The research question or topic to investigate",
            required=True,
        ),
        DropdownInput(
            name="research_mode",
            display_name="Research Mode",
            info="Quick (1 loop, ~2-5 min), Normal (standard, ~5-15 min), or Deep (comprehensive, ~10-30 min)",
            options=["quick", "normal", "deep"],
            value="normal",
        ),
        DropdownInput(
            name="provider",
            display_name="LLM Provider",
            info="Select the LLM provider to use for research",
            options=["openai", "anthropic", "google", "groq", "sambnova"],
            value="openai",
        ),
        StrInput(
            name="model",
            display_name="LLM Model",
            info="Specific model to use (leave empty for provider default). Examples: gpt-4o, claude-sonnet-4, gemini-2.5-pro",
            value="",
        ),
        IntInput(
            name="max_loops",
            display_name="Max Research Loops",
            info="Maximum research iterations for Normal/Deep modes (1-30)",
            value=10,
            range_spec=RangeSpec(min=1, max=30),
        ),
        StrInput(
            name="ngrok_url",
            display_name="Deep Research API URL (Ngrok)",
            info="Your ngrok URL where deep research API is running (e.g., https://abc123.ngrok-free.app)",
            value="",
            required=True,
        ),
        StrInput(
            name="langflow_webhook_url",
            display_name="Langflow Webhook URL",
            info="Langflow webhook URL to receive results (e.g., https://flow.agenthive.tech/api/v1/webhook/YOUR-FLOW-ID)",
            value="",
            required=True,
        ),
        SecretStrInput(
            name="langflow_api_key",
            display_name="Langflow API Key",
            info="Your Langflow API key for webhook authentication",
            value="",
            required=True,
        ),
    ]

    outputs = [
        Output(
            display_name="Trigger Status",
            name="trigger_status",
            method="get_trigger_status",
        ),
        Output(
            display_name="Session Info",
            name="session_info",
            method="get_session_info",
        ),
    ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._session_data = None
        self._research_triggered = False  # Track if research has been triggered

    def build_model(self) -> LanguageModel:
        return self

    def _get_api_url(self) -> str:
        """Get the base API URL from ngrok_url"""
        if hasattr(self, 'ngrok_url') and self.ngrok_url and self.ngrok_url.strip():
            ngrok = self.ngrok_url.strip()

            # Handle common ngrok output formats
            if "Forwarding" in ngrok and "https://" in ngrok:
                import re
                match = re.search(r'https://[a-zA-Z0-9\-\.]+\.ngrok[a-zA-Z0-9\-\.]*', ngrok)
                if match:
                    ngrok = match.group(0)
                    self.log(f"✨ Extracted ngrok URL: {ngrok}")

            if " -> " in ngrok:
                ngrok = ngrok.split(" -> ")[0].strip()

            if not ngrok.startswith(('http://', 'https://')):
                ngrok = f"https://{ngrok}"

            return ngrok

        raise ValueError("Ngrok URL is required")

    def _trigger_async_research(self) -> Dict[str, Any]:
        """Trigger async research with webhook callback (only once)"""

        # If research already triggered, return cached session data
        if self._research_triggered and self._session_data:
            self.log("ℹ️  Research already triggered, returning cached session data")
            return self._session_data

        api_url = self._get_api_url()

        # Determine research mode settings
        extra_effort = False
        minimum_effort = False

        if self.research_mode == "quick":
            minimum_effort = True
            self.log("⚡ Quick mode: 1 research loop (~2-5 min)")
        elif self.research_mode == "deep":
            extra_effort = True
            self.log("🔍 Deep mode: Extensive research (~10-30 min)")
        else:
            self.log("📊 Normal mode: Standard research (~5-15 min)")

        # Build payload with webhook configuration
        payload = {
            "query": self.query,
            "provider": self.provider,
            "max_loops": self.max_loops,
            "extra_effort": extra_effort,
            "minimum_effort": minimum_effort,
            "streaming": False,  # Don't need streaming for webhook pattern
            "webhook_url": self.langflow_webhook_url,
            "webhook_on_complete": True,
            "webhook_headers": {
                "x-api-key": self.langflow_api_key,
                "Content-Type": "application/json"
            }
        }

        # Add optional model
        if self.model and self.model.strip():
            payload["model"] = self.model.strip()

        # Log request details
        self.log(f"📡 Triggering async research at: {api_url}")
        self.log(f"📝 Query: {self.query[:50]}{'...' if len(self.query) > 50 else ''}")
        self.log(f"🎯 Mode: {self.research_mode.upper()}")
        self.log(f"🔗 Webhook callback: {self.langflow_webhook_url}")

        try:
            response = requests.post(
                f"{api_url}/deep-research",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=30  # Short timeout for triggering only
            )

            if response.status_code != 200:
                error_detail = "Unknown error"
                try:
                    error_response = response.json()
                    error_detail = error_response.get('detail', str(error_response))
                except:
                    error_detail = response.text or f"HTTP {response.status_code}"

                raise requests.exceptions.HTTPError(
                    f"API request failed with status {response.status_code}: {error_detail}"
                )

            result = response.json()

            # Extract session info
            session_id = result.get('session_id', 'N/A')

            self.log(f"✅ Research triggered successfully!")
            self.log(f"📊 Session ID: {session_id}")
            self.log(f"⏳ Research running in background...")
            self.log(f"🔔 Results will be sent to webhook when complete")

            # Store session data for outputs
            self._session_data = {
                "status": "triggered",
                "session_id": session_id,
                "query": self.query,
                "mode": self.research_mode,
                "provider": self.provider,
                "model": self.model or "default",
                "webhook_url": self.langflow_webhook_url,
                "message": f"Research started successfully. Session ID: {session_id}. Results will be sent to your webhook when complete."
            }

            # Mark as triggered to prevent duplicate triggers
            self._research_triggered = True

            return self._session_data

        except Exception as e:
            self.log(f"❌ Error triggering research: {str(e)}")
            self._session_data = {
                "status": "error",
                "error": str(e),
                "message": f"Failed to trigger research: {str(e)}"
            }
            raise

    def get_trigger_status(self) -> Message:
        """Return trigger status as Message"""

        # Trigger the research
        try:
            session_data = self._trigger_async_research()
        except Exception as e:
            return Message(
                text=f"❌ Failed to trigger research: {str(e)}",
                sender="EnterpriseDeepResearch",
                sender_name="Async Trigger"
            )

        # Build status message
        status_text = f"""
✅ **Research Triggered Successfully!**

**Status:** {session_data['status'].upper()}
**Session ID:** {session_data['session_id']}

**Research Details:**
- **Query:** {session_data['query']}
- **Mode:** {session_data['mode'].upper()}
- **Provider:** {session_data['provider']}
- **Model:** {session_data['model']}

**Webhook Configuration:**
- **Callback URL:** {session_data['webhook_url']}

⏳ **Research is now running in the background.**

🔔 **Results will be automatically sent to your Langflow webhook when complete.**

💡 **Note:** You can continue working - no need to wait!
"""

        return Message(
            text=status_text,
            sender="EnterpriseDeepResearch",
            sender_name="Async Trigger"
        )

    def get_session_info(self) -> Message:
        """Return session info as JSON Message"""

        # Trigger the research if not already done
        if not self._session_data:
            try:
                self._trigger_async_research()
            except Exception as e:
                return Message(
                    text=json.dumps({"error": str(e)}, indent=2),
                    sender="EnterpriseDeepResearch",
                    sender_name="Session Info"
                )

        # Return session data as JSON
        return Message(
            text=json.dumps(self._session_data, indent=2),
            sender="EnterpriseDeepResearch",
            sender_name="Session Info"
        )
