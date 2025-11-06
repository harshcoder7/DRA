# 🚀 Quick Reference Card

## ⚡ 30-Second Setup

```yaml
Component: Enterprise Deep Research (Async Webhook)

Required Fields:
  Query: "your research question"
  Research Mode: quick/normal/deep
  Provider: openai
  Model: gpt-4o
  Ngrok URL: https://YOUR-ID.ngrok-free.app
  Webhook URL: https://flow.agenthive.tech/api/v1/webhook/YOUR-FLOW-ID
  API Key: sk-YOUR-API-KEY
```

## 📝 What You Get

**Immediate Response:**
```
✅ Research Triggered!
Session ID: abc123
⏳ Running in background...
```

**Later (via webhook):**
- Full research report
- Sources & citations
- Metadata

## 🔧 Quick Commands

```bash
# Check Docker
docker compose ps

# Check ngrok
curl https://YOUR-NGROK-URL/docs

# Test webhook
curl -X POST "https://88e4a27a7f4f.ngrok-free.app/deep-research" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "test",
    "minimum_effort": true,
    "provider": "openai",
    "model": "gpt-4o",
    "webhook_url": "YOUR-WEBHOOK-URL",
    "webhook_on_complete": true,
    "webhook_headers": {"x-api-key": "YOUR-KEY"}
  }'

# View logs
docker compose logs --tail=50 | grep -i webhook
```

## 🐛 Common Fixes

| Problem | Solution |
|---------|----------|
| Component won't load | Fixed - restart Langflow |
| No webhook received | Check API key & webhook URL |
| Timeout errors | Use "quick" mode for testing |
| Ngrok not accessible | Restart ngrok, update URL |

## ⏱️ Expected Times

- **Quick Mode**: 2-5 minutes
- **Normal Mode**: 5-15 minutes
- **Deep Mode**: 10-30 minutes
- **Component Response**: < 30 seconds

## 📂 Files Modified

1. ✅ `models/research.py` - Added webhook_headers
2. ✅ `services/research.py` - Updated callback
3. ✅ `routers/research.py` - Forward headers
4. ✅ `langflow/enterprise_deep_research_webhook.py` - New component

## 🎯 URLs You Need

| What | Example |
|------|---------|
| Ngrok | `https://88e4a27a7f4f.ngrok-free.app` |
| Langflow Webhook | `https://flow.agenthive.tech/api/v1/webhook/5db8ef11-...` |
| API Key | `sk-Cys7ErbPbhtuGoILNbWhXytmpEXUbOgs_KjVPLmXT_4` |

## ✅ Checklist

- [ ] Docker running
- [ ] Ngrok active
- [ ] Langflow running
- [ ] Component added
- [ ] Webhook URL configured
- [ ] API key added
- [ ] Test with quick mode

**Ready!** 🚀

---

**Full Guide:** See [COMPLETE_WEBHOOK_SETUP_GUIDE.md](COMPLETE_WEBHOOK_SETUP_GUIDE.md)
