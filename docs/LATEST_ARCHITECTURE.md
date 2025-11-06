# Enterprise Deep Research - Complete System Architecture

## 🎯 Overview

Enterprise Deep Research (EDR) is an **advanced multi-agent AI research system** that performs comprehensive enterprise-grade research with specialized search agents, human-in-the-loop steering, data visualization, and enterprise tool integration. The system features a **FastAPI backend with React frontend** for interactive research with real-time progress tracking and steering capabilities.

---

## 🏗️ System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          USER INTERFACES                                 │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────────┐          │
│  │   React UI   │      │     cURL     │      │    Python    │          │
│  │ (Port 8000)  │      │   CLI Tool   │      │    Script    │          │
│  │      🎨      │      │      💻      │      │      🐍      │          │
│  └──────┬───────┘      └──────┬───────┘      └──────┬───────┘          │
│         │                     │                     │                   │
└─────────┼─────────────────────┼─────────────────────┼───────────────────┘
          │                     │                     │
          │                     ↓                     │
          │              HTTP POST Request            │
          │       /deep-research                      │
          │                     │                     │
          └─────────────────────┼─────────────────────┘
                                │
                                ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                      FASTAPI SERVER (Port 8000)                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  📡 API Endpoints:                                                       │
│     POST /deep-research              - Submit research (main endpoint)   │
│     POST /steering/message           - Send steering commands            │
│     GET  /steering/plan/{session_id} - Get current research plan         │
│     POST /api/files/upload           - Upload & analyze files            │
│     POST /api/database/upload        - Upload database for NL2SQL        │
│     POST /api/database/query         - Execute text-to-SQL queries       │
│     GET  /docs                       - OpenAPI documentation             │
│                                                                           │
│  ⚙️  Configuration:                                                      │
│     - Max Web Research Loops: 20 (default)                               │
│     - Multi-Provider LLM Support                                         │
│     - Real-time SSE Streaming                                            │
│     - Session Management                                                 │
│                                                                           │
│  📦 Deployment Options:                                                  │
│     - Docker Container (docker compose up)                               │
│     - Manual Server (uvicorn app:app)                                    │
│                                                                           │
└─────────────────────────┬───────────────────────────────────────────────┘
                          │
                          │ Invokes
                          ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                    LANGGRAPH MULTI-AGENT SYSTEM                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  Phase 1: MASTER PLANNING & DECOMPOSITION                                │
