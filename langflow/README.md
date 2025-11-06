# 🏢 Enterprise Deep Research - Langflow Component

This directory contains the Langflow custom component for Enterprise Deep Research.

## 📄 File

**[enterprise_deep_research_langflow.py](enterprise_deep_research_langflow.py)** - Main Langflow component

## 🚀 Quick Start

### 1. Copy to Langflow

```bash
cp enterprise_deep_research_langflow.py ~/.langflow/components/
```

### 2. Restart Langflow

```bash
langflow run --reload
```

### 3. Use in UI

Look for **"Enterprise Deep Research"** 🏢 component in Langflow

## 📖 Documentation

- **Architecture**: [../docs/LATEST_ARCHITECTURE.md](../docs/LATEST_ARCHITECTURE.md)
- **Steering Guide**: [../HUMAN_IN_THE_LOOP_GUIDE.md](../HUMAN_IN_THE_LOOP_GUIDE.md)
- **Project README**: [../README.md](../README.md)

## ⚙️ Component Features

### Inputs
- **Research Query** (text, required) - Your research question
- **LLM Provider** (dropdown) - openai, anthropic, google, groq, sambnova
- **LLM Model** (text) - Specific model name (optional, uses provider default)
- **Max Research Loops** (1-30, default: 10) - Research iteration limit
- **Enable Steering** (boolean) - Enable human-in-the-loop guidance
- **Steering Message** (text) - Optional steering command
- **Ngrok URL** (text, optional) - 🌐 **Your ngrok URL** (e.g., `https://abc123.ngrok-free.app`)
- **API URLs (Fallback)** (list, default: localhost:8000) - Fallback URLs if ngrok not used
- **API Key** (password, optional) - 🔑 Optional API key for authentication
- **Timeout** (60-1800s, default: 1200s) - Request timeout (increased for ngrok)

### Outputs
1. **Research Report** - Full report with metadata footer
2. **Full JSON Response** - Complete API response with all data
3. **Text Output** - Plain text report only
4. **Research Metadata** - Provider, model, loops, sources count, session ID
5. **Sources & Citations** - Formatted list of all sources with URLs

## 🔧 Configuration Examples

### Quick Research (1-2 minutes)
```yaml
LLM Provider: groq
LLM Model: llama-3.3-70b-versatile
Max Research Loops: 5
```

### Balanced Research (3-5 minutes)
```yaml
LLM Provider: openai
LLM Model: o3-mini
Max Research Loops: 10
```

### Deep Research (5-10 minutes)
```yaml
LLM Provider: anthropic
LLM Model: claude-sonnet-4
Max Research Loops: 20
Enable Steering: true
```

## 🎯 Specialized Research Modes

### Academic Research
```yaml
LLM Provider: openai
LLM Model: gpt-4o
Steering Message: "Focus on peer-reviewed academic sources and recent papers"
```

### Enterprise Analysis
```yaml
LLM Provider: google
LLM Model: gemini-2.5-pro
Steering Message: "Include LinkedIn company data and GitHub repositories"
```

### Technical Deep Dive
```yaml
LLM Provider: anthropic
LLM Model: claude-sonnet-4-thinking
Max Research Loops: 20
Steering Message: "Prioritize technical details and code examples"
```

## 🧠 Multi-Provider Support

The component supports 5 LLM providers with their default models:

| Provider | Default Model | Alternative Models |
|----------|---------------|-------------------|
| **OpenAI** | `o3-mini` | `o4-mini`, `gpt-4o`, `o3-mini-reasoning` |
| **Anthropic** | `claude-sonnet-4` | `claude-sonnet-4-thinking`, `claude-3-7-sonnet` |
| **Google** | `gemini-2.5-pro` | `gemini-1.5-pro-latest`, `gemini-1.5-flash-latest` |
| **Groq** | `deepseek-r1-distill-llama-70b` | `llama-3.3-70b-versatile` |
| **SambaNova** | `DeepSeek-V3-0324` | - |

Leave the **LLM Model** field empty to use the provider's default model.

## 🐳 Docker Integration

The component connects to the Enterprise Deep Research API backend:

```bash
# Start full stack (backend + frontend)
cd enterprise-deep-research
docker compose up -d

# Component will connect to http://localhost:8000/deep-research
```

## 🔄 Human-in-the-Loop Steering

Enable steering to guide research in real-time:

```yaml
Enable Steering: true
Steering Message: "Focus more on recent 2025 developments and skip historical context"
```

Steering allows you to:
- Redirect research focus mid-execution
- Prioritize specific topics
- Skip irrelevant areas
- Request specific data sources

## 🧪 Testing

### Test API Backend
```bash
# Start backend
python -m uvicorn app:app --host 0.0.0.0 --port 8000

# Test endpoint
curl -X POST http://localhost:8000/deep-research \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the benefits of Langflow?",
    "provider": "openai",
    "max_loops": 5
  }'
```

### Test Component in Langflow
1. Add component to canvas
2. Enter query: "What are the benefits of Langflow?"
3. Select provider: "openai"
4. Click Run
5. Check outputs in connected components

## 🌐 Network Configuration

### Using Ngrok (Recommended for Remote Access) 🚀
```yaml
# Step 1: Start your backend
docker compose up -d
# OR
python -m uvicorn app:app --host 0.0.0.0 --port 8000

# Step 2: Start ngrok in another terminal
ngrok http 8000

# Step 3: Copy the ngrok URL from terminal
# Example: https://abc123.ngrok-free.app

# Step 4: In Langflow component, paste the URL:
Ngrok URL: https://abc123.ngrok-free.app
Timeout: 1200  # Increase timeout for ngrok latency
```

