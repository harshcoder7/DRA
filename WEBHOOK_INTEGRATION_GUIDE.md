# Enterprise Deep Research - Webhook Integration Guide

## Overview

The webhook integration allows you to trigger research asynchronously from Langflow and receive completion notifications via HTTP POST callbacks. This is ideal for long-running research tasks where you want to be notified when results are ready.

## Components

### 1. **enterprise_deep_research_webhook.py** - Langflow Component
   - Location: `langflow/enterprise_deep_research_webhook.py`
   - Provides webhook callback functionality
   - Supports real-time progress streaming
   - Three output ports: Research Report, Progress Updates, Metadata

### 2. **Backend Changes**

#### models/research.py
Added webhook fields to `ResearchRequest`:
```python
webhook_url: Optional[str] = Field(
    None, description="URL to POST completion notification when research finishes"
)
webhook_on_complete: bool = Field(
    False, description="Whether to send webhook callback on research completion"
)
```

#### services/research.py
- Added `send_webhook_callback()` method with retry logic
- Integrated webhook call at research completion
- Supports exponential backoff (3 retries)

#### routers/research.py
- Updated `/deep-research` endpoint to pass webhook parameters
- Works with both streaming and non-streaming modes

## How It Works

### Architecture Flow

```
┌─────────────┐
│  Langflow   │
│  Component  │
└──────┬──────┘
       │ 1. HTTP POST /deep-research
       │    (with webhook_url)
       ▼
┌──────────────┐
│   FastAPI    │
│   Backend    │──┐
└──────┬───────┘  │ 2. Start research
       │          │    in background
       │          │
       │ 3. Poll  │
       │   /stream│ 4. Research
       │   for    │    completes
       │   updates│
       ▼          ▼
┌──────────────────┐
│  Progress Data   │
│  (SSE Stream)    │
└──────────────────┘
       │
       │ 5. POST results
       ▼
┌──────────────────┐
│  Webhook URL     │
│  (Your Endpoint) │
└──────────────────┘
```

### Request Flow

1. **Langflow triggers research** via HTTP POST to `/deep-research`
   - Includes `query`, `provider`, `model`, etc.
   - Optionally includes `webhook_url` and `webhook_on_complete=true`

2. **Backend starts research**
   - If streaming enabled: Returns `stream_url` and `session_id` immediately
   - Research runs in background

3. **Component polls for progress** (if streaming enabled)
   - Connects to `/stream/{session_id}`
   - Receives Server-Sent Events with progress updates
   - Updates internal `_progress_data` tracking

4. **Research completes**
   - Final results prepared
   - If webhook configured: POST results to webhook URL
   - Component receives final report

5. **Webhook notification** (optional)
   - Backend POSTs complete results to your webhook URL
   - Includes all research data (summary, sources, metadata)
   - Retries up to 3 times with exponential backoff

## Configuration

### Langflow Component Inputs

| Input | Type | Description | Required |
|-------|------|-------------|----------|
| `query` | Text | Research question/topic | Yes |
| `research_mode` | Dropdown | Quick/Normal/Deep | Yes |
| `enable_streaming` | Boolean | Show real-time progress | No (default: true) |
| `provider` | Dropdown | LLM provider (openai/anthropic/google/groq/sambanova) | Yes |
| `model` | Text | Specific model (e.g., gpt-4o, claude-sonnet-4) | No |
| `ngrok_url` | Text | Your ngrok URL | Yes |
| `webhook_callback_url` | Text | URL to receive completion notification | No |
| `max_loops` | Integer | Max research iterations (1-30) | No (default: 10) |
| `timeout` | Integer | Request timeout in seconds (60-1800) | No (default: 900) |
| `poll_interval` | Integer | Progress check interval (1-10 seconds) | No (default: 2) |

### Research Modes

- **Quick**: 1 research loop, ~2-5 minutes
  - Sets `minimum_effort=true`
  - Best for simple queries

- **Normal**: Standard research, ~5-15 minutes
  - Default settings
  - Balanced depth/speed

- **Deep**: Comprehensive research, ~10-30 minutes
  - Sets `extra_effort=true`
  - Maximum thoroughness

## Usage Examples

### Example 1: Basic Research (No Webhook)

