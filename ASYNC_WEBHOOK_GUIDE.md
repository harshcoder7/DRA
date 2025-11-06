# Async Webhook Component Guide

## Overview

The **Enterprise Deep Research (Async Webhook)** component triggers deep research asynchronously and receives results via webhook callback. This allows non-blocking operation - trigger research and continue working while results are delivered to your Langflow webhook when complete.

## How It Works

```
┌─────────────────┐
│  Langflow Flow  │
│   (Your Input)  │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│ Async Webhook Component         │
│ - Sends research request         │
│ - Returns immediately            │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│ Deep Research API (via ngrok)   │
│ - Processes research (async)    │
│ - Takes 2-30 minutes            │
└────────┬────────────────────────┘
         │
         ▼ (When complete)
┌─────────────────────────────────┐
│ Langflow Webhook                │
│ - Receives full research report │
│ - Triggered automatically       │
└─────────────────────────────────┘
```

## Component Setup

### Required Inputs

1. **Research Query** - Your research question
2. **Research Mode** - Quick/Normal/Deep
3. **LLM Provider** - openai, anthropic, google, etc.
4. **Deep Research API URL (Ngrok)** - Your ngrok URL
   - Example: `https://88e4a27a7f4f.ngrok-free.app`
5. **Langflow Webhook URL** - Your Langflow webhook endpoint
   - Example: `https://flow.agenthive.tech/api/v1/webhook/5db8ef11-2c02-409c-b816-dcf6cfcbbca9`
6. **Langflow API Key** - Your Langflow API key
   - Example: `sk-Cys7ErbPbhtuGoILNbWhXytmpEXUbOgs_KjVPLmXT_4`

### Optional Inputs

- **LLM Model** - Specific model (e.g., `gpt-4o`, `claude-sonnet-4`)
- **Max Research Loops** - 1-30 (default: 10)

## Usage Example

### Step 1: Add Component to Langflow

1. Copy `enterprise_deep_research_webhook.py` to your Langflow custom components directory
2. Restart Langflow: `langflow run`
3. Find "Enterprise Deep Research (Async Webhook)" in component list

### Step 2: Configure Component

```yaml
Research Query: "What are the latest advances in quantum computing?"
Research Mode: "normal"
LLM Provider: "openai"
LLM Model: "gpt-4o"
Max Research Loops: 10
Deep Research API URL: "https://88e4a27a7f4f.ngrok-free.app"
Langflow Webhook URL: "https://flow.agenthive.tech/api/v1/webhook/YOUR-FLOW-ID"
Langflow API Key: "sk-YOUR-API-KEY"
```

### Step 3: Connect Outputs

The component has 2 outputs:

1. **Trigger Status** - Human-readable confirmation message
2. **Session Info** - JSON with session details

Connect these to Chat Output or other components to see trigger confirmation.

### Step 4: Run the Flow

When you run the flow:

1. Component triggers research **immediately** (< 5 seconds)
2. Returns confirmation with Session ID
3. Research continues in background (2-30 minutes)
4. Results automatically POST to your Langflow webhook when done

## Example Outputs

### Trigger Status Output

```
✅ Research Triggered Successfully!

Status: TRIGGERED
Session ID: abc123-def456-789

Research Details:
- Query: What are the latest advances in quantum computing?
- Mode: NORMAL
- Provider: openai
- Model: gpt-4o

Webhook Configuration:
- Callback URL: https://flow.agenthive.tech/api/v1/webhook/...

⏳ Research is now running in the background.

🔔 Results will be automatically sent to your Langflow webhook when complete.

💡 Note: You can continue working - no need to wait!
```

### Session Info Output (JSON)

```json
{
  "status": "triggered",
  "session_id": "abc123-def456-789",
  "query": "What are the latest advances in quantum computing?",
  "mode": "normal",
  "provider": "openai",
  "model": "gpt-4o",
  "webhook_url": "https://flow.agenthive.tech/api/v1/webhook/...",
  "message": "Research started successfully. Session ID: abc123-def456-789. Results will be sent to your webhook when complete."
}
```