│  ┌────────────────────────────────────────┐                             │
│  │  Master Research Agent                 │                             │
│  │  - Decompose query into subtopics      │                             │
│  │  - Identify knowledge gaps             │                             │
│  │  - Coordinate specialized agents       │                             │
│  │  - Process steering commands           │                             │
│  └─────────────────┬──────────────────────┘                             │
│                    │                                                     │
│                    ↓                                                     │
│  Phase 2: MULTI-AGENT RESEARCH (Parallel Execution)                     │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                                                                    │  │
│  │  Specialized Search Agents (Run in Parallel):                     │  │
│  │                                                                    │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │  │
│  │  │   General    │  │   Academic   │  │   GitHub     │           │  │
│  │  │    Search    │  │    Search    │  │   Search     │           │  │
│  │  │   Agent 🌐   │  │  Agent 🎓    │  │  Agent 💻    │           │  │
│  │  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘           │  │
│  │         │                 │                 │                     │  │
│  │  ┌──────────────┐         │                 │                     │  │
│  │  │  LinkedIn    │         │                 │                     │  │
│  │  │   Search     │         │                 │                     │  │
│  │  │  Agent 👔    │         │                 │                     │  │
│  │  └──────┬───────┘         │                 │                     │  │
│  │         │                 │                 │                     │  │
│  │         └─────────────────┴─────────────────┘                     │  │
│  │                         │                                          │  │
│  │                         ↓                                          │  │
│  │                 Tool Execution Layer                               │  │
│  │  ┌────────────────────────────────────────────────────────┐       │  │
│  │  │  - Tavily Search API                                   │       │  │
│  │  │  - DuckDuckGo Search                                   │       │  │
│  │  │  - Academic Search (arXiv, Semantic Scholar)           │       │  │
│  │  │  - GitHub Repository Search                            │       │  │
│  │  │  - LinkedIn Profile/Company Search                     │       │  │
│  │  │  - Text-to-SQL (NL2SQL) for database queries           │       │  │
│  │  │  - MCP Tool Integration (extensible)                   │       │  │
│  │  └────────────────────────────────────────────────────────┘       │  │
│  │                                                                    │  │
│  └──────────────────────────┬─────────────────────────────────────┘  │
│                             │                                          │
│                             ↓                                          │
│  Phase 3: REFLECTION & STEERING                                        │
│  ┌────────────────────────────────────────┐                           │
│  │  Reflection Agent                      │                           │
│  │  - Identify knowledge gaps             │                           │
│  │  - Process human steering input        │                           │
│  │  - Update research direction           │                           │
│  │  - Validate research completeness      │                           │
│  └─────────────────┬──────────────────────┘                           │
│                    │                                                   │
│                    ↓                                                   │
│  Phase 4: VISUALIZATION (Optional)                                     │
│  ┌────────────────────────────────────────┐                           │
│  │  Visualization Agent                   │                           │
│  │  - Generate charts from data           │                           │
│  │  - Create plots (matplotlib, seaborn)  │                           │
│  │  - Embed visualizations in report      │                           │
│  └─────────────────┬──────────────────────┘                           │
│                    │                                                   │
│                    ↓                                                   │
│  Phase 5: FINAL REPORT GENERATION                                      │
│  ┌────────────────────────────────────────┐                           │
│  │  Report Synthesis Agent                │                           │
│  │  - Combine all research findings       │                           │
│  │  - Generate comprehensive markdown     │                           │
│  │  - Add citations and sources           │                           │
│  │  - Include visualizations              │                           │
│  └─────────────────┬──────────────────────┘                           │
│                    │                                                   │
└────────────────────┼───────────────────────────────────────────────────┘
                     │
                     ↓
              Return Result
                     │
┌────────────────────┴────────────────────────────────────────────────┐
│                    API RESPONSE (JSON/SSE)                           │
├──────────────────────────────────────────────────────────────────────┤
│  {                                                                    │
│    "final_report": "# Research Report\n\n## Overview...",            │
│    "sources": [...],                                                 │
│    "visualizations": [...],                                          │
│    "research_loops_completed": 5,                                    │
│    "session_id": "uuid-1234"                                         │
│  }                                                                    │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 📊 Component Breakdown

### 1. User Interfaces

#### **React Web Application** 🎨
- **Purpose**: Interactive research interface with real-time updates
- **Location**: `ai-research-assistant/`
- **Features**:
  - Real-time research progress tracking
  - Human-in-the-loop steering commands
  - File upload and analysis
  - Database upload for NL2SQL queries
  - Visualization display
  - Citation management
  - Session history

#### **Command Line (cURL)** 💻
```bash
curl -X POST http://localhost:8000/deep-research \
  -H "Content-Type: application/json" \
  -d '{"query": "AI trends 2025", "provider": "openai", "model": "o3-mini"}'
```

#### **Python Script** 🐍
```python
import requests
response = requests.post(
    "http://localhost:8000/deep-research",
    json={"query": "AI trends 2025", "provider": "openai"}
)
```

---

### 2. FastAPI Backend Layer

#### **Purpose**
Provides a **REST API and real-time streaming** interface for the multi-agent research system with enterprise features.

#### **Key Features**
- ✅ **Multi-Provider LLM**: OpenAI, Anthropic, Google, Groq, SambaNova
- ✅ **Real-time Streaming**: SSE (Server-Sent Events) for live updates
- ✅ **Human-in-the-Loop**: Steering commands during research
- ✅ **File Analysis**: Upload PDFs, DOCX, images, audio/video
- ✅ **Database Integration**: NL2SQL for SQLite, PostgreSQL, MySQL
- ✅ **Session Management**: Multi-session support
- ✅ **Docker Ready**: Production containerization

#### **API Endpoints**

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Serve React frontend |
| `/docs` | GET | OpenAPI documentation |
| `/deep-research` | POST | Submit research request |
| `/steering/message` | POST | Send steering command |
| `/steering/plan/{session_id}` | GET | Get current research plan |
| `/api/files/upload` | POST | Upload files for analysis |
| `/api/database/upload` | POST | Upload database files |
| `/api/database/query` | POST | Execute NL2SQL queries |

