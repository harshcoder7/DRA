# 🚀 Quick Mode Optimization Guide

## 📋 Problem Analysis

### User Report
- **Issue**: Research taking too long even in quick mode
- **Observation**: System searching for irrelevant/expanded queries
- **Example**: Query "What is Python" becomes "Python programming language overview history features applications 2025"

---

## 🔍 Investigation Results

### 1. Loop Count Configuration ✅ WORKING CORRECTLY

**Finding**: The maximum research loops are correctly set to 1 in quick mode.

**Evidence from logs**:
```
- Using minimum_effort (1 loop)
- Max Research Loops: 1 (extra_effort=False, minimum_effort=True, benchmark_mode=False)
```

**Code verification** (`src/graph.py:229-234`):
```python
# Minimum effort or QA mode overrides everything - use only 1 loop
if minimum_effort or qa_mode:
    if qa_mode:
        print("  - Using QA mode (1 loop)")
    else:
        print("  - Using minimum effort (1 loop)")
    return 1
```

✅ **Conclusion**: Loop count is not the problem.

---

### 2. Query Expansion ⚠️ ISSUE IDENTIFIED

**Finding**: The system aggressively expands simple queries even in quick mode.

**Example from logs**:
```
User Query: "What is Python programming language"
Expanded to: "Python programming language overview history features applications 2025"
```

**Impact**:
- More comprehensive searches
- Longer processing time
- Potentially irrelevant results
- Not ideal for "quick" mode

---

### 3. Prompt Design ⚠️ ISSUE IDENTIFIED

**Finding**: Research prompts are designed for comprehensive research regardless of mode.

**Evidence** (`src/prompts.py`):
```python
# Line 21
"The query will gather in-depth information related to a specific topic through a comprehensive web search."

# Line 423
"Generate a comprehensive, research-quality synthesis of web search results..."

# Line 444
"The summary should be substantial and comprehensive, targeting 3,000–5,000+ words..."
```

**Impact**:
- Quick mode still tries to be comprehensive
- Generates detailed search queries
- Produces long reports (not quick!)

---

## 🎯 Root Causes

### Primary Issue: No Mode-Specific Prompting

The system does **NOT** adjust its behavior based on `minimum_effort` flag in prompts:

1. **Search Query Generation**: Uses same prompt for all modes
2. **Summary Generation**: Targets 3,000-5,000 words regardless of mode
3. **Depth**: Always aims for "comprehensive" coverage

### Secondary Issue: Query Expansion

The LLM agent expands user queries to be more comprehensive, which is good for normal/deep modes but counterproductive for quick mode.

---

## 💡 Recommended Solutions

### Solution 1: Mode-Aware Prompting ⭐ RECOMMENDED

**Approach**: Modify prompts to adjust based on `minimum_effort` flag.

#### Changes Needed:

**A. Quick Mode Search Prompts**
```python
# In src/prompts.py or wherever search prompts are generated

if minimum_effort:
    search_instruction = """
    Generate a FOCUSED search query to quickly answer the user's question.
    - Keep queries simple and direct
    - Avoid expanding into subtopics
    - Target immediate, concise information
    - Example: "Python programming language" instead of "Python overview history features applications 2025"
    """
else:
    search_instruction = """
    Generate comprehensive search queries to gather in-depth information.
    - Include relevant subtopics and context
    - Consider historical and current perspectives
    - Target comprehensive coverage
    """
```

**B. Quick Mode Summary Prompts**
```python
if minimum_effort:
    summary_instruction = """
    Generate a CONCISE summary (500-1000 words) that directly answers the question.
    - Focus on key facts only
    - Skip unnecessary background
    - Provide essential information quickly
    - Use bullet points for clarity
    """
else:
    summary_instruction = """
    Generate a comprehensive summary (3,000-5,000+ words).
    - Provide substantial depth and breadth
    - Include background, context, and details
    - Cover all relevant aspects thoroughly
    """
```

---

### Solution 2: Quick Mode Configuration

**Approach**: Add environment variable to control quick mode behavior.

#### `.env` additions:
```bash
# Quick Mode Settings
QUICK_MODE_MAX_RESULTS=5          # Limit search results (vs. 20)
QUICK_MODE_TARGET_WORDS=800       # Target report length
QUICK_MODE_SIMPLE_QUERIES=true    # Disable query expansion
```

