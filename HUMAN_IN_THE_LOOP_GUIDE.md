# Human-in-the-Loop (HITL) Steering System - Complete Guide

## 📋 Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [How It Works](#how-it-works)
4. [Implementation Details](#implementation-details)
5. [API Reference](#api-reference)
6. [Frontend Integration](#frontend-integration)
7. [Usage Examples](#usage-examples)
8. [Advanced Features](#advanced-features)

---

## Overview

The **Human-in-the-Loop (HITL) Steering System** allows users to **guide and control research in real-time** by sending natural language messages while the AI agents are actively researching. This is inspired by **Cursor AI's todo.md system** and **Claude Code's interactive guidance**.

### Key Features

- 🎯 **Real-time steering**: Send messages anytime during research
- 📋 **Todo-based task management**: Automatic conversion of messages to actionable tasks
- 🔄 **Asynchronous message queuing**: Messages are queued and processed at research loop boundaries
- 🤖 **LLM-powered parsing**: Natural language messages automatically converted to structured tasks
- ✅ **Automatic task completion**: Tasks marked as completed based on research progress
- 🚫 **Smart filtering**: Duplicate detection and constraint-based search filtering
- 📊 **Real-time updates**: WebSocket-like polling for live UI updates

---

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                        USER                                  │
│  "Focus on his academic work only"                          │
│  "Exclude personal life information"                        │
└──────────────────┬──────────────────────────────────────────┘
                   │ HTTP POST /steering/message
                   ↓
┌─────────────────────────────────────────────────────────────┐
│           STEERING API (FastAPI Router)                      │
│  - routers/simple_steering_api.py                           │
│  - Receives messages                                         │
│  - Validates sessions                                        │
│  - Queues messages for processing                           │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ↓
┌─────────────────────────────────────────────────────────────┐
│         ResearchTodoManager (Core Logic)                     │
│  - src/simple_steering.py                                   │
│  - Manages todo.md-like task list                           │
│  - Parses messages → tasks (using LLM)                      │
│  - Tracks: pending, in_progress, completed, cancelled       │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ↓
┌─────────────────────────────────────────────────────────────┐
│      Steering Integration Layer                              │
│  - src/steering_integration.py                              │
│  - Filters search queries based on constraints              │
│  - Boosts priority for important queries                    │
│  - Cancels queries that violate constraints                 │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ↓
┌─────────────────────────────────────────────────────────────┐
│           Research Agent Loop                                │
│  - src/agent_architecture.py                                │
│  - Before each loop: prepare_for_next_loop()                │
│  - Processes queued messages                                │
│  - Updates tasks based on progress                          │
│  - Generates new queries respecting constraints             │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

```
1. USER SENDS MESSAGE
   ↓
2. API RECEIVES & QUEUES MESSAGE
   • Stored in: state.steering_todo.pending_messages[]
   • Not processed immediately!
   ↓
3. RESEARCH LOOP CONTINUES
   • Agent keeps working on current tasks
   • Message sits in queue
   ↓
4. LOOP BOUNDARY REACHED
   • Agent calls: prepare_for_next_loop()
   • Processes ALL queued messages
   ↓
5. MESSAGE → TASKS CONVERSION
   • LLM parses message intent
   • Creates structured tasks
   • Types: focus, exclude, prioritize, stop_searching, guidance
   ↓
6. SEARCH QUERY FILTERING
   • New queries generated
   • Filtered based on constraints
   • Cancelled if violating rules
   • Priority boosted for important topics
   ↓
7. TASK STATUS UPDATES
   • In-progress when research starts
   • Completed when goals met
   • UI polls for updates
```

---

## How It Works

### Message Lifecycle

#### **Step 1: User Sends Message**

```javascript
// Frontend sends message
POST /steering/message
{
  "session_id": "abc-123",
  "message": "Focus only on Stanford University work"
}
```

#### **Step 2: Message Queuing**

```python
# In simple_steering_api.py
await state.steering_todo.add_user_message(request.message)
# Message added to: pending_messages[] queue
# NOT processed yet - waits for loop boundary
```

#### **Step 3: Loop Boundary Processing**

```python
# In agent_architecture.py (before each research loop)
await state.steering_todo.prepare_for_next_loop(
    research_loop_count=loop_number,
    previous_summary=summary,
    current_results=results
)

# This triggers:
# 1. Process ALL pending messages
# 2. Convert messages → tasks (using LLM)
# 3. Mark completed tasks based on progress
# 4. Update todo.md version
```

#### **Step 4: Message → Task Conversion**

```python
# In simple_steering.py
async def _message_to_tasks(message: str) -> List[SteeringTask]:
    # Uses LLM to parse natural language
    # Example message: "Focus on Stanford work"
    #
    # LLM returns:
    # [{
    #   "type": "focus",
    #   "description": "Focus research only on Stanford University work",
    #   "priority": 8,
    #   "subject": "stanford university work"
    # }]

    # Creates SteeringTask object
    task = SteeringTask(
        id="focus_abc123",
        description="Focus research only on Stanford University work",
        status=TaskStatus.PENDING,
        priority=8,
        source="steering_message",
        created_from_message=message
    )
```

#### **Step 5: Task Types & Effects**

```python
# Task types and what they do:

1. FOCUS
   • Effect: ONLY research matching topics
   • Example: "Focus on academic work"
   • Result: Cancels all non-academic queries

2. EXCLUDE
   • Effect: Completely avoid certain topics
   • Example: "Exclude personal life"
   • Result: Filters out queries containing excluded terms

3. PRIORITIZE
   • Effect: Boost importance but don't exclude others
   • Example: "Prioritize recent research"
   • Result: +3 priority boost to matching queries

4. STOP_SEARCHING
   • Effect: Immediately halt specific searches
   • Example: "Stop looking for movies"
   • Result: Cancels all movie-related queries

5. GUIDANCE
   • Effect: General research direction
   • Example: "Look at his AI contributions"
   • Result: Generates related search queries
```

#### **Step 6: Query Filtering**

```python
# In steering_integration.py
def integrate_steering_with_research_loop(state, search_queries):
    # Before executing searches, filter based on constraints

    filtered_queries = []
    for query in search_queries:
        # Check exclusions
        if todo_manager.should_cancel_search(query):
            # SKIP this query
            continue

        # Check priority boost
        boost = todo_manager.get_search_priority_boost(query)
        if boost > 0:
            # Increase priority
            pass

        filtered_queries.append(query)

    return filtered_queries
```

---

## Implementation Details

### Core Classes

#### **1. SteeringTask**

```python
@dataclass
class SteeringTask:
    id: str                          # Unique task ID
    description: str                 # Human-readable task
    status: TaskStatus               # PENDING, IN_PROGRESS, COMPLETED, CANCELLED
    priority: int = 5                # 1-10 (higher = more important)
    source: str = "knowledge_gap"    # Where task came from
    created_from_message: str = ""   # Original user message
    created_at: datetime = None      # When created
    search_queries: List[str] = []   # Related search queries
    completed_note: str = ""         # Why completed/cancelled
    completed_at: datetime = None    # When completed
```

#### **2. ResearchTodoManager**

```python
class ResearchTodoManager:
    """
    Like Claude Code's todo.md but for research steering.
    Manages tasks, processes messages, filters queries.
    """

    def __init__(self, research_topic: str):
        self.research_topic = research_topic
        self.tasks: Dict[str, SteeringTask] = {}
        self.pending_messages: List[str] = []      # Message queue
        self.all_user_messages: List[str] = []     # Full history
        self.todo_version = 1                       # Increments on changes
        self.executed_queries: set = set()          # Prevent duplicates
        self.research_loop_count = 0

    # Key methods:
    async def add_user_message(message: str)
    async def create_initial_plan(query: str)
    async def prepare_for_next_loop(loop_count: int)
    async def _process_pending_messages()
    async def _message_to_tasks(message: str) -> List[SteeringTask]
    def should_cancel_search(query: str) -> bool
    def get_search_priority_boost(query: str) -> int
    def filter_duplicate_queries(queries: List[str]) -> List[str]
    def get_todo_md() -> str                        # Generate markdown plan
```

### Task Status Transitions

```
PENDING
   │
   ↓ (Research starts working on it)
IN_PROGRESS
   │
   ├──→ COMPLETED (Research addressed it)
   │
   └──→ CANCELLED (User changed mind or constraint violated)
```

### Fuzzy Duplicate Detection

```python
# Prevents creating duplicate tasks
def create_task(description: str, priority: int):
    # Normalize description
    normalized = description.lower().strip()
    normalized = re.sub(r"^(research:|investigate:)", "", normalized)

    # Check existing tasks
    for existing_task in tasks.values():
        if existing_task.status in [PENDING, IN_PROGRESS]:
            # Calculate similarity (SequenceMatcher)
            similarity = difflib.SequenceMatcher(
                None, normalized, existing_normalized
            ).ratio()

            # 70% threshold
            if similarity > 0.70:
                # MERGE with existing task
                return existing_task.id

    # Create new task
    return create_new_task(description, priority)
```

---

## API Reference

### POST /steering/message

Send a natural language steering message.

**Request:**
```json
{
  "session_id": "abc-123",
  "message": "Focus only on academic work"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Steering message queued for processing (queue size: 1)",
  "session_id": "abc-123",
  "todo_updated": false,
  "current_plan": "# Research Steering Plan...",
  "tasks_created": 1
}
```

### GET /steering/plan/{session_id}

Get current research plan in todo.md format.

**Response:**
```json
{
  "session_id": "abc-123",
  "plan": "# Research Steering Plan (v5)\n\n**Topic:** Silvio Savarese...",
  "version": 5,
  "last_updated": "2025-11-01T10:30:00"
}
```

### GET /steering/status/{session_id}

Get real-time plan status for UI updates.

**Response:**
```json
{
  "session_id": "abc-123",
  "todo_version": 5,
  "pending_tasks": 3,
  "completed_tasks": 7,
  "queued_messages": 0,
  "queued_message_list": [],
  "last_updated": "2025-11-01T10:30:00",
  "research_loop_count": 2,
  "plan_summary": "Research: Silvio Savarese | 3 pending tasks | 7 completed",
  "current_plan": "# Research Steering Plan..."
}
```

### GET /steering/interactive/session/{session_id}

Frontend compatibility endpoint (polling).

**Response:**
```json
{
  "status": "active",
  "current_plan": "# Research Steering Plan...",
  "todo_version": 5,
  "session_id": "abc-123",
  "queued_message_list": ["Focus on AI work", "Exclude movies"]
}
```

### GET /steering/sessions

List all active steerable sessions.

**Response:**
```json
{
  "steerable_sessions": [
    {
      "session_id": "abc-123",
      "active": true,
      "research_topic": "Silvio Savarese",
      "todo_version": 5,
      "pending_tasks": 3,
      "last_updated": "2025-11-01T10:30:00"
    }
  ],
  "total_sessions": 1,
  "timestamp": "2025-11-01T10:35:00"
}
```

### GET /steering/examples

Get example steering messages.

**Response:**
```json
{
  "description": "Send natural language messages to steer research in real-time",
  "examples": [
    "Focus only on John Smith the computer scientist",
    "Exclude any entertainment or movie information",
    "Prioritize his recent research papers",
    "Stop searching for biographical details"
  ],
  "usage_tips": [
    "Just send what you want in natural language",
    "No need to specify message types or categories",
    "Messages are automatically converted to actionable tasks"
  ]
}
```

---

## Frontend Integration

### Polling Pattern

```javascript
// In ResearchPanel.js
const pollSteeringStatus = async () => {
  try {
    const response = await fetch(
      `/steering/interactive/session/${sessionId}`
    );
    const data = await response.json();

    // Update UI with:
    // - data.current_plan (markdown)
    // - data.todo_version (for change detection)
    // - data.queued_message_list (show pending messages)

    setSteeringPlan(data.current_plan);
    setTodoVersion(data.todo_version);
    setQueuedMessages(data.queued_message_list);
  } catch (error) {
    console.error('Steering status poll failed:', error);
  }
};

// Poll every 2 seconds
useEffect(() => {
  const interval = setInterval(pollSteeringStatus, 2000);
  return () => clearInterval(interval);
}, [sessionId]);
```

### Sending Messages

```javascript
// Send steering message
const sendSteeringMessage = async (message) => {
  try {
    const response = await fetch('/steering/message', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: sessionId,
        message: message
      })
    });

    const result = await response.json();

    if (result.success) {
      console.log('Message queued:', result.message);
      // Message will be processed at next loop boundary
    } else {
      console.error('Failed to queue message:', result.message);
    }
  } catch (error) {
    console.error('Error sending steering message:', error);
  }
};
```

### UI Display

```jsx
// Display steering plan
<div className="steering-plan">
  <h3>Research Plan (v{todoVersion})</h3>

  {/* Show queued messages */}
  {queuedMessages.length > 0 && (
    <div className="queued-messages">
      <h4>⏳ Queued Messages (will process at next loop)</h4>
      <ul>
        {queuedMessages.map((msg, i) => (
          <li key={i}>{msg}</li>
        ))}
      </ul>
    </div>
  )}

  {/* Render markdown plan */}
  <ReactMarkdown>{steeringPlan}</ReactMarkdown>

  {/* Input for new messages */}
  <input
    type="text"
    placeholder="Send steering message..."
    onKeyPress={(e) => {
      if (e.key === 'Enter') {
        sendSteeringMessage(e.target.value);
        e.target.value = '';
      }
    }}
  />
</div>
```

---

## Usage Examples

### Example 1: Focus Research Scope

**User sends:**
```
"Focus only on his work at Stanford University"
```

**System creates task:**
```python
SteeringTask(
  id="focus_abc123",
  description="Focus research only on Stanford University work",
  priority=8,
  type="focus"
)
```

**Effect on queries:**
```python
# Before steering:
queries = [
  "Silvio Savarese background",
  "Silvio Savarese education",
  "Silvio Savarese Stanford",
  "Silvio Savarese movies",  # Will be CANCELLED
  "Silvio Savarese family"   # Will be CANCELLED
]

# After steering (filtered):
queries = [
  "Silvio Savarese Stanford"  # Only Stanford-related queries pass
]
```

### Example 2: Exclude Topics

**User sends:**
```
"Exclude anything about movies or entertainment"
```

**System creates task:**
```python
SteeringTask(
  id="exclude_xyz789",
  description="Exclude movies and entertainment from research",
  priority=7,
  type="exclude"
)
```

**Effect:**
```python
# Query: "Silvio Savarese movies"
should_cancel = should_cancel_search(query)  # Returns True
# Query is CANCELLED
```

### Example 3: Prioritize Topics

**User sends:**
```
"Prioritize his recent AI research papers"
```

**System creates task:**
```python
SteeringTask(
  id="prioritize_def456",
  description="Prioritize recent AI research papers",
  priority=8,
  type="prioritize"
)
```

**Effect:**
```python
# Query: "Silvio Savarese AI research 2024"
boost = get_search_priority_boost(query)  # Returns +3
# Query gets priority boost (executed earlier)
```

### Example 4: Multiple Messages Consolidation

**User sends (in quick succession):**
```
1. "Focus on computer vision"
2. "Actually, focus on AI in general"
3. "And exclude personal life info"
```

**System consolidates:**
```python
# LLM analyzes all 3 messages
# Creates:
# 1. "Focus research on AI (updated from computer vision)"
# 2. "Exclude personal life information"
# Cancels: Original "computer vision" task (user changed mind)
```

### Example 5: Stop Searching

**User sends:**
```
"Stop searching for biographical information"
```

**Effect:**
```python
# All biographical queries immediately cancelled
# Future biographical queries prevented
```

---

## Advanced Features

### 1. Automatic Task Completion

```python
# After each research loop
async def _mark_completed_tasks_based_on_progress(
    self, previous_summary: str, current_results: str
):
    # Uses LLM to determine which tasks are done
    pending_tasks = get_pending_tasks()

    # LLM analyzes:
    # - Task descriptions
    # - Research summary
    # - Current results

    # Returns list of completed task IDs
    # Automatically marks tasks as COMPLETED
```

### 2. Initial Plan Generation

```python
# When research starts, creates initial plan
await todo_manager.create_initial_plan(
    initial_query="Research Silvio Savarese",
    research_context="Starting fresh research"
)

# LLM generates 3-5 initial tasks:
# - "Research academic background and current position"
# - "Investigate key research contributions"
# - "Explore industry experience"
# - "Analyze impact on computer vision field"
```

### 3. Knowledge Gap Tasks

```python
# During reflection, LLM identifies gaps
# Automatically creates tasks:
SteeringTask(
  id="gap_abc123",
  description="Complete research on: Recent publications",
  priority=6,
  source="knowledge_gap"  # Not from user message
)
```

### 4. Query Deduplication

```python
# Prevents executing same query twice
executed_queries = set()

def is_query_duplicate(query: str) -> bool:
    # Exact match
    if query.lower() in executed_queries:
        return True

    # Fuzzy match (85% similarity)
    for executed in executed_queries:
        similarity = SequenceMatcher(None, query, executed).ratio()
        if similarity > 0.85:
            return True

    return False
```

### 5. Priority System

```python
# Task priorities affect execution order:
# 10 = Critical (user said "immediately", "urgent")
# 9  = Original query tasks (from initial research request)
# 8  = High (user said "focus", "important")
# 7  = Medium-high (exclude, stop_searching)
# 6  = Knowledge gaps
# 5  = Default
# 1  = Low

# Tasks sorted by priority (highest first)
pending_tasks.sort(key=lambda t: t.priority, reverse=True)
```

### 6. Todo.md Format

```markdown
# Research Steering Plan (v5)

**Topic:** Silvio Savarese
**Last Updated:** 2025-11-01 10:30:45

## Pending

- [ ] **[1]** 🎯 Focus research only on Stanford University work
  - *From user:* "Focus on Stanford work"
  - *Created:* 10:28:30

- [ ] **[2]** 🔍 Complete research on: Recent AI publications
  - *From user:* "Knowledge gap identified"
  - *Created:* 10:29:15

## Currently Processing

- [ ] **[1]** 📋 Research his computer vision contributions
  - *From user:* "Initial query: Research Silvio Savarese"

## Recently Completed

- [x] **[1]** 📋 Research academic background and current position
  - *Completed: Found comprehensive academic history*
  - *Completed at:* 10:25:00

- [x] **[2]** 🎯 Exclude movies and entertainment information
  - *Completed: Successfully filtered out entertainment queries*
  - *Completed at:* 10:27:30

## Cancelled

- [~] **[1]** 🔍 Research computer vision only
  - *Reason:* User updated to broader "AI research" focus
```

---

## Best Practices

### 1. When to Send Messages

✅ **Good Times:**
- After initial results appear (you see what's being researched)
- When you notice research going off-track
- When you want to refine or narrow the scope
- When you realize you need something specific

❌ **Bad Times:**
- Before research starts (use initial query instead)
- Immediately after another message (wait for processing)
- When research is in final report generation

### 2. Message Clarity

✅ **Clear Messages:**
- "Focus only on his academic work"
- "Exclude anything about movies"
- "Prioritize research from 2020-2024"
- "Stop searching for biographical information"

❌ **Unclear Messages:**
- "Maybe look at stuff?"
- "I don't know, just find things"
- "Research more" (too vague)

### 3. Timing Expectations

```
Send message → Queued (immediate)
                ↓
Wait for loop boundary (10-30 seconds)
                ↓
Message processed → Tasks created
                ↓
Next search iteration → Constraints applied
```

**Expected delay:** 10-60 seconds from message to visible effect

### 4. Monitoring Progress

```javascript
// Watch todo_version to detect changes
useEffect(() => {
  if (prevTodoVersion !== todoVersion) {
    // Todo was updated! Message was processed.
    console.log('Your message was processed!');
  }
}, [todoVersion]);
```

---

## Troubleshooting

### Message Not Processing

**Problem:** Sent message but no changes in plan

**Solutions:**
1. Check queued_message_list - is message queued?
2. Wait for research loop to complete (check research_loop_count)
3. Verify session is still active
4. Check browser console for errors

### Tasks Not Affecting Research

**Problem:** Task created but queries not filtered

**Solutions:**
1. Check task description - is it specific enough?
2. Verify task status is PENDING (not CANCELLED)
3. Check constraint matching in should_cancel_search()
4. Review query generation logic

### Duplicate Tasks Created

**Problem:** Same task created multiple times

**Solutions:**
- System has fuzzy duplicate detection (70% threshold)
- Check if descriptions differ significantly
- Review create_task() logic
- Manually cancel duplicates via message

---

## Architecture Decisions

### Why Message Queuing?

**Instead of immediate processing:**

✅ **Benefits:**
- Doesn't interrupt current research operations
- Batches multiple messages efficiently
- Prevents race conditions
- Cleaner state management

❌ **Alternative (immediate processing):**
- Could interrupt agent mid-search
- Race conditions with state updates
- Harder to manage consistency

### Why LLM-based Parsing?

**Instead of regex/rule-based:**

✅ **Benefits:**
- Handles natural language variations
- Understands intent, not just keywords
- Flexible to new message types
- Better user experience (no rigid syntax)

❌ **Alternative (rule-based):**
- Limited to predefined patterns
- Brittle to variations
- Poor UX (users must learn syntax)

### Why Todo.md Format?

**Instead of database/structured storage:**

✅ **Benefits:**
- Human-readable
- Easy to understand at a glance
- Familiar to developers (like GitHub issues)
- Markdown-friendly for UI

### Why Polling Instead of WebSockets?

**Current Implementation:**

✅ **Benefits:**
- Simpler implementation
- No connection management overhead
- Works through proxies/firewalls
- Stateless (RESTful)

🔄 **Future Enhancement:**
- WebSockets for instant updates
- Server-sent events (SSE) alternative
- Reduce polling frequency

---

## Future Enhancements

### Planned Features

1. **Undo/Redo**
   ```python
   todo_manager.undo_last_message()
   todo_manager.redo_message()
   ```

2. **Task Templates**
   ```python
   # Predefined task patterns
   templates = {
     "focus_academic": "Focus only on academic and research work",
     "exclude_personal": "Exclude personal life and biographical details",
     "recent_only": "Prioritize information from last 2 years"
   }
   ```

3. **Multi-user Collaboration**
   ```python
   # Track who sent which message
   SteeringTask(
     created_by_user="alice@example.com",
     approved_by=["bob@example.com"]
   )
   ```

4. **Task Dependencies**
   ```python
   SteeringTask(
     id="task_2",
     depends_on=["task_1"],  # Wait for task_1 completion
     auto_start=True
   )
   ```

5. **Conditional Tasks**
   ```python
   SteeringTask(
     description="If no results found, expand search to broader topics",
     condition="len(search_results) == 0",
     auto_execute=True
   )
   ```

---

## Code Examples

### Enable Steering for New Research

```python
# In services/research.py
state = SummaryState(
    search_query=query,
    research_topic=query,
    steering_enabled=True,  # Enable HITL
    research_loop_count=0
)

# Register session
register_research_session(
    session_id=session_id,
    state=state,
    steering_enabled=True
)

# Create initial plan
await state.steering_todo.create_initial_plan(
    initial_query=query,
    research_context="Starting research"
)
```

### Access Steering from Agent

```python
# In agent_architecture.py
async def research_loop(state):
    # Before each loop
    if hasattr(state, 'steering_todo') and state.steering_todo:
        # Process queued messages
        await state.steering_todo.prepare_for_next_loop(
            research_loop_count=state.research_loop_count,
            previous_summary=state.summary,
            current_results=state.web_research
        )

        # Get guidance for this loop
        guidance = state.steering_todo.get_current_loop_guidance()
        print(f"Loop guidance: {guidance}")

    # Generate queries with steering
    queries = generate_search_queries_with_steering(
        state, state.research_topic
    )

    # Filter queries based on constraints
    queries = integrate_steering_with_research_loop(state, queries)

    # Execute filtered queries
    results = await execute_searches(queries)
```

### Custom Message Processing

```python
# Extend message parsing
class CustomTodoManager(ResearchTodoManager):
    async def _message_to_tasks(self, message: str):
        # Custom logic for your domain
        if "customer data" in message.lower():
            return [SteeringTask(
                id=f"custom_{uuid.uuid4()}",
                description="Ensure GDPR compliance in research",
                priority=10,
                source="compliance_rule"
            )]

        # Fall back to default LLM parsing
        return await super()._message_to_tasks(message)
```

---

## Performance Considerations

### Message Processing Cost

```python
# Each message triggers:
# 1. LLM call for parsing (~1-2 seconds)
# 2. Task deduplication (~0.1 seconds)
# 3. Constraint calculation (~0.1 seconds)
# Total: ~1-2 seconds per message

# Optimization: Batch process multiple messages
if len(pending_messages) > 1:
    await _summarize_and_consolidate_messages()  # Single LLM call
```

### Query Filtering Cost

```python
# Per query:
# - Duplicate check: O(n) where n = executed_queries size
# - Constraint matching: O(m) where m = active constraints
# - Priority calculation: O(m)

# Optimization: Cache compiled regex patterns
constraint_patterns = {
  "exclude": re.compile(r"movies|entertainment"),
  "focus": re.compile(r"stanford|academic")
}
```

---

## Summary

The **Human-in-the-Loop Steering System** provides:

1. ✅ **Real-time control** over autonomous research
2. ✅ **Natural language interface** - no rigid syntax
3. ✅ **Asynchronous processing** - doesn't block research
4. ✅ **Intelligent task management** - automatic completion, deduplication
5. ✅ **Flexible constraints** - focus, exclude, prioritize, stop
6. ✅ **Live UI updates** - poll-based status tracking
7. ✅ **LLM-powered parsing** - understands user intent

**Architecture inspired by:**
- Cursor AI's todo.md system
- Claude Code's interactive guidance
- GitHub's issue tracking
- Agile task management principles

**Use cases:**
- Refining ambiguous queries
- Correcting research direction
- Excluding irrelevant topics
- Prioritizing specific areas
- Stopping unproductive searches

This system bridges the gap between **fully autonomous** and **fully manual** research, providing the best of both worlds! 🚀