#### **Configuration**
```yaml
Environment Variables:
  # LLM Configuration (choose one or multiple)
  - OPENAI_API_KEY
  - ANTHROPIC_API_KEY
  - GOOGLE_CLOUD_PROJECT
  - GROQ_API_KEY
  - SAMBANOVA_API_KEY

  # Search Configuration
  - TAVILY_API_KEY          # Required for web search

  # Optional Settings
  - LLM_PROVIDER=openai     # Default provider
  - LLM_MODEL=o3-mini       # Default model
  - MAX_WEB_RESEARCH_LOOPS=20
  - API_PORT=8000
```

#### **Deployment Options**

**Docker (Recommended)**:
```bash
docker compose up -d
```

**Manual**:
```bash
# Backend + Frontend
python -m uvicorn app:app --host 0.0.0.0 --port 8000

# Development mode with auto-reload
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

---

### 3. LangGraph Multi-Agent System

#### **Architecture Pattern**: Hierarchical Multi-Agent with Steering

The core research engine consists of 5 phases with adaptive research loops:

#### **Phase 1: Master Planning & Decomposition**
- **Agent**: Master Research Agent
- **Responsibilities**:
  - Analyze query complexity
  - Decompose into focused subtopics
  - Identify knowledge gaps
  - Process steering commands
  - Coordinate specialized agents
- **LLM Calls**: 1-2 per iteration

#### **Phase 2: Multi-Agent Research** (Core System)

##### **Specialized Search Agents** 🔍

1. **General Search Agent** 🌐
   - **Tools**: Tavily Search, DuckDuckGo
   - **Focus**: General web search, news, blogs
   - **Use Cases**: Current events, general information

2. **Academic Search Agent** 🎓
   - **Tools**: arXiv, Semantic Scholar, academic databases
   - **Focus**: Research papers, scientific publications
   - **Use Cases**: Technical research, scientific evidence

3. **GitHub Search Agent** 💻
   - **Tools**: GitHub API, repository search
   - **Focus**: Code repositories, developer activity
   - **Use Cases**: Open-source projects, code examples

4. **LinkedIn Search Agent** 👔
   - **Tools**: LinkedIn search (via web scraping)
   - **Focus**: Professional profiles, company info
   - **Use Cases**: People research, company analysis

##### **Search Execution Pattern**
```
1. Master Agent decomposes query → 4 subtopics
2. Each specialized agent receives 1 subtopic
3. Agents execute searches in parallel (async)
4. Results aggregated and deduplicated
5. Citations formatted with source tracking
```

##### **Tool Ecosystem** 🛠️

**Built-in Tools**:
- Tavily Search API (primary)
- DuckDuckGo (fallback)
- Academic search (arXiv, Semantic Scholar)
- GitHub repository search
- Text-to-SQL (NL2SQL) for database queries

**MCP Tool Integration**:
- Extensible tool framework
- Custom tool adapters
- Enterprise system integration
- File analysis tools

#### **Phase 3: Reflection & Steering**

##### **Reflection Agent** 🤔
- **Purpose**: Validate research completeness and identify gaps
- **Actions**:
  - Analyze gathered information
  - Identify knowledge gaps
  - Decide: continue research OR finalize
  - Process human steering input

##### **Human-in-the-Loop Steering** 🎯
- **Real-time Commands**: Update research direction mid-execution
- **Steering Types**:
  - Add new research topics
  - Prioritize certain areas
  - Skip irrelevant sections
  - Refine search queries
- **State Management**: Task status tracking (pending/in-progress/completed)

#### **Phase 4: Visualization Agent** 📊
- **Purpose**: Generate data visualizations from search results
- **Libraries**: matplotlib, seaborn, plotly
- **Output**: Base64-encoded images embedded in report
- **Use Cases**: Charts, graphs, data analysis plots

#### **Phase 5: Final Report Generation**
- **Agent**: Report Synthesis Agent
- **Purpose**: Combine all findings into comprehensive report
- **Actions**:
  - Synthesize multi-agent research
  - Generate markdown with proper formatting
  - Add numbered citations [1], [2], etc.
  - Include visualizations
  - Format sources list
- **Output**: 5,000-20,000 character markdown report

---

## 🔄 Request Flow Example

Let's trace a real request: **"Analyze AI research trends in enterprise applications"**

```
1. USER → FastAPI (React UI)
   POST /deep-research
   {
     "query": "Analyze AI research trends in enterprise applications",
     "provider": "openai",
     "model": "o3-mini",
     "enable_steering": true
   }