```python
# In Langflow:
query = "What are the latest trends in quantum computing?"
research_mode = "normal"
enable_streaming = true
provider = "openai"
model = "gpt-4o"
ngrok_url = "https://abc123.ngrok-free.app"
webhook_callback_url = ""  # Leave empty
```

**Result**: Component polls for progress and returns final report directly.

### Example 2: Async Research with Webhook

```python
# In Langflow:
query = "Comprehensive analysis of renewable energy markets"
research_mode = "deep"
enable_streaming = true
provider = "anthropic"
model = "claude-sonnet-4"
ngrok_url = "https://abc123.ngrok-free.app"
webhook_callback_url = "https://your-server.com/webhook/research-complete"
```

**Result**:
1. Component receives session ID immediately
2. Shows real-time progress as research runs
3. Returns final report when complete
4. Backend also POSTs results to your webhook URL

### Example 3: Quick Non-Streaming Research

```python
# In Langflow:
query = "What is Docker?"
research_mode = "quick"
enable_streaming = false
provider = "openai"
model = "gpt-4o-mini"
ngrok_url = "https://abc123.ngrok-free.app"
```

**Result**: Synchronous execution, waits for completion, returns report.

## Output Ports

### 1. Research Report
Returns complete research summary with metadata footer:
```markdown
# Research Summary
[Full research content...]

---
**Research Metadata:**
- **Mode**: NORMAL
- **Provider**: openai
- **Model**: gpt-4o
- **Streaming**: Enabled
- **Research Loops**: 5
- **Sources Found**: 23
- **Session ID**: abc-123-def
- **Elapsed Time**: 345s
```

### 2. Progress Updates
Returns real-time progress information:
```markdown
**Progress Updates:**

**Current Activity:** Analyzing search results
**Progress:** 60%
**Sources Found:** 15
**Elapsed Time:** 120s

**Recent Events:**
- [2025-11-04T10:30:15] progress
- [2025-11-04T10:30:20] progress
- [2025-11-04T10:30:25] progress
```

### 3. Research Metadata
Returns structured metadata:
```markdown
**Research Metadata:**

- **Query**: What are the latest trends in quantum computing?
- **Research Mode**: NORMAL
- **Provider**: openai
- **Model**: gpt-4o
- **Streaming Enabled**: True
- **Research Loops Completed**: 5
- **Sources Count**: 23
- **Session Id**: abc-123-def
- **Report Length**: 4567
- **Elapsed Time**: 345s
```

## Webhook Payload

When research completes, the backend POSTs this JSON to your webhook URL:

```json
{
  "timestamp": "2025-11-04T10:35:00.123456",
  "running_summary": "# Research Summary\n\n[Full markdown report]",
  "research_complete": true,
  "research_loop_count": 5,
  "sources_gathered": [
    "https://example.com/article1",
    "https://example.com/article2"
  ],
  "web_research_results": [...],
  "source_citations": {...},
  "benchmark_mode": false,
  "benchmark_result": null,
  "visualizations": [],
  "base64_encoded_images": [],
  "visualization_paths": [],
  "code_snippets": [],
  "uploaded_knowledge": null,
  "analyzed_files": []
}
```

## Testing the Webhook

### Step 1: Start Backend with Ngrok

```bash
# Terminal 1: Start Docker
cd /path/to/enterprise-deep-research
docker compose up -d

# Terminal 2: Start ngrok
ngrok http 8000
# Copy the HTTPS URL (e.g., https://abc123.ngrok-free.app)
```

### Step 2: Set Up Webhook Endpoint (Optional)

If testing webhook callbacks, create a simple endpoint:

```python
# webhook_test_server.py
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/webhook/research-complete', methods=['POST'])
def handle_webhook():
    data = request.json
    print("✅ Received webhook callback!")
    print(f"Timestamp: {data.get('timestamp')}")
    print(f"Research complete: {data.get('research_complete')}")
    print(f"Loops: {data.get('research_loop_count')}")
    print(f"Sources: {len(data.get('sources_gathered', []))}")
    print(f"Summary length: {len(data.get('running_summary', ''))}")
    return jsonify({"status": "received"}), 200

if __name__ == '__main__':
    app.run(port=5000)
```

Then expose with ngrok:
```bash
# Terminal 3: Start webhook server
python webhook_test_server.py

# Terminal 4: Expose webhook server
ngrok http 5000
# Copy the webhook URL (e.g., https://xyz789.ngrok-free.app/webhook/research-complete)
```