**Why use ngrok?**
- ✅ Access your API from anywhere (cloud Langflow, other machines)
- ✅ HTTPS automatically provided
- ✅ No firewall configuration needed
- ✅ Perfect for demos and testing

**Ngrok Tips:**
- Free tier gives random URL each restart
- Paid tier ($8/mo) gives static URLs
- Component auto-detects http/https
- Increase timeout to 1200-1800s for long research

### Local Development
```yaml
Ngrok URL: (leave empty)
API URLs: ["http://localhost:8000"]
```

### Docker to Host
```yaml
Ngrok URL: (leave empty)
API URLs: ["http://host.docker.internal:8000"]
```

### Remote Server
```yaml
Ngrok URL: https://your-server.com
# OR
API URLs: ["https://your-server.com"]
```

The component will try ngrok URL first, then fallback URLs in order until one succeeds.

## 📊 Output Examples

### Research Report Output
```
# Enterprise AI Research Report

## Executive Summary
...

## Current Trends
...

## Sources
[1] https://...
[2] https://...

---
**Research Metadata:**
- **Provider**: openai
- **Model**: o3-mini
- **Research Loops**: 3
- **Sources Found**: 25
- **Session ID**: abc-123-def-456
```

### Sources Output
```
**Sources & Citations (25 total):**

**[1] The Future of Enterprise AI**
- URL: https://example.com/article
- Preview: Recent developments in enterprise artificial intelligence...

**[2] Langflow Documentation**
- URL: https://docs.langflow.org
- Preview: Complete guide to building AI workflows...

...
```

## 🔐 Security Notes

### LLM API Keys (Backend)
- API keys (OpenAI, Anthropic, etc.) are configured on the **backend server** (in `.env` file)
- The Langflow component **does not need LLM API keys**
- All LLM calls happen server-side
- Component only sends the query and configuration

### Optional API Key Authentication (Ngrok)
When using ngrok, your API is publicly accessible. For security, you can add authentication:

**Note**: The current backend doesn't enforce API key validation by default. The `api_key` field in the component is prepared for future use or custom authentication middleware.

**To add API key authentication to your backend:**

1. Add this to `app.py`:
```python
from fastapi import Header, HTTPException

async def verify_api_key(x_api_key: str = Header(None)):
    """Verify API key from header"""
    expected_key = os.getenv("API_SECRET_KEY")
    if expected_key and x_api_key != expected_key:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

# Add dependency to your endpoint
@app.post("/deep-research", dependencies=[Depends(verify_api_key)])
async def deep_research(...):
    ...
```

2. Set secret in `.env`:
```bash
API_SECRET_KEY=your-secret-key-here
```

3. Use in Langflow component:
```yaml
API Key: your-secret-key-here
```

**Without API key authentication:**
- Anyone with your ngrok URL can use your API
- Your LLM API keys will be consumed
- Consider using only for testing/demos

## 🚨 Troubleshooting

### Connection Failed (Local)
```
Error: Could not connect to Enterprise Deep Research API
```
**Solution**: Ensure backend is running:
```bash
# Check if running
curl http://localhost:8000/docs

# Start backend
docker compose up -d
# OR
python -m uvicorn app:app --host 0.0.0.0 --port 8000
```

### Connection Failed (Ngrok)
```
Error: Could not connect to https://abc123.ngrok-free.app
```
**Solutions**:
1. Check ngrok is running: `ngrok http 8000`
2. Verify ngrok URL hasn't changed (free tier changes URL on restart)
3. Copy the HTTPS URL from ngrok terminal (not HTTP)
4. Ensure backend is running before starting ngrok

### Timeout Error
```
Error: Timeout error (waited 1200s)
```
**Solutions**:
- Increase timeout to 1800s for deep research
- Reduce max_loops (try 5-10 instead of 20)
- Use faster LLM provider (groq is fastest)
- Check ngrok latency (free tier can be slow)

### Invalid Provider
```
Error: API request failed with status 400
```
**Solution**: Check that selected provider has API key configured in backend `.env`

### Ngrok Free Tier Warning
```
ngrok - Visit https://ngrok.com/free to claim your free static subdomain
```
**Note**: This is just a warning. Your URL still works, but changes each restart.
**Solution**: Upgrade to paid tier for static URLs ($8/mo)

### SSL Certificate Error (Ngrok)
```
Error: SSL: CERTIFICATE_VERIFY_FAILED
```
**Solution**: Component uses HTTPS by default. This shouldn't happen with ngrok. If it does:
- Ensure you're using the HTTPS URL (not HTTP)
- Update requests library: `pip install -U requests`

## 📚 More Information

- **Complete Setup**: See [../README.md](../README.md)
- **Architecture Details**: See [../docs/LATEST_ARCHITECTURE.md](../docs/LATEST_ARCHITECTURE.md)
- **Steering Guide**: See [../HUMAN_IN_THE_LOOP_GUIDE.md](../HUMAN_IN_THE_LOOP_GUIDE.md)
- **Benchmarks**: See [../benchmarks/README.md](../benchmarks/README.md)

## 💡 Tips

1. **Start small**: Use 5 loops for initial testing
2. **Choose the right model**: Fast models (Groq) for quick research, reasoning models (o3-mini, Claude) for deep analysis
3. **Use steering**: Guide research to avoid wasted searches
4. **Check sources**: Use the Sources output to verify citations
5. **Monitor timeout**: Increase for complex queries with many loops

---

**Version**: 0.6.5
**Compatible with**: Langflow 1.0+
**Backend Port**: 8000