2. FastAPI → LangGraph
   Create session_id = "abc-123"
   Initialize SummaryState
   Invoke research graph (streaming)

3. LangGraph Phase 1: Master Planning
   Master Agent:
     - Analyzes query complexity
     - Decomposes into 4 subtopics:
       1. Current AI trends in enterprise (General Search)
       2. Academic research on enterprise AI (Academic Search)
       3. Open-source AI tools for enterprise (GitHub Search)
       4. Companies adopting enterprise AI (LinkedIn Search)

4. LangGraph Phase 2: Parallel Agent Execution

   General Search Agent:
     → Tavily Search("AI trends enterprise 2025")
     → Found 8 results (news, blogs, reports)
     → Formatted with citations

   Academic Search Agent:
     → arXiv Search("enterprise artificial intelligence")
     → Found 12 papers
     → Extracted abstracts and citations

   GitHub Agent:
     → GitHub Search("enterprise AI frameworks")
     → Found 5 top repositories
     → Collected stars, descriptions

   LinkedIn Agent:
     → LinkedIn Search("companies using AI")
     → Found 6 companies
     → Extracted company info

   → All agents complete (parallel execution)
   → Results combined and deduplicated
   → Total: 25 sources with URLs

5. LangGraph Phase 3: Reflection
   Reflection Agent:
     - Analyzes gathered info
     - Identifies gap: "Missing specific use cases"
     - Decision: Continue research
     → Emit steering event (knowledge gap detected)

6. USER → Steering Command (via React UI)
   POST /steering/message
   {
     "session_id": "abc-123",
     "message": "Focus on healthcare and finance sectors"
   }
   → Steering integrated into next research loop

7. LangGraph Phase 2 (Loop 2): Refined Research
   Master Agent (with steering):
     - New subtopics:
       1. AI in healthcare enterprise
       2. AI in financial services
     - Specialized agents execute refined searches
     → 15 more sources found

8. LangGraph Phase 4: Visualization
   Visualization Agent:
     - Detects data in sources (GitHub stars, paper counts)
     - Generates bar chart: "Top Enterprise AI Frameworks"
     - Returns base64 image

9. LangGraph Phase 5: Final Report
   Report Synthesis:
     - Combines 40 total sources
     - Generates 12,000 character markdown
     - Includes 35 citations [1]-[35]
     - Embeds 1 visualization
     - Formats into sections:
       • Executive Summary
       • Current Trends
       • Academic Research
       • Open Source Tools
       • Enterprise Adoption
       • Healthcare & Finance Focus
       • Conclusion
       • Sources

10. LangGraph → FastAPI
    Return final_report + metadata

11. FastAPI → USER (React UI via SSE)
    HTTP 200 OK (streamed events)
    Final payload:
    {
      "final_report": "# Enterprise AI Research Report...",
      "sources": [35 formatted sources],
      "visualizations": [1 chart],
      "research_loops_completed": 2,
      "session_id": "abc-123"
    }
