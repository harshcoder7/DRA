# 🔗 Complete Async Webhook Integration Guide

## 📋 Table of Contents

1. [What We Built](#what-we-built)
2. [The Problem We Solved](#the-problem-we-solved)
3. [How It Works](#how-it-works)
4. [What We Changed](#what-we-changed)
5. [Quick Start Guide](#quick-start-guide)
6. [Step-by-Step Setup](#step-by-step-setup)
7. [Example Usage](#example-usage)
8. [Troubleshooting](#troubleshooting)
9. [Technical Architecture](#technical-architecture)

---

## 🎯 What We Built

We created an **async webhook integration** that allows you to:

1. **Trigger deep research from Langflow** without waiting
2. **Get results automatically** via webhook when research completes
3. **Run multiple research requests in parallel** without blocking

### Key Components

```
┌─────────────────────────────────────┐
│  Langflow Async Webhook Component  │
│  (Triggers research)                │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Deep Research API (via Ngrok)      │
│  (Processes research in background) │
└──────────────┬──────────────────────┘
               │
               ▼ (When done)
┌─────────────────────────────────────┐
│  Langflow Webhook Receiver          │
│  (Gets results automatically)       │
└─────────────────────────────────────┘
```

---

## ❌ The Problem We Solved

### Before (Synchronous)

- **Blocking**: Component waited 2-30 minutes for research to complete
- **Timeout issues**: Long research often timed out
- **No parallelism**: Could only run one research at a time
- **Poor UX**: User had to wait, couldn't do anything else

### After (Asynchronous)

- ✅ **Non-blocking**: Component returns in < 30 seconds
- ✅ **No timeouts**: Research runs in background
- ✅ **Parallel execution**: Run multiple research requests
- ✅ **Great UX**: Continue working while research processes

---

## 🔄 How It Works

### The Flow

```
Step 1: User triggers research
   ↓
Step 2: Component sends request to Deep Research API
   ↓
Step 3: API starts research in background
   ↓
Step 4: Component returns immediately with Session ID
   ↓
Step 5: User continues working (no waiting!)
   ↓
Step 6: Research completes (2-30 minutes later)
   ↓
Step 7: API automatically POSTs results to Langflow webhook
   ↓
Step 8: Langflow receives and processes results
```

### The Magic: Webhook Callbacks

When you trigger research, you provide:
1. **Langflow Webhook URL** - Where to send results
2. **Langflow API Key** - For authentication

The Deep Research API:
1. Starts processing your query
2. Runs in background (takes 2-30 minutes)
3. When done, POSTs results to your webhook with your API key

---

## 🛠️ What We Changed

### 1. Backend API Changes

**File: `models/research.py`**

Added webhook headers support:

```python
webhook_headers: Optional[Dict[str, str]] = Field(
    None,
    description="Custom headers to include in webhook callback"
)
```

**Why?** Langflow webhooks need an API key in headers for authentication.

---

**File: `services/research.py`**

Updated webhook callback function:

```python
async def send_webhook_callback(
    webhook_url: str,
    result_data: Dict[str, Any],
    max_retries: int = 3,
    custom_headers: Optional[Dict[str, str]] = None  # NEW!
):
    # Merge custom headers (like x-api-key) with defaults
    headers = {"Content-Type": "application/json"}
    if custom_headers:
        headers.update(custom_headers)

    # Send POST to webhook with headers
    response = requests.post(webhook_url, json=payload, headers=headers)
```

**Why?** Without this, webhook POST wouldn't include the API key, and Langflow would reject it.

---

**File: `routers/research.py`**

Forward webhook headers from request to service:

```python
await ResearchService.conduct_research(
    # ... other params ...
    webhook_headers=request.webhook_headers  # NEW!
)
```

**Why?** Pass the headers through the entire chain.

---

### 2. Langflow Component

**File: `langflow/enterprise_deep_research_webhook.py`**

Created brand new async component with:

#### Inputs
- Research Query
- Research Mode (quick/normal/deep)
- LLM Provider & Model
- Max Loops
- **Ngrok URL** (Deep Research API)
- **Langflow Webhook URL** (Where to send results)
- **Langflow API Key** (For authentication)

#### Key Function

```python
def _trigger_async_research(self):
    payload = {
        "query": self.query,
        "webhook_url": self.langflow_webhook_url,
        "webhook_on_complete": True,
        "webhook_headers": {
            "x-api-key": self.langflow_api_key,  # API key!
            "Content-Type": "application/json"
        }
    }

    # Send request (returns immediately)
    response = requests.post(f"{api_url}/deep-research", json=payload)

    # Return session info
    return {"session_id": response.json()["session_id"]}
```

**Why?** This is the trigger component - it kicks off research and returns immediately.

---

## 🚀 Quick Start Guide

### Prerequisites

1. ✅ Docker running with Deep Research API
2. ✅ Ngrok tunnel active
3. ✅ Langflow running
4. ✅ Langflow webhook URL and API key

### 5-Minute Setup

```bash
# 1. Ensure Docker is running
docker compose ps

# 2. Copy component to Langflow
cp langflow/enterprise_deep_research_webhook.py /path/to/langflow/custom_components/

# 3. Restart Langflow
langflow run

# 4. Add component in Langflow UI
# Search for "Enterprise Deep Research (Async Webhook)"
```

---

## 📖 Step-by-Step Setup

### Step 1: Get Your Ngrok URL

```bash
# In your terminal where ngrok is running, you'll see:
Forwarding    https://88e4a27a7f4f.ngrok-free.app -> http://localhost:8000
```

Copy the `https://...ngrok-free.app` URL.

### Step 2: Get Langflow Webhook URL

In Langflow:
1. Create a **Webhook** component (built-in)
2. Copy the webhook URL (looks like: `https://flow.agenthive.tech/api/v1/webhook/5db8ef11-2c02-409c-b816-dcf6cfcbbca9`)

### Step 3: Get Langflow API Key

Your API key format: `sk-Cys7ErbPbhtuGoILNbWhXytmpEXUbOgs_KjVPLmXT_4`

### Step 4: Configure Component

In Langflow, add the **Enterprise Deep Research (Async Webhook)** component:

| Field | Value |
|-------|-------|
| Research Query | `"What is artificial intelligence?"` |
| Research Mode | `quick` (for testing) |
| LLM Provider | `openai` |
| LLM Model | `gpt-4o` |
| Max Research Loops | `10` |
| Deep Research API URL | `https://88e4a27a7f4f.ngrok-free.app` |
| Langflow Webhook URL | `https://flow.agenthive.tech/api/v1/webhook/YOUR-ID` |
| Langflow API Key | `sk-YOUR-API-KEY` |

### Step 5: Connect Outputs

```
[Async Component] → Trigger Status → [Chat Output]
                 → Session Info → [Text Output]
```

### Step 6: Add Webhook Receiver

```
[Webhook Component] → Message → [Chat Output]
```

### Step 7: Run!

1. Run the flow with the Async Component
2. You'll see: "✅ Research Triggered! Session ID: abc123"
3. Wait 2-5 minutes (for quick mode)
4. Webhook automatically receives results!

---

## 💡 Example Usage

### Example 1: Quick Research

**Input:**
```yaml
Query: "What is quantum computing?"
Mode: quick
Provider: openai
Model: gpt-4o
```

**Immediate Output:**
```
✅ Research Triggered Successfully!

Status: TRIGGERED
Session ID: 7a9f2c31-b8e4-4d6a-9c5e-1f3e2d4b6a8c

Research Details:
- Query: What is quantum computing?
- Mode: QUICK
- Provider: openai
- Model: gpt-4o

⏳ Research is now running in the background.
🔔 Results will be sent to your webhook when complete.
```

**After 2-3 minutes:**

Webhook receives full research report with:
- Executive Summary
- Key Findings
- References
- Citations

### Example 2: Deep Research

**Input:**
```yaml
Query: "Comprehensive analysis of AI ethics and governance"
Mode: deep
Provider: anthropic
Model: claude-sonnet-4
Max Loops: 20
```

**Immediate Output:**
```
✅ Research Triggered Successfully!
Session ID: xyz789
Mode: DEEP
⏳ Running in background (~10-30 min)
```

**After 15-25 minutes:**

Webhook receives comprehensive 15,000+ character report.

---

## 🔧 Troubleshooting

### Issue 1: Component won't load

**Error:** `Extra inputs are not permitted`

**Solution:**
- Fixed! We changed `StrInput(password=True)` to `SecretStrInput`
- Restart Langflow: `langflow run`

---

### Issue 2: No webhook received

**Symptoms:**
- Research triggered successfully
- Session ID returned
- But no webhook callback

**Solutions:**

1. **Check webhook URL is correct:**
   ```bash
   # Your webhook URL should look like:
   https://flow.agenthive.tech/api/v1/webhook/5db8ef11-2c02-409c-b816-dcf6cfcbbca9
   ```

2. **Verify API key is correct:**
   ```bash
   # Test manually:
   curl -X POST "https://flow.agenthive.tech/api/v1/webhook/YOUR-ID" \
     -H "x-api-key: sk-YOUR-KEY" \
     -H "Content-Type: application/json" \
     -d '{"test": "data"}'
   ```

3. **Check Docker logs:**
   ```bash
   docker compose logs --tail=100 | grep -i webhook

   # You should see:
   # [WEBHOOK] Sending callback to: https://flow.agenthive.tech...
   # [WEBHOOK] Using custom headers: ['x-api-key']
   # [WEBHOOK] Successfully sent callback
   ```

4. **Verify Langflow webhook is active:**
   - Go to Langflow UI
   - Check webhook component is connected
   - Ensure flow is saved

---

### Issue 3: Research takes too long

**Solutions:**

1. **Use Quick Mode:**
   - Research Mode: `quick`
   - Max Loops: `1`
   - Expected time: 2-5 minutes

2. **Check LLM provider is responding:**
   ```bash
   docker compose logs --tail=50 | grep -i error
   ```

3. **Verify model is available:**
   - OpenAI: `gpt-4o`, `gpt-4o-mini`
   - Anthropic: `claude-sonnet-4`
   - Google: `gemini-2.0-flash-exp`

---

### Issue 4: Ngrok URL not accessible

**Symptoms:**
- Error: "Could not connect to Deep Research API"
- Timeout errors

**Solutions:**

1. **Check ngrok is running:**
   ```bash
   # You should see:
   Session Status: online
   Forwarding: https://YOUR-ID.ngrok-free.app -> http://localhost:8000
   ```

2. **Test ngrok URL:**
   ```bash
   curl https://88e4a27a7f4f.ngrok-free.app/docs

   # Should return HTML page
   ```

3. **Check Docker is running:**
   ```bash
   docker compose ps

   # Should show:
   # enterprise-deep-research   Up (healthy)
   ```

4. **Restart ngrok if needed:**
   ```bash
   ngrok http 8000
   # Copy new URL to component
   ```

---

## 🏗️ Technical Architecture

### Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        LANGFLOW                             │
│                                                             │
│  ┌──────────────────────────────────────────────────┐     │
│  │  Async Webhook Component                         │     │
│  │  - Collects inputs                               │     │
│  │  - Builds payload with webhook_headers           │     │
│  │  - POSTs to /deep-research                       │     │
│  └──────────────┬───────────────────────────────────┘     │
│                 │                                           │
└─────────────────┼───────────────────────────────────────────┘
                  │
                  ▼ POST /deep-research
┌─────────────────────────────────────────────────────────────┐
│                   DEEP RESEARCH API                         │
│                   (via Ngrok Tunnel)                        │
│                                                             │
│  ┌──────────────────────────────────────────────────┐     │
│  │  FastAPI Endpoint: /deep-research                │     │
│  │  - Validates request (ResearchRequest model)     │     │
│  │  - Extracts webhook_headers                      │     │
│  └──────────────┬───────────────────────────────────┘     │
│                 │                                           │
│                 ▼                                           │
│  ┌──────────────────────────────────────────────────┐     │
│  │  ResearchService.conduct_research()              │     │
│  │  - Starts research in background                 │     │
│  │  - Returns session_id immediately                │     │
│  └──────────────┬───────────────────────────────────┘     │
│                 │                                           │
│                 │ (Background Process)                      │
│                 ▼                                           │
│  ┌──────────────────────────────────────────────────┐     │
│  │  Research Agent Graph                            │     │
│  │  - Runs LangGraph workflow                       │     │
│  │  - Performs web research                         │     │
│  │  - Generates report (2-30 min)                   │     │
│  └──────────────┬───────────────────────────────────┘     │
│                 │                                           │
│                 ▼ (When complete)                           │
│  ┌──────────────────────────────────────────────────┐     │
│  │  send_webhook_callback()                         │     │
│  │  - Merges custom_headers with defaults          │     │
│  │  - POSTs to webhook_url with x-api-key          │     │
│  │  - Includes full research report in payload     │     │
│  └──────────────┬───────────────────────────────────┘     │
│                 │                                           │
└─────────────────┼───────────────────────────────────────────┘
                  │
                  ▼ POST to webhook_url
┌─────────────────────────────────────────────────────────────┐
│                        LANGFLOW                             │
│                                                             │
│  ┌──────────────────────────────────────────────────┐     │
│  │  Webhook Component                               │     │
│  │  - Receives POST with x-api-key header           │     │
│  │  - Validates API key                             │     │
│  │  - Extracts running_summary                      │     │
│  │  - Outputs to connected components               │     │
│  └──────────────────────────────────────────────────┘     │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Request/Response Flow

#### 1. Initial Request (Trigger)

**Request:**
```http
POST https://88e4a27a7f4f.ngrok-free.app/deep-research
Content-Type: application/json

{
  "query": "What is AI?",
  "minimum_effort": true,
  "provider": "openai",
  "model": "gpt-4o",
  "webhook_url": "https://flow.agenthive.tech/api/v1/webhook/5db8...",
  "webhook_on_complete": true,
  "webhook_headers": {
    "x-api-key": "sk-Cys7...",
    "Content-Type": "application/json"
  }
}
```

**Response (Immediate - < 30s):**
```json
{
  "running_summary": "<div>Initial report...</div>",
  "research_complete": true,
  "research_loop_count": 0,
  "session_id": "7a9f2c31-b8e4-4d6a-9c5e-1f3e2d4b6a8c",
  ...
}
```

#### 2. Webhook Callback (After completion)

**Request (API → Langflow):**
```http
POST https://flow.agenthive.tech/api/v1/webhook/5db8...
Content-Type: application/json
x-api-key: sk-Cys7...

{
  "timestamp": "2025-11-04T12:34:56.789Z",
  "running_summary": "<div>FULL RESEARCH REPORT...</div>",
  "research_complete": true,
  "research_loop_count": 3,
  "sources_gathered": [...],
  "session_id": "7a9f2c31-b8e4-4d6a-9c5e-1f3e2d4b6a8c"
}
```

### Code Changes Summary

| File | What Changed | Why |
|------|--------------|-----|
| `models/research.py` | Added `webhook_headers` field | Allow custom headers in webhook POST |
| `services/research.py` | Updated `send_webhook_callback()` | Merge custom headers before sending |
| `services/research.py` | Updated `conduct_research()` | Accept and pass webhook_headers |
| `routers/research.py` | Forward `webhook_headers` | Pass headers through API layer |
| `langflow/enterprise_deep_research_webhook.py` | **New file** | Async trigger component |

---

## 📊 Comparison: Before vs After

| Feature | Before (Sync) | After (Async) |
|---------|---------------|---------------|
| **Wait Time** | 2-30 minutes | < 30 seconds |
| **Blocking** | Yes | No |
| **Timeouts** | Common | Never |
| **Parallel Requests** | No | Yes |
| **User Experience** | Must wait | Continue working |
| **Scalability** | Poor | Excellent |
| **Reliability** | Timeout issues | Reliable |

---

## 🎓 Key Learnings

### 1. Webhook Headers are Critical

Langflow webhooks require authentication via `x-api-key` header. Without proper header support in the backend, webhooks would fail silently.

### 2. Async Pattern Benefits

- **Responsiveness**: UI never blocks
- **Scalability**: Handle multiple requests
- **Reliability**: No timeout issues
- **UX**: Users can multitask

### 3. Component Design

- **SecretStrInput**: For sensitive data (API keys)
- **Immediate feedback**: Return session ID
- **Clear messaging**: User knows what's happening

---

## 🚀 Next Steps

### For Production Use

1. **Add error handling** in webhook receiver
2. **Store session IDs** for tracking
3. **Add retry logic** for failed webhooks
4. **Monitor webhook delivery** with logs
5. **Set up alerts** for failures

### Enhancement Ideas

1. **Progress updates** via Server-Sent Events
2. **Email notifications** when research completes
3. **Dashboard** to view all research sessions
4. **Webhook retry queue** for failed deliveries

---

## 📚 Additional Resources

- [Langflow Documentation](https://docs.langflow.org/)
- [FastAPI Webhooks Guide](https://fastapi.tiangolo.com/advanced/events/)
- [Ngrok Documentation](https://ngrok.com/docs)

---

## ✅ Summary

You now have a fully functional async webhook integration that:

1. ✅ Triggers deep research without blocking
2. ✅ Runs research in background (2-30 minutes)
3. ✅ Automatically delivers results via webhook
4. ✅ Includes proper authentication (API key)
5. ✅ Provides great user experience

**Result:** Scalable, reliable, non-blocking deep research in Langflow!

---

**Questions or Issues?** Check the [Troubleshooting](#troubleshooting) section or review the [Technical Architecture](#technical-architecture).

**Happy Researching! 🎉**
