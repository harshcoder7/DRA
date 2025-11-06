# How to Reload the Updated Langflow Component

## ✅ Component Updated!

I've added the **Research Mode dropdown** to your component:
- File: `langflow/enterprise_deep_research_langflow.py`

## 🔄 How to See the New Dropdown in Langflow

### Method 1: Reload Langflow (Recommended)

**If you're running Langflow locally:**

```bash
# Stop Langflow
# Press Ctrl+C in the terminal where Langflow is running

# Restart Langflow
langflow run

# Or if using a specific port:
langflow run --port 7860
```

**If you're running Langflow in Docker:**

```bash
docker restart langflow_container_name
```

---

### Method 2: Reimport the Component

1. **In Langflow UI**, go to your flow
2. **Delete the old component** from your canvas
3. Click **"Custom Components"** in the left sidebar
4. Click **"+ New Custom Component"**
5. Click **"Upload Python File"**
6. Select: `enterprise_deep_research_langflow.py`
7. **Drag** the new component to your canvas

---

### Method 3: Clear Browser Cache

Sometimes Langflow caches components in your browser:

1. **Open DevTools** (F12 or Right-click → Inspect)
2. **Right-click the reload button** in your browser
3. Select **"Empty Cache and Hard Reload"**
4. Close and reopen Langflow

---

## 🎯 What You Should See Now

After reloading, your component will have:

### New Input Field:
```
Research Mode: [Dropdown ▼]
  ├─ quick
  ├─ normal  ← default
  └─ deep
```

### Field Details:
- **Position**: Right after "Research Query", before "LLM Provider"
- **Type**: Dropdown with 3 options
- **Default**: "normal"
- **Info text**: Shows time estimates for each mode

---

## 📊 Research Mode Options Explained

### 🚀 Quick Mode
- **Time**: ~2-5 minutes
- **Loops**: 1 only
- **API Parameter**: `minimum_effort=True`
- **Best for**: Fast answers, simple questions

### 📈 Normal Mode (Default)
- **Time**: ~5-15 minutes
- **Loops**: Based on max_loops setting (default: 10)
- **API Parameter**: (standard)
- **Best for**: Most research tasks

### 🔬 Deep Mode
- **Time**: ~10-30 minutes
- **Loops**: max_loops + extra effort
- **API Parameter**: `extra_effort=True`
- **Best for**: Comprehensive analysis, complex topics

---

## 🧪 Test the New Dropdown

### Simple Test Flow:

1. **Add the component** to your canvas
2. **Set Research Query**: "What is AI?"
3. **Select Research Mode**: "quick"  ← Try this first!
4. **Set Ngrok URL**: Your ngrok URL
5. **Set Timeout**: 300 (5 minutes is enough for quick mode)
6. **Run the flow**

You should see in the logs:
```
⚡ Quick mode: 1 research loop only (~2-5 min)
🎯 Mode: QUICK
```

---

## 🔍 Verify It's Working

### Check the Component Inputs:

After reloading, you should see these fields **in order**:

1. ✅ Research Query (text input)
2. ✅ **Research Mode** (dropdown) ← **NEW!**
3. ✅ LLM Provider (dropdown)
4. ✅ LLM Model (text input)
5. ✅ Max Research Loops (integer)
6. ✅ Enable Steering (boolean)
7. ✅ Steering Message (text)
8. ✅ Ngrok URL (text)
9. ✅ API URLs (list)
10. ✅ Timeout (integer)

### Check the Component Icon:
- Icon: 🏢
- Name: "Enterprise Deep Research"
- Description: Should mention "specialized search agents"

---

## 🐛 Troubleshooting

### Problem: Dropdown Still Not Showing

**Solution 1: Force Reload Component**
```bash
# In Langflow directory
rm -rf ~/.langflow/  # Clear Langflow cache
langflow run
```

**Solution 2: Check File Location**
Make sure the file is at:
```
enterprise-deep-research/
└── langflow/
    └── enterprise_deep_research_langflow.py  ← This file
```

**Solution 3: Verify File Contents**
```bash
# Check if the dropdown is in the file
grep -A 5 "research_mode" langflow/enterprise_deep_research_langflow.py
```

You should see:
```python
DropdownInput(
    name="research_mode",
    display_name="Research Mode",
    info="Quick (1 loop, ~2-5 min), Normal (standard, ~5-15 min), or Deep (comprehensive, ~10-30 min)",
    options=["quick", "normal", "deep"],
    value="normal",
),
```

---

## ✨ What Was Changed

### Added to Component:

1. **New Import** (already had it): `DropdownInput`

2. **New Input Field**:
```python
DropdownInput(
    name="research_mode",
    display_name="Research Mode",
    info="Quick (1 loop, ~2-5 min), Normal (standard, ~5-15 min), or Deep (comprehensive, ~10-30 min)",
    options=["quick", "normal", "deep"],
    value="normal",
),
```

3. **Updated `_make_api_request` method**:
```python
# Determine research mode settings
extra_effort = False
minimum_effort = False

research_mode = getattr(self, 'research_mode', 'normal')

if research_mode == "quick":
    minimum_effort = True
    self.log("⚡ Quick mode: 1 research loop only (~2-5 min)")
elif research_mode == "deep":
    extra_effort = True
    self.log("🔍 Deep mode: Extensive research with extra loops (~10-30 min)")
else:
    self.log("📊 Normal mode: Standard research loops (~5-15 min)")

# Added to payload:
payload = {
    "query": self.query,
    "provider": self.provider,
    "max_loops": self.max_loops,
    "extra_effort": extra_effort,          # ← NEW
    "minimum_effort": minimum_effort,      # ← NEW
}
```

4. **Updated Logging**:
```python
self.log(f"🎯 Mode: {research_mode.upper()}")
```

5. **Updated Metadata**:
```python
footer += f"- **Mode**: {research_mode.upper()}\n"
```

---

## 📝 Example Usage

### Quick Research (Testing):
```yaml
Query: "What is machine learning?"
Research Mode: quick
Provider: openai
Model: gpt-4o
Timeout: 300
```

### Normal Research (Production):
```yaml
Query: "Explain quantum computing applications"
Research Mode: normal
Provider: openai
Model: gpt-4o
Max Loops: 10
Timeout: 900
```

### Deep Research (Comprehensive):
```yaml
Query: "Comprehensive analysis of AI ethics and regulations"
Research Mode: deep
Provider: openai
Model: gpt-4o
Max Loops: 15
Timeout: 1800
```

---

## 🎉 You're All Set!

After reloading Langflow, you should see the **Research Mode dropdown** with three options:
- ⚡ quick
- 📊 normal
- 🔬 deep

Start with **quick mode** for testing! 🚀