```

**Total Time**: ~3-5 minutes (with steering)
**LLM Calls**: ~30-40
**Search Queries**: ~15-20
**Agents Involved**: 5 (Master + 4 specialized)
**Result**: Comprehensive enterprise AI report with real-time steering

---

## 🐳 Docker Architecture

### Container Structure

```
┌─────────────────────────────────────────────────┐
│  Docker Container: enterprise-deep-research      │
├─────────────────────────────────────────────────┤
│                                                  │
│  Base Image: python:3.11-slim                   │
│                                                  │
│  ┌────────────────────────────────────────┐    │
│  │  Application Code                       │    │
│  │  - /app/app.py (FastAPI)                │    │
│  │  - /app/src/ (agents & graph)           │    │
│  │  - /app/services/ (research services)   │    │
│  │  - /app/routers/ (API routes)           │    │
│  │  - /app/ai-research-assistant/build/    │    │
│  └────────────────────────────────────────┘    │
│                                                  │
│  ┌────────────────────────────────────────┐    │
│  │  Python Dependencies                    │    │
│  │  - FastAPI, Uvicorn                     │    │
│  │  - LangGraph, LangChain                 │    │
│  │  - Multi-provider LLM clients           │    │
│  │  - Tavily, file processors              │    │
│  └────────────────────────────────────────┘    │
│                                                  │
│  ┌────────────────────────────────────────┐    │
│  │  Environment Variables (.env)           │    │
│  │  - OPENAI_API_KEY / other LLM keys     │    │
│  │  - TAVILY_API_KEY                       │    │
│  │  - MAX_WEB_RESEARCH_LOOPS=20            │    │
│  └────────────────────────────────────────┘    │
│                                                  │
│  Port Mapping: 8000:8000                        │
│  Restart Policy: unless-stopped                 │
│  Health Check: curl /docs every 30s             │
│                                                  │
└─────────────────────────────────────────────────┘
         │
         │ Exposed on
         ↓
    localhost:8000
```

---

## ⚙️ Configuration & Control Flow

### Research Depth Control

| Parameter | Controls | Quick | Standard | Deep |
|-----------|----------|-------|----------|------|
| **Max Loops** | Research iterations | 5 | 10 | 20 |
| **Agents** | Parallel searches | 2 | 4 | 4 |
| **Steering** | Human guidance | Optional | Recommended | Required |
| **Typical Duration** | Time to complete | 1-2 min | 3-5 min | 5-10 min |
| **LLM Calls** | API requests | ~15 | ~30 | ~50 |
| **Sources** | Citations collected | ~10-15 | ~20-30 | ~40-60 |

### Supported Models by Provider

| Provider | Default Model | Available Models |
|----------|---------------|------------------|
| **OpenAI** | `o3-mini` | `o4-mini`, `o4-mini-high`, `o3-mini`, `o3-mini-reasoning`, `gpt-4o` |
| **Anthropic** | `claude-sonnet-4` | `claude-sonnet-4`, `claude-sonnet-4-thinking`, `claude-3-7-sonnet` |
| **Google** | `gemini-2.5-pro` | `gemini-2.5-pro`, `gemini-1.5-pro-latest`, `gemini-1.5-flash-latest` |
| **Groq** | `deepseek-r1-distill-llama-70b` | `deepseek-r1-distill-llama-70b`, `llama-3.3-70b-versatile` |
| **SambaNova** | `DeepSeek-V3-0324` | `DeepSeek-V3-0324` |

---

## 🔌 Integration Points

### 1. React Web Application

```
React UI (localhost:8000)
    ↓
User types query + selects provider/model
    ↓
POST /deep-research (with SSE streaming)
    ↓
Real-time events displayed:
  - Research loop started
  - Knowledge gap detected
  - Agent X completed search
  - Visualization generated
    ↓
User can send steering commands mid-research
    ↓
Final report rendered with citations
```

### 2. Direct API Integration

**Python Client**:
```python
import requests

response = requests.post(
    "http://localhost:8000/deep-research",
    json={
        "query": "Your research question",
        "provider": "openai",
        "model": "o3-mini",
        "max_loops": 10
    }
)
report = response.json()["final_report"]
```

**cURL**:
```bash
curl -X POST http://localhost:8000/deep-research \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Your research question",
    "provider": "anthropic",
    "model": "claude-sonnet-4"
  }'
```

### 3. Steering Integration

```python
# During active research session
import requests

# Send steering command
requests.post(
    "http://localhost:8000/steering/message",
    json={
        "session_id": "abc-123",
        "message": "Focus more on recent 2025 developments"
    }
)

