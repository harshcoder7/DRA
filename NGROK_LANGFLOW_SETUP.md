# Ngrok + Langflow Setup Guide

## 🔧 Fixes for Your Network Error

### Issue: "Network error, please check your connection to the server"

**Root Causes:**
1. Ngrok tunnel timeout or disconnection
2. Request taking longer than ngrok/Langflow timeout
3. Docker container not accessible through ngrok

---

## ✅ Solution 1: Restart Ngrok (Recommended)

Your ngrok URL may have timed out or disconnected.

### Step 1: Kill existing ngrok session
```bash
pkill ngrok
```

### Step 2: Start new ngrok tunnel
```bash
ngrok http 8000
```

### Step 3: Copy the new HTTPS URL
You'll see output like:
```
Forwarding  https://abc123.ngrok-free.app -> http://localhost:8000
```

### Step 4: Update Langflow component
Paste the NEW ngrok URL into your Langflow component's "Ngrok URL" field.

---

## ✅ Solution 2: Use the Improved Langflow Component

I've created **`enterprise_deep_research_langflow_v2.py`** with:

### New Features:
1. **Research Mode Dropdown**: Quick / Normal / Deep
   - **Quick**: 1 loop only (~2-5 minutes)
   - **Normal**: Standard research (5-10 minutes)
   - **Deep**: Extensive research (10-20 minutes)

2. **Automatic Retry Logic**: Retries 3 times on network errors

3. **Better Error Messages**: Shows troubleshooting tips

### How to Use in Langflow:

1. **Upload the new component:**
   - File: `langflow/enterprise_deep_research_langflow_v2.py`
   - In Langflow, click "Components" → "Custom Component" → Upload

2. **Configure the component:**
   ```
   Research Query: "your question here"
   Research Mode: "normal" (or quick/deep)
   LLM Provider: "openai"
   LLM Model: "gpt-4o" (or leave empty)
   Ngrok URL: "https://7bb40aa6ec09.ngrok-free.app"
   Timeout: 1200 (20 minutes)
   Max Retries: 3
   ```

3. **For Quick Tests:**
   - Use **Research Mode: "quick"**
   - Timeout: 300 seconds (5 minutes)
   - This does only 1 research loop (fastest)

---

## ✅ Solution 3: Increase Timeout Settings

Your research is completing successfully (Docker logs show "200 OK"), but Langflow might be timing out before it receives the response.

### In Langflow Component:
- Set **Timeout** to **1200** seconds (20 minutes)
- For Quick mode: 300 seconds (5 minutes) is enough

### Recommended Timeout by Mode:
- **Quick**: 300s (5 min)
- **Normal**: 900s (15 min)
- **Deep**: 1800s (30 min)

---

## ✅ Solution 4: Test Your Ngrok Connection

### Test in terminal:
```bash
curl https://7bb40aa6ec09.ngrok-free.app/docs
```

**Expected**: You should see HTML for the API docs

**If it fails:**
1. Ngrok tunnel is down → Restart ngrok
2. Docker container is down → Run `docker compose up -d`

---

## 🎯 Quick Start with New Component

### 1. Install the Component
Copy `enterprise_deep_research_langflow_v2.py` to Langflow custom components

### 2. Basic Flow Example
```
[User Input] → [Enterprise Deep Research V2] → [Chat Output]
```

### 3. Component Settings
```yaml
Research Query: "Tell me about quantum computing"
Research Mode: "quick"          # Fast results
LLM Provider: "openai"
LLM Model: "gpt-4o"
Ngrok URL: "https://YOUR_NEW_NGROK_URL.ngrok-free.app"
Timeout: 600                     # 10 minutes
Max Retries: 3
```

### 4. Run the Flow
Click "Run" and wait. The component will:
- Try up to 3 times if network errors occur
- Show progress logs
- Return the research report

---

## 📊 Research Modes Explained

### Quick Mode (minimum_effort=True)
- **Loops**: 1 only
- **Time**: 2-5 minutes
- **Use case**: Quick answers, fact-checking
- **Example**: "What is quantum computing?"

### Normal Mode (default)
- **Loops**: Based on max_loops setting (default: 10)
- **Time**: 5-15 minutes
- **Use case**: Standard research topics
- **Example**: "Explain quantum computing applications"

### Deep Mode (extra_effort=True)
- **Loops**: max_loops + additional effort
- **Time**: 10-30 minutes
- **Use case**: Comprehensive analysis, complex topics
- **Example**: "Comprehensive analysis of quantum computing impact on cryptography"

---

## 🐛 Troubleshooting

### Error: "Connection refused"
**Solution**: Docker container not running
```bash
docker compose up -d
docker compose logs --tail=50
```

### Error: "Timeout waiting for response"
**Solution**: Increase timeout or use Quick mode
```
Timeout: 1200
Research Mode: "quick"
```

### Error: "Ngrok URL unreachable"
**Solution**: Restart ngrok
```bash
pkill ngrok
ngrok http 8000
# Copy new URL to Langflow
```

### Error: "Empty report / No sources"
**Solution**: Check Docker logs for actual error
```bash
docker compose logs --tail=100 | grep -i error
```

---

## 🚀 Best Practices

1. **Start with Quick Mode** when testing
2. **Use Normal Mode** for production
3. **Reserve Deep Mode** for complex research
4. **Always test ngrok URL** before running flow:
   ```bash
   curl https://YOUR_URL.ngrok-free.app/docs
   ```
5. **Check Docker logs** if errors occur:
   ```bash
   docker compose logs -f --tail=50
   ```

---

## 📝 Example Langflow Flow

```
┌─────────────┐
│ Text Input  │ "What is AI?"
└──────┬──────┘
       │
       v
┌─────────────────────────────┐
│ Enterprise Deep Research V2 │
│ Mode: quick                 │
│ Provider: openai            │
│ Timeout: 600s               │
└──────┬──────────────────────┘
       │
       v
┌─────────────┐
│ Chat Output │ Shows report
└─────────────┘
```

---

## 🔑 Key Differences: V1 vs V2 Component

| Feature | V1 (Original) | V2 (New) |
|---------|--------------|----------|
| Research Modes | ❌ No | ✅ Quick/Normal/Deep |
| Retry Logic | ❌ No | ✅ Yes (3 retries) |
| Error Messages | Basic | ✅ Detailed with tips |
| Timeout Handling | Basic | ✅ Mode-specific recommendations |
| Ngrok Optimized | Partial | ✅ Fully optimized |

---

## 🆘 Still Having Issues?

### Check These:
1. ✅ Docker container running: `docker compose ps`
2. ✅ Ngrok tunnel active: `ngrok http 8000`
3. ✅ New ngrok URL in Langflow component
4. ✅ Timeout set to at least 600s
5. ✅ Using "Quick" mode for testing

### View Real-time Logs:
```bash
docker compose logs -f
```

This will show you exactly what's happening during research.

---

## 💡 Pro Tips

1. **Ngrok free tier** has session limits - restart tunnel daily
2. **Use Quick mode** for development/testing
3. **Save your flows** - Langflow can lose state
4. **Monitor Docker logs** during first few runs
5. **Start simple** - test with easy queries first

---

Need help? Check:
- Docker logs: `docker compose logs --tail=100`
- API docs: `https://YOUR_NGROK_URL.ngrok-free.app/docs`
- Ngrok status: `http://127.0.0.1:4040` (ngrok web interface)