### Step 3: Configure Langflow Component

1. Add the webhook component to your flow
2. Set inputs:
   - **Ngrok URL**: `https://abc123.ngrok-free.app` (from Step 1)
   - **Webhook Callback URL**: `https://xyz789.ngrok-free.app/webhook/research-complete` (from Step 2)
   - **Research Mode**: `quick` (for fast testing)
   - **Enable Streaming**: `true`

3. Run the flow
4. Watch Terminal 3 for webhook callback

## Progress Tracking

The component tracks progress in real-time when streaming is enabled:

```python
self._progress_data = {
    "activity": "Initializing",           # Current activity description
    "progress_percentage": 0,             # 0-100
    "sources_found": 0,                   # Number of sources gathered
    "elapsed_time": 0,                    # Seconds since start
    "events": []                          # History of progress events
}
```

Progress updates are logged every 10% increment:
```
🔍 Searching for information - 10% (Sources: 3)
🔍 Analyzing search results - 20% (Sources: 7)
🔍 Synthesizing findings - 80% (Sources: 25)
✅ Research complete!
⏱️ Total time: 345s
```

## Error Handling

### Webhook Retry Logic

The backend retries webhook callbacks up to 3 times with exponential backoff:

```python
Attempt 1: Immediate
Attempt 2: After 2 seconds
Attempt 3: After 4 seconds
```

If all retries fail, research still completes successfully, but webhook notification is skipped.

### Common Issues

**Issue**: "Stream not found" or 404 errors
- **Cause**: Backend container stopped or restarted
- **Fix**: Restart Docker and reconnect

**Issue**: "Webhook callback failed"
- **Cause**: Invalid webhook URL or endpoint down
- **Fix**: Verify webhook URL is accessible and returns 2xx status

**Issue**: Progress stuck at 0%
- **Cause**: Streaming disabled or connection issues
- **Fix**: Enable streaming and check network connectivity

## Performance Tips

1. **Quick Mode**: Use for simple questions, fast turnaround
2. **Normal Mode**: Default for most queries, balanced depth
3. **Deep Mode**: Use for comprehensive research, allow 10-30 min
4. **Timeout**: Set higher for Deep mode (1200-1800s)
5. **Poll Interval**: Use 2-5 seconds for balance between updates and load

## API Endpoints Reference

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/deep-research` | POST | Start research (with optional webhook) |
| `/stream/{session_id}` | GET | Poll for progress updates (SSE) |
| `/research-status` | GET | Check API health |
| `/stop/{stream_id}` | POST | Cancel active research |
| `/cleanup-all` | POST | Clear all active sessions |

## Integration with Other Systems

The webhook pattern allows integration with:

- **Workflow Automation**: Trigger downstream tasks when research completes
- **Notification Systems**: Send emails/Slack messages with results
- **Data Pipelines**: Store results in databases or data lakes
- **CI/CD**: Run research as part of automated testing/deployment
- **Monitoring**: Track research performance and completion rates

## Troubleshooting

### Debug Logging

The component logs key events:
```python
self.log(f"📡 Starting research at: {api_url}")
self.log(f"📝 Query: {query}")
self.log(f"🎯 Mode: {research_mode}")
self.log(f"🔄 Streaming: {'Enabled' if streaming else 'Disabled'}")
self.log(f"🔗 Webhook callback enabled: {webhook_url}")
self.log(f"✅ Research started (streaming)")
self.log(f"🔍 {activity} - {progress}% (Sources: {sources})")
self.log(f"✅ Research complete!")
self.log(f"⏱️ Total time: {elapsed}s")
```

Check Langflow logs for these messages to diagnose issues.

### Backend Logs

Check Docker logs for webhook attempts:
```bash
docker compose logs -f --tail=100
```

Look for:
```
[WEBHOOK] Sending callback to: https://...
[WEBHOOK] Successfully sent callback
[WEBHOOK] Error: ...
```

## Next Steps

1. Test with Quick mode to verify setup
2. Try webhook integration with test endpoint
3. Integrate with your workflow automation
4. Monitor performance and adjust timeouts
5. Customize webhook payload processing for your use case

## Support

For issues or questions:
- Check logs in Langflow and Docker
- Verify ngrok URLs are active and accessible
- Ensure webhook endpoint is reachable and returns 200 OK
- Review component inputs for correct configuration