# Get current plan
plan = requests.get(
    "http://localhost:8000/steering/plan/abc-123"
).json()
```

---

## 📁 File Structure

```
enterprise-deep-research/
├── app.py                           # FastAPI main application ⭐
├── requirements.txt                 # Python dependencies
├── .env.sample                      # Environment template
│
├── src/                             # Core agent system
│   ├── agent_architecture.py       # Multi-agent orchestration
│   ├── graph.py                    # LangGraph workflow definitions
│   ├── state.py                    # Research state management
│   ├── simple_steering.py          # Steering & task management
│   ├── steering_integration.py     # Steering integration layer
│   ├── prompts.py                  # Agent prompts & templates
│   ├── configuration.py            # Agent configuration
│   ├── visualization_agent.py      # Visualization generation
│   └── tools/                      # Research tools & MCP
│       ├── __init__.py
│       ├── tool_schema.py          # Tool definitions
│       ├── executor.py             # Tool executor
│       ├── text2sql_tool.py        # NL2SQL implementation
│       └── examples/
│
├── services/                        # Backend services
│   ├── research.py                 # Research orchestration
│   ├── file_parsers.py             # File processing
│   ├── content_analysis.py         # Content analysis
│   └── activity_generator.py       # Activity tracking
│
├── routers/                         # FastAPI endpoints
│   ├── research.py                 # Research API
│   ├── file_analysis.py            # File upload API
│   ├── database.py                 # Database/NL2SQL API
│   └── simple_steering_api.py      # Steering API
│
├── models/                          # Data schemas
│   ├── research.py                 # Research models
│   └── file_analysis.py            # File models
│
├── ai-research-assistant/           # React frontend
│   ├── src/
│   │   ├── App.js                  # Main app
│   │   ├── components/             # UI components
│   │   └── services/               # API clients
│   ├── build/                      # Production build
│   └── package.json
│
├── benchmarks/                      # Evaluation framework
│   ├── run_research.py             # CLI benchmark runner
│   ├── run_research_concurrent.py  # Parallel benchmarks
│   ├── process_drb.py              # DeepResearch Bench
│   └── process_deepconsult.py      # DeepConsult processing
│
├── llm_clients.py                   # Multi-provider LLM clients
├── session_store.py                 # Session management
├── docker-compose.yml               # Docker orchestration ⭐
├── Dockerfile                       # Container definition ⭐
│
├── docs/
│   └── LATEST_ARCHITECTURE.md       # This file ⭐
│
├── HUMAN_IN_THE_LOOP_GUIDE.md       # Steering guide
├── README.md                        # Project overview
└── langgraph.json                   # LangGraph config
```

---

## 🎯 Key Design Decisions

### 1. **Why Multi-Agent Architecture?**
- ✅ **Specialization**: Each agent focuses on specific search domain
- ✅ **Parallel Execution**: 4x faster than sequential searches
- ✅ **Extensibility**: Easy to add new specialized agents
- ✅ **Quality**: Domain-specific agents produce better results

### 2. **Why Human-in-the-Loop Steering?**
- ✅ **Control**: Users guide research direction in real-time
- ✅ **Efficiency**: Avoid wasted searches on irrelevant topics
- ✅ **Precision**: Refine focus based on intermediate results
- ✅ **Enterprise Need**: Critical for high-stakes research

### 3. **Why Multi-Provider LLM Support?**
- ✅ **Flexibility**: Use best model for each task
- ✅ **Cost Optimization**: Mix expensive and cheap models
- ✅ **Redundancy**: Fallback if one provider fails
- ✅ **Benchmarking**: Compare model performance

### 4. **Why Integrated Frontend + Backend?**
- ✅ **User Experience**: Single application, no separate servers
- ✅ **Deployment**: One Docker container for everything
- ✅ **Real-time Updates**: SSE streaming for live progress
- ✅ **State Management**: Session persistence across interactions

### 5. **Why LangGraph?**
- ✅ **State Management**: Complex multi-agent state handling
- ✅ **Cyclic Workflows**: Research loops with reflection
- ✅ **Tool Integration**: Native tool calling support
- ✅ **Async Execution**: Non-blocking parallel agents

---

## 🚀 Deployment Options

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt
cd ai-research-assistant && npm install && npm run build && cd ..

# Run server
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```
- ✅ Fast iteration
- ✅ Real-time logs
- ✅ Easy debugging

### Docker (Production)
```bash
# Build and run
docker compose up -d

# View logs
docker compose logs -f

# Stop
docker compose down
```
- ✅ Isolated environment
- ✅ Auto-restart on failure
- ✅ Health checks
- ✅ Production-ready

