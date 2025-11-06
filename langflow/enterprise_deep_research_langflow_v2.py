from typing import Dict, Optional, Any, List
import requests
import json
from langflow.base.models.model import LCModelComponent
from langflow.field_typing import LanguageModel
from langflow.inputs import MessageTextInput
from langflow.field_typing.range_spec import RangeSpec
from langflow.inputs import IntInput, StrInput, BoolInput, DropdownInput
from langflow.io import Output
from langflow.schema.message import Message


class EnterpriseDeepResearchV2Component(LCModelComponent):
    display_name = "Enterprise Deep Research (v2)"
    description = "Advanced multi-agent research system with Quick/Normal/Deep modes, specialized search agents, human-in-the-loop steering, and visualization. Optimized for ngrok with retry logic."
    icon = "🏢"
    name = "EnterpriseDeepResearchV2"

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
            info="Quick (1 loop), Normal (max_loops), or Deep (max_loops + extra effort)",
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
            display_name="Max Research Loops (Normal/Deep)",
            info="Maximum research iterations for Normal and Deep modes (1-30)",
            value=10,
            range_spec=RangeSpec(min=1, max=30),
        ),
        BoolInput(
            name="enable_steering",
            display_name="Enable Steering",
            info="Enable human-in-the-loop steering during research",
            value=False,
        ),
        MessageTextInput(
            name="steering_message",
            display_name="Steering Message",
            info="Optional steering command to guide research direction",
            value="",
        ),
        StrInput(
            name="ngrok_url",
            display_name="Ngrok URL",
            info="Your ngrok URL (e.g., https://abc123.ngrok-free.app). Required for cloud deployment.",
            value="",
        ),
        MessageTextInput(
            name="api_urls",
            display_name="Fallback API URLs",
            info="Fallback API URLs to try if ngrok fails. Default: localhost:8000",
            is_list=True,
            value=["http://localhost:8000", "http://host.docker.internal:8000"],
        ),
        IntInput(
            name="timeout",
            display_name="Request Timeout (seconds)",
            info="Max time to wait for API response. Use 1200+ for Deep mode (60-1800 seconds)",
            value=1200,
            range_spec=RangeSpec(min=60, max=1800),
        ),
        IntInput(
            name="max_retries",
            display_name="Max Retries",
            info="Number of times to retry on network errors (1-5)",
            value=3,
            range_spec=RangeSpec(min=1, max=5),
        ),
    ]

    outputs = [
        Output(
            display_name="Research Report",
            name="research_report",
            method="get_research_message",
        ),
        Output(
            display_name="Full JSON Response",
            name="json_response",
            method="get_json_data",
        ),
        Output(
            display_name="Text Output",
            name="text_output",
            method="get_text_output",
        ),
        Output(
            display_name="Research Metadata",
            name="metadata",
            method="get_metadata",
        ),
        Output(
            display_name="Sources & Citations",
            name="sources",
            method="get_sources",
        ),
    ]

    def build_model(self) -> LanguageModel:
        return self

    def _get_api_urls(self) -> List[str]:
        """Get the API URLs list from input, prioritizing ngrok URL"""
        try:
            urls = []

            # Priority 1: Ngrok URL if provided
            if hasattr(self, 'ngrok_url') and self.ngrok_url and self.ngrok_url.strip():
                ngrok = self.ngrok_url.strip()

                # Handle common ngrok output formats
                # Case 1: Full ngrok output like "http://127.0.0.1:4040 Forwarding https://xyz.ngrok-free.app"
                if "Forwarding" in ngrok and "https://" in ngrok:
                    # Extract the https URL after "Forwarding"
                    import re
                    match = re.search(r'https://[a-zA-Z0-9\-\.]+\.ngrok[a-zA-Z0-9\-\.]*', ngrok)
                    if match:
                        ngrok = match.group(0)
                        self.log(f"✨ Extracted ngrok URL from output: {ngrok}")

                # Case 2: URL with " -> http://localhost" at the end
                if " -> " in ngrok:
                    ngrok = ngrok.split(" -> ")[0].strip()
                    self.log(f"✨ Cleaned ngrok URL: {ngrok}")

                # Ensure it starts with http:// or https://
                if not ngrok.startswith(('http://', 'https://')):
                    ngrok = f"https://{ngrok}"

                urls.append(ngrok)
                self.log(f"🌐 Using ngrok URL: {ngrok}")

            # Priority 2: Custom API URLs if provided
            if self.api_urls and len(self.api_urls) > 0:
                custom_urls = [url.strip() for url in self.api_urls if url and url.strip()]
                urls.extend(custom_urls)

            # If we have URLs, return them
            if urls:
                return urls

            # Fallback to default URLs if nothing provided
            return ["http://localhost:8000", "http://host.docker.internal:8000"]
        except Exception as e:
            self.log(f"⚠ Error getting API URLs: {str(e)}")
            return ["http://localhost:8000", "http://host.docker.internal:8000"]

    def _make_api_request(self) -> Dict[str, Any]:
        """Make the API request with retry logic"""
        # Get API URLs from input
        api_urls = self._get_api_urls()

        # Determine research mode settings
        extra_effort = False
        minimum_effort = False

        if self.research_mode == "quick":
            minimum_effort = True
            self.log("⚡ Quick mode: 1 research loop only")
        elif self.research_mode == "deep":
            extra_effort = True
            self.log("🔍 Deep mode: Extensive research with extra loops")
        else:
            self.log("📊 Normal mode: Standard research loops")

        # Build payload
        payload = {
            "query": self.query,
            "provider": self.provider,
            "max_loops": self.max_loops,
            "extra_effort": extra_effort,
            "minimum_effort": minimum_effort,
        }

        # Add optional model if specified
        if self.model and self.model.strip():
            payload["model"] = self.model.strip()

        # Add steering message if provided
        if self.enable_steering and self.steering_message and self.steering_message.strip():
            payload["steering_message"] = self.steering_message.strip()

        # Build headers
        headers = {"Content-Type": "application/json"}

        # Retry logic
        max_retries = getattr(self, 'max_retries', 3)
        last_error = None

        for retry in range(max_retries):
            if retry > 0:
                self.log(f"🔄 Retry attempt {retry}/{max_retries - 1}")

            for base_url in api_urls:
                try:
                    # Construct the full API URL
                    api_url = f"{base_url.rstrip('/')}/deep-research"

                    self.log(f"📡 Sending request to: {api_url}")
                    self.log(f"📝 Query: {self.query[:50]}..." if len(self.query) > 50 else f"📝 Query: {self.query}")
                    self.log(f"🤖 Provider: {self.provider} | Model: {self.model or 'default'}")
                    self.log(f"🎯 Mode: {self.research_mode.upper()}")
                    self.log(f"⏱️ Timeout: {self.timeout}s")

                    response = requests.post(
                        api_url,
                        json=payload,
                        headers=headers,
                        timeout=self.timeout
                    )

                    # Raise an exception for non-200 status codes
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

                    json_response = response.json()
                    self.log(f"✅ Research completed successfully!")
                    self.log(f"📊 Research loops: {json_response.get('research_loops_completed', json_response.get('research_loop_count', 'N/A'))}")
                    self.log(f"📚 Sources found: {len(json_response.get('sources', json_response.get('sources_gathered', [])))}")
                    report = json_response.get('running_summary', json_response.get('final_report', ''))
                    self.log(f"📄 Report length: {len(report)} characters")

                    return json_response

                except requests.exceptions.ConnectionError as e:
                    last_error = f"Connection error for {api_url}: {str(e)}"
                    self.log(f"⚠ {last_error}")
                    continue
                except requests.exceptions.Timeout as e:
                    last_error = f"Timeout error for {api_url} (waited {self.timeout}s): {str(e)}"
                    self.log(f"⚠ {last_error}")
                    self.log(f"💡 Tip: Try increasing timeout or using 'Quick' mode for faster results")
                    continue
                except requests.exceptions.HTTPError as e:
                    last_error = f"HTTP error for {api_url}: {str(e)}"
                    self.log(f"⚠ {last_error}")
                    continue
                except requests.exceptions.RequestException as e:
                    last_error = f"Request error for {api_url}: {str(e)}"
                    self.log(f"⚠ {last_error}")
                    continue

        # If we get here, all URLs and retries failed
        error_msg = f"""
❌ Could not connect to Enterprise Deep Research API after {max_retries} retries.

URLs tried: {', '.join(api_urls)}
Last error: {last_error}

💡 Troubleshooting:
1. Check if Docker container is running: `docker compose ps`
2. Verify ngrok is active: visit {api_urls[0] if api_urls else 'your ngrok URL'}/docs
3. Try increasing timeout (currently: {self.timeout}s)
4. Use 'Quick' mode for faster results
5. Check Docker logs: `docker compose logs --tail=50`
"""
        self.log(error_msg)
        raise Exception(error_msg)

    def get_research_message(self) -> Message:
        """Return the research report as Message object"""
        json_response = self._make_api_request()

        # Extract the running_summary field (API returns 'running_summary', not 'final_report')
        text = json_response.get('running_summary', json_response.get('final_report', 'No research report available.'))

        # Add metadata as a footer
        footer = f"\n\n---\n**Research Metadata:**\n"
        footer += f"- **Mode**: {self.research_mode.upper()}\n"
        footer += f"- **Provider**: {self.provider}\n"
        footer += f"- **Model**: {self.model or 'default'}\n"
        footer += f"- **Research Loops**: {json_response.get('research_loops_completed', 'N/A')}\n"
        footer += f"- **Sources Found**: {len(json_response.get('sources', []))}\n"
        footer += f"- **Session ID**: {json_response.get('session_id', 'N/A')}\n"

        full_text = text + footer

        return Message(
            text=full_text,
            sender="EnterpriseDeepResearch",
            sender_name="Research Assistant"
        )

    def get_json_data(self) -> Message:
        """Return raw JSON data as Message object"""
        json_response = self._make_api_request()
        json_text = json.dumps(json_response, indent=2, ensure_ascii=False)

        return Message(
            text=json_text,
            sender="EnterpriseDeepResearch",
            sender_name="JSON Data"
        )

    def get_text_output(self) -> str:
        """Return research result as plain text string"""
        json_response = self._make_api_request()
        return json_response.get('running_summary', json_response.get('final_report', 'No research report available.'))

    def get_metadata(self) -> Message:
        """Return research metadata as Message object"""
        json_response = self._make_api_request()

        metadata = {
            "query": self.query,
            "research_mode": self.research_mode.upper(),
            "provider": self.provider,
            "model": self.model or "default",
            "research_loops_completed": json_response.get('research_loops_completed', json_response.get('research_loop_count', 'N/A')),
            "sources_count": len(json_response.get('sources', json_response.get('sources_gathered', []))),
            "session_id": json_response.get('session_id', 'N/A'),
            "report_length": len(json_response.get('running_summary', json_response.get('final_report', ''))),
        }

        metadata_text = "**Research Metadata:**\n\n"
        for key, value in metadata.items():
            metadata_text += f"- **{key.replace('_', ' ').title()}**: {value}\n"

        return Message(
            text=metadata_text,
            sender="EnterpriseDeepResearch",
            sender_name="Metadata"
        )

    def get_sources(self) -> Message:
        """Return sources and citations as Message object"""
        json_response = self._make_api_request()

        sources = json_response.get('sources', [])

        if not sources:
            return Message(
                text="No sources found.",
                sender="EnterpriseDeepResearch",
                sender_name="Sources"
            )

        sources_text = f"**Sources & Citations ({len(sources)} total):**\n\n"

        for i, source in enumerate(sources, 1):
            if isinstance(source, dict):
                url = source.get('url', 'N/A')
                title = source.get('title', 'Untitled')
                content_preview = source.get('content', '')[:150] + '...' if source.get('content') else ''

                sources_text += f"**[{i}] {title}**\n"
                sources_text += f"- URL: {url}\n"
                if content_preview:
                    sources_text += f"- Preview: {content_preview}\n"
                sources_text += "\n"
            else:
                # If source is just a string (URL)
                sources_text += f"[{i}] {source}\n\n"

        return Message(
            text=sources_text,
            sender="EnterpriseDeepResearch",
            sender_name="Sources"
        )