## Webhook Payload

When research completes, the Deep Research API will POST to your Langflow webhook with this payload:

```json
{
  "timestamp": "2025-11-04T12:34:56.789Z",
  "running_summary": "<div>...FULL HTML RESEARCH REPORT...</div>",
  "research_complete": true,
  "research_loop_count": 3,
  "sources_gathered": [...],
  "session_id": "abc123-def456-789",
  ...
}
```

Headers included:
```
Content-Type: application/json
x-api-key: sk-YOUR-API-KEY
```

## Testing the Component

### Quick Test (Command Line)

Test the complete flow:

```bash
curl -X POST "https://88e4a27a7f4f.ngrok-free.app/deep-research" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "test query",
    "minimum_effort": true,
    "provider": "openai",
    "model": "gpt-4o",
    "webhook_url": "https://flow.agenthive.tech/api/v1/webhook/YOUR-FLOW-ID",
    "webhook_on_complete": true,
    "webhook_headers": {
      "x-api-key": "sk-YOUR-API-KEY"
    }
  }'
```

Expected response (immediate):
```json
{
  "running_summary": "...",
  "session_id": "abc123",
  ...
}
```

After 2-5 minutes, check your Langflow webhook logs for the callback.

## Troubleshooting

### Issue: "Ngrok URL is required"
- **Solution**: Ensure ngrok URL is filled in and valid

### Issue: Component triggers but no webhook received
- **Solution**:
  - Check Langflow webhook URL is correct
  - Verify API key is correct
  - Check Langflow logs for incoming webhook
  - Verify Docker container is running: `docker compose ps`

### Issue: "API request failed with status 500"
- **Solution**:
  - Check Docker logs: `docker compose logs --tail=50`
  - Verify all required environment variables are set
  - Check backend API is accessible: `curl https://YOUR-NGROK-URL/docs`

### Issue: Research takes too long
- **Solution**:
  - Use "quick" mode for faster results (1 loop, ~2-5 min)
  - Reduce `max_loops` value
  - Check LLM provider API is responding

## Viewing Webhook Results

To process webhook results in Langflow:

1. Create a **Webhook** component (built-in Langflow component)
2. Set webhook URL to match what you provided to async component
3. Connect webhook output to Chat Output or other processing
4. When research completes, webhook will trigger automatically

### Example Flow

```
[Async Webhook Component] → [Chat Output: "Research Triggered"]
         ↓
    (background)
         ↓
[Webhook Receiver] → [Text Processor] → [Chat Output: "Results!"]
```

## Cost Considerations

- **Non-blocking**: Trigger multiple research requests in parallel
- **LLM Costs**: Same as synchronous research
- **Ngrok**: Free tier has limits; upgrade for production use

## Best Practices

1. **Use Quick Mode for Testing** - Faster feedback
2. **Log Session IDs** - Track research requests
3. **Set Appropriate Timeouts** - Component returns in <30s
4. **Monitor Webhook Endpoint** - Ensure it's accessible
5. **Handle Webhook Failures** - Add retry logic if needed

## Advanced: Processing Webhook Results

Create a flow to process incoming webhook results:

```python
# In a custom Langflow component
def process_research_results(webhook_data):
    report = webhook_data.get('running_summary', '')
    sources = webhook_data.get('sources_gathered', [])

    # Extract and format
    formatted = f"""
    Research Complete!

    Sources: {len(sources)}
    Report Length: {len(report)} chars

    {report[:500]}...
    """

    return formatted
```

## Summary

The Async Webhook Component provides:

✅ **Non-blocking research** - No waiting for results
✅ **Scalable** - Trigger multiple requests in parallel
✅ **Automatic delivery** - Results sent via webhook
✅ **Flexible** - All research modes supported
✅ **Production-ready** - Includes error handling and retries

Perfect for production Langflow flows that need long-running research without blocking!