### Cloud Deployment
```bash
# AWS, GCP, Azure, etc.
docker compose up -d

# Or use managed services
# - AWS ECS/Fargate
# - Google Cloud Run
# - Azure Container Instances
```
- ✅ Scalable
- ✅ Load balancing
- ✅ Monitoring integration

---

## 📊 Performance Characteristics

### Typical Research Request

**Query**: "What are the latest developments in quantum computing for enterprise?"

| Metric | Value |
|--------|-------|
| **Duration** | 3-5 minutes (with steering) |
| **Research Loops** | 2-3 iterations |
| **LLM Calls** | 35-40 API requests |
| **Search Queries** | 15-20 searches |
| **Parallel Agents** | 4 concurrent |
| **Result Length** | 12,000+ characters |
| **Citations** | 30-40 sources |
| **Sections** | 6-8 major sections |

### Resource Usage (Docker)

| Resource | Usage |
|----------|-------|
| **CPU** | 2-4 cores (during research) |
| **Memory** | ~1GB (with file processing) |
| **Network** | ~10MB per query (API calls) |
| **Disk** | ~3GB (image size) |

---

## 🔐 Security & Configuration

### API Keys (Required)

**LLM Provider** (at least one):
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `GOOGLE_CLOUD_PROJECT`
- `GROQ_API_KEY`
- `SAMBANOVA_API_KEY`

**Search**:
- `TAVILY_API_KEY` (required)

### Environment File
```bash
# Location: .env (root directory)
cp .env.sample .env
# Edit .env with your keys
```

### Docker Security
- ✅ Environment variables loaded from `.env`
- ✅ No secrets in image/Dockerfile
- ✅ Network isolation
- ✅ User-level permissions

---

## 🎓 Summary

### What We Built

1. **Multi-Agent Research System** (LangGraph)
   - Master planning agent for decomposition
   - 4 specialized search agents (parallel)
   - Reflection mechanism with steering
   - Visualization agent for data insights

2. **Enterprise Backend** (FastAPI)
   - Multi-provider LLM support
   - Real-time SSE streaming
   - File & database upload/analysis
   - Human-in-the-loop steering API

3. **Interactive Frontend** (React)
   - Real-time research tracking
   - Steering command interface
   - File upload UI
   - Citation management
   - Visualization display

4. **Docker Deployment** (Production-Ready)
   - Single-container deployment
   - Environment variable management
   - Auto-restart and health checks

### How It Works

```
User Query
    ↓
FastAPI receives + creates session
    ↓
LangGraph executes (5 phases)
    ↓
Master Agent decomposes query
    ↓
4 Specialized Agents search in parallel
    ↓
Reflection identifies gaps
    ↓
User sends steering (optional)
    ↓
Additional research loops
    ↓
Visualization generated (if data found)
    ↓
Final report synthesized
    ↓
JSON response with full report + citations
    ↓
React UI displays with real-time updates
```

### Why It's Powerful

- 🚀 **Fast**: Parallel multi-agent execution (4x speedup)
- 🎯 **Accurate**: Specialized agents + 30-40 sources
- 🔧 **Flexible**: 5 LLM providers, configurable depth
- 🐳 **Easy**: One-command Docker deployment
- 👤 **Interactive**: Real-time steering and progress
- 📊 **Visual**: Automatic chart generation
- 🏢 **Enterprise**: NL2SQL, file analysis, session management
- 📚 **Comprehensive**: 12,000+ character reports with citations

---

## 📚 Documentation Map

| Document | Purpose |
|----------|---------|
| [LATEST_ARCHITECTURE.md](docs/LATEST_ARCHITECTURE.md) | **This file** - Complete system architecture |
| [HUMAN_IN_THE_LOOP_GUIDE.md](HUMAN_IN_THE_LOOP_GUIDE.md) | Steering and guidance documentation |
| [README.md](README.md) | Project overview and quick start |
| [benchmarks/README.md](benchmarks/README.md) | Benchmarking guide |
| [src/tools/README.md](src/tools/README.md) | Tool development guide |

---

**Version**: 0.6.5
**Last Updated**: November 2, 2025
**Status**: ✅ Production Ready
**arXiv**: [2510.17797](https://arxiv.org/abs/2510.17797)