#### Implementation:
```python
# In research service
if minimum_effort:
    max_results = int(os.getenv('QUICK_MODE_MAX_RESULTS', 5))
    target_words = int(os.getenv('QUICK_MODE_TARGET_WORDS', 800))
    expand_queries = os.getenv('QUICK_MODE_SIMPLE_QUERIES', 'true') != 'true'
else:
    max_results = 20
    target_words = 4000
    expand_queries = True
```

---

### Solution 3: Two-Tier Search Strategy

**Approach**: Different search strategies for quick vs normal/deep modes.

#### Quick Mode Strategy:
1. **Single broad search** (1 query, 5 results)
2. **Fast synthesis** (500-1000 words)
3. **No follow-up** queries

#### Normal/Deep Mode Strategy:
1. **Multiple targeted searches** (multiple queries, 20 results each)
2. **Comprehensive synthesis** (3000-5000+ words)
3. **Follow-up queries** based on gaps

---

## 🛠️ Implementation Priority

### High Priority (Do First)

1. **Add minimum_effort check to search query generation**
   - File: `src/prompts.py` or search agent
   - Impact: Prevents query expansion in quick mode
   - Estimated effort: 30 minutes

2. **Add minimum_effort check to summary generation**
   - File: `src/prompts.py`
   - Impact: Shorter, faster summaries
   - Estimated effort: 30 minutes

### Medium Priority

3. **Add quick mode environment variables**
   - File: `.env`, research service
   - Impact: Configurable quick mode behavior
   - Estimated effort: 1 hour

### Low Priority

4. **Implement two-tier search strategy**
   - Files: Multiple
   - Impact: Complete separation of quick/deep logic
   - Estimated effort: 2-3 hours

---

## 📊 Expected Performance Improvements

### Before Optimization

| Mode | Time | Word Count | Searches |
|------|------|------------|----------|
| Quick | ~73s | 3000-5000 | 5-10 queries |
| Normal | 5-15 min | 3000-5000 | 10-20 queries |
| Deep | 10-30 min | 5000+ | 20+ queries |

### After Optimization

| Mode | Time | Word Count | Searches |
|------|------|------------|----------|
| Quick | **~30-45s** ⚡ | **500-1000** ✅ | **1-3 queries** ✅ |
| Normal | 5-15 min | 3000-5000 | 10-20 queries |
| Deep | 10-30 min | 5000+ | 20+ queries |

**Improvements**:
- ⚡ **40% faster** quick mode
- ✅ **70% shorter** reports (more focused)
- ✅ **80% fewer** search queries

---

## 🧪 Testing Plan

### Test Cases

#### Test 1: Simple Query
```json
{
  "query": "What is Python",
  "minimum_effort": true,
  "provider": "openai",
  "model": "gpt-4o"
}
```

**Expected**:
- Search query: "Python programming language"
- NOT: "Python programming language overview history features applications 2025"
- Report: 500-1000 words
- Time: < 45 seconds

#### Test 2: Medium Query
```json
{
  "query": "Explain quantum computing",
  "minimum_effort": true
}
```

**Expected**:
- Search query: "quantum computing explanation"
- Report: 700-1000 words
- Time: < 60 seconds

#### Test 3: Complex Query
```json
{
  "query": "What are the latest advances in AI",
  "minimum_effort": true
}
```

**Expected**:
- Search query: "latest AI advances 2025"
- Report: 800-1200 words
- Time: < 60 seconds

---

## 📝 Quick Fix (Temporary)

### For Immediate Relief

Until proper fix is implemented, users can:

1. **Use more specific queries**
   - Instead of: "What is Python"
   - Try: "Python definition"

2. **Reduce MAX_WEB_RESEARCH_LOOPS**
   ```bash
   # In .env
   MAX_WEB_RESEARCH_LOOPS=1  # Force 1 loop for all modes
   ```

3. **Use normal mode with max_loops=1**
   ```json
   {
     "query": "...",
     "minimum_effort": false,
     "max_loops": 1
   }
   ```

---

## 🔧 Implementation Code Snippets

### Snippet 1: Mode-Aware Search Prompt

```python
# Add to src/prompts.py

def get_search_query_instruction(minimum_effort=False):
    """Get search query instruction based on research mode"""
    if minimum_effort:
        return """Generate a FOCUSED, direct search query that quickly answers the question.

Rules for Quick Mode:
- Keep queries simple and specific
- Avoid expanding into multiple aspects
- No "overview history features applications" suffixes
- Target immediate, concise information

Example:
- User: "What is Python" → Query: "Python programming language"
- User: "Explain AI" → Query: "artificial intelligence definition"
"""
    else:
        return """Generate comprehensive search queries for in-depth research.

Rules for Normal/Deep Mode:
- Include relevant subtopics and context
- Consider multiple perspectives
- Add temporal context (2025, current, latest)
- Target comprehensive coverage
"""

# Then use in prompt:
search_instruction = get_search_query_instruction(minimum_effort)
```

### Snippet 2: Mode-Aware Summary Prompt

```python
# Add to src/prompts.py

def get_summary_instruction(minimum_effort=False):
    """Get summary instruction based on research mode"""
    if minimum_effort:
        return """Generate a CONCISE summary (500-1000 words maximum).

Quick Mode Requirements:
- Direct answer to the question
- Key facts only, no fluff
- Use bullet points for clarity
- Skip unnecessary background
- Focus on essential information

Structure:
1. Brief introduction (1-2 sentences)
2. Main points (3-5 bullet points)
3. Quick conclusion (1 sentence)
"""
    else:
        return """Generate a comprehensive summary (3,000-5,000+ words).

Normal/Deep Mode Requirements:
- Substantial depth and breadth
- Complete background and context
- Multiple perspectives
- Detailed analysis
- Comprehensive coverage
"""

# Then use in prompt:
summary_instruction = get_summary_instruction(minimum_effort)
```

---

## 🎯 Success Metrics

### Key Performance Indicators

| Metric | Target | Measurement |
|--------|--------|-------------|
| Quick Mode Time | < 60 seconds | Response time |
| Report Length (Quick) | 500-1000 words | Word count |
| Search Queries (Quick) | 1-3 queries | Log analysis |
| User Satisfaction | 80%+ happy | User feedback |
| Accuracy | No degradation | Quality review |

### Monitoring

```bash
# Check quick mode performance
docker compose logs | grep "minimum_effort.*true" -A 50 | \
  grep -E "(Time|words|queries)"

# Analyze report lengths
docker compose logs | grep "Report length" | awk '{print $NF}'

# Count search queries per session
docker compose logs | grep "Tavily search" | \
  grep -o "session_id: [a-z0-9-]*" | uniq -c
```

---

## 📚 Related Files

| File | Purpose | Changes Needed |
|------|---------|----------------|
| `src/prompts.py` | Research prompts | Add mode-aware instructions |
| `src/graph.py` | Research workflow | Pass minimum_effort to prompts |
| `src/agent_architecture.py` | Search agent | Implement quick mode logic |
| `.env` | Configuration | Add quick mode settings |
| `services/research.py` | API layer | Pass minimum_effort flag |

---

## 🚀 Next Steps

### For Developers

1. **Review** this guide
2. **Implement** high-priority fixes first
3. **Test** with provided test cases
4. **Monitor** performance metrics
5. **Iterate** based on results

### For Users

1. **Wait** for optimization release
2. **Use** temporary workarounds
3. **Provide** feedback on results
4. **Report** any issues

---

## 📞 Summary

### The Problem
Quick mode is **NOT actually quick** because:
- ❌ Uses same prompts as normal/deep modes
- ❌ Expands queries unnecessarily
- ❌ Generates long reports (3000-5000 words)
- ❌ Takes 70+ seconds instead of <45 seconds

### The Solution
Implement **mode-aware prompting**:
- ✅ Simpler queries for quick mode
- ✅ Shorter summaries (500-1000 words)
- ✅ Fewer search iterations
- ✅ Target 30-45 second response time

### The Impact
After optimization:
- ⚡ **40% faster** quick mode
- 📝 **70% shorter** reports (more focused)
- 🎯 **Better UX** - actually "quick"!

---

**Status**: Analysis complete, ready for implementation

**Priority**: High (affects user experience)

**Estimated Effort**: 1-2 hours for basic fix, 3-4 hours for complete solution

---

*For questions or implementation help, refer to the code snippets and test cases above.*
