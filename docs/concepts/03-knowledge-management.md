# Knowledge Management

## Overview

Knowledge management is the system by which agents learn, remember, and share information. It combines **local episodic memory** (individual experiences) with a **shared knowledge base** (collective memory). This dual system enables agents to learn from personal experience while benefiting from the collective wisdom of the warehouse.

## Local Agent Memory

### Episodic Memory

Each agent maintains a personal record of experiences:

```python
memory = {
    'state': (position, nearby_agents, nearby_tasks, time, fatigue),
    'action': action_taken,
    'reward': reward_received,
    'outcome': result_state,
    'timestamp': when_this_happened
}
```

**Characteristics**:
- **Personal**: Only this agent can access it
- **Finite**: Old memories may be forgotten (capacity limit)
- -**Used for Q-learning**: Experiences update Q-values
- **Lost on agent death**: Individual memory dies with the agent

**Rationale**: Like human memory, agents learn from personal trial-and-error. Episodic memory provides the data for reinforcement learning.

### Q-Values (Learned Decision Function)

Each agent maintains a Q-table mapping (state, action) → expected future reward:

```python
Q[state][action] = expected_cumulative_reward
```

**Q-Learning Update**:
```python
Q[state][action] = Q[state][action] + alpha * (reward + gamma * max(Q[new_state]) - Q[state][action])
```

**Characteristics**:
- **Agent-specific**: Each agent has its own Q-values
- **Improves with experience**: Initially random, converges to optimal
- **Lost on death**: Individual learning dies with the agent
- **Not directly shared**: Q-values are too specific to transfer

**Rationale**: Q-learning provides a simple, well-understood learning mechanism. Agents learn which actions work in which situations through direct experience.

## Shared Knowledge Base (Blackboard)

### Concept

The **Blackboard** is a shared, persistent memory accessible to all agents. It acts as the "corporate knowledge" of the warehouse.

**Key characteristics**:
- **Shared**: All agents can read and write
- **Persistent**: Survives agent death and departure
- **Structured**: Organized by knowledge type
- **Confidence-weighted**: Each fact has an associated confidence score

### Knowledge Categories

#### 1. Spatial Knowledge

Information about the physical warehouse space:

```python
{
    'type': 'spatial',
    'location': (x, y, z) or zone_id,
    'info': 'blocked' | 'congested' | 'fast_path' | 'high_traffic',
    'confidence': 0.8,
    'timestamp': datetime,
    'source_agent_id': agent_id
}
```

**Examples**:
- "Aisle 3 is often congested between 14:00-16:00"
- "The path through zone B is usually faster than zone A"
- "Dock door 4 has been blocked for 2 hours"

**Rationale**: Spatial knowledge helps agents avoid bottlenecks and optimize routes. Traffic patterns emerge over time that aren't obvious from static layout.

#### 2. Task Pattern Knowledge

Information about when certain types of tasks appear:

```python
{
    'type': 'task_pattern',
    'task_type': 'picking' | 'replenishment' | 'receiving',
    'pattern': 'peak_morning' | 'urgent_friday' | 'slow_tuesday',
    'confidence': 0.9,
    'timestamp': datetime
}
```

**Examples**:
- "Urgent tasks are most frequent between 9:00-11:00"
- "Monday mornings have high receiving volume"
- "Return tasks spike after holidays"

**Rationale**: Understanding temporal patterns helps agents plan. An agent might take breaks during slow periods and work hard during predictable peaks.

#### 3. Product Knowledge

Information about items in the warehouse:

```python
{
    'type': 'product',
    'product_id': 'ABC123',
    'info': 'heavy' | 'fragile' | 'often_requested_with_XYZ',
    'avg_pick_time': 45,  # seconds
    'typical_location': 'zone_A',
    'confidence': 0.85
}
```

**Examples**:
- "Product X is heavy and takes 2x longer to pick"
- "Products A and B are often ordered together"
- "Fragile items in zone C require careful handling"

**Rationale**: Product knowledge helps agents estimate task duration and group related picks efficiently.

#### 4. Agent Knowledge

Information about other agents:

```python
{
    'type': 'agent',
    'agent_id': 42,
    'info': 'often_in_zone_B' | 'specialist_picking' | 'uses_forklift',
    'last_seen': (x, y, z),
    'last_seen_time': datetime,
    'confidence': 0.7
}
```

**Examples**:
- "Agent 12 is often in the picking zone"
- "Agent 5 prefers using forklifts"
- "Agent 8 specializes in fragile items"

**Rationale**: Understanding other agents' patterns enables implicit coordination. If I know Agent 12 likes picking zone B, I might focus on zone A to avoid overlap.

## Knowledge Lifecycle

### Creation

**When an agent discovers something valuable**:
1. Agent adds fact to Blackboard
2. Initial confidence = agent's personal confidence
3. Timestamped and attributed to source agent

**Example**: Agent 7 discovers aisle 3 is blocked, writes to Blackboard with confidence 0.8

### Reinforcement

**When another agent confirms the fact**:
1. Agent reads fact from Blackboard
2. Agent experiences the same situation
3. If fact holds true → confidence increases
4. If fact is false → confidence decreases

**Example**: Agent 15 tries aisle 3, finds it blocked → confidence increases from 0.8 to 0.85

### Decay

**Old knowledge loses value**:
- Confidence decays over time (facts get stale)
- Very old, low-confidence facts are removed
- Forces continuous re-validation

**Rationale**: Warehouses change. What was true 6 months ago may not be true today. Decay keeps knowledge fresh.

### Death

**When confidence drops below threshold**:
- Fact is removed from Blackboard
- "Corporate forgetting"

**Rationale**: Remove obsolete knowledge to prevent agents from acting on outdated information.

## Knowledge Transfer Mechanisms

### 1. Blackboard Reading

All agents continuously read the Blackboard:
- **Passive**: No effort required
- **Always available**: Even when source agents are gone
- **Accumulated**: Gets richer over time

**Rationale**: Primary mechanism for collective learning. New agents benefit immediately from historical knowledge.

### 2. Observation

Agents learn by watching others:
- Novice observes expert working
- If expert succeeds → novice reinforces similar behavior
- Social learning without explicit teaching

**Rationale**: Mirrors real-world on-the-job learning. New employees watch experienced workers.

### 3. Direct Mentorship (Optional)

Expert agents can provide targeted advice:
- Expert explicitly tells novice what to do
- Used in critical situations
- Faster than observation

**Rationale**: Explicit knowledge transfer for critical or time-sensitive situations.

## New Agent Onboarding

### Three-Phase Initialization

New agents don't start completely blank. They go through a **three-phase initialization** process that provides them with foundational knowledge before they begin autonomous learning.

### Phase 1: Base Instincts (Pre-Wiring)

Before a new agent begins working, it receives **base instincts** - pre-wired Q-values for survival-critical behaviors:

```python
# Example base instincts
if fatigue > 0.7:
    Q(state, 'take_break') = +5
    Q(state, 'continue_work') = -10

if battery < 0.2:
    Q(state, 'recharge') = +10
    Q(state, 'continue_work') = -15

if nearby_obstacle:
    Q(state, 'wait') = +1
    Q(state, 'move_forward') = -5
```

**These instincts**:
- Prevent catastrophic behaviors (working until collapse)
- Accelerate initial learning (starts with common sense)
- Are non-dogmatic (can be unlearned if environment differs)
- Number: ~50-100 Q-values initialized

### Phase 2: Blackboard Reading (Organizational Knowledge)

The new agent reads the **shared Blackboard** to acquire organizational knowledge:

```python
# Read spatial facts
for fact in blackboard.read('spatial', confidence > 0.7):
    if fact['info'] == 'congested':
        initialize_avoidance(fact['location'])
    elif fact['info'] == 'fast_path':
        initialize_preference(fact['location'])

# Read product knowledge
for fact in blackboard.read('products', confidence > 0.7):
    if 'heavy' in fact['info']:
        initialize_use_equipment_for(fact['product_id'])
```

**What they learn**:
- Which zones are problematic (congestion)
- Which paths are efficient
- Which products require special handling
- Patterns about other agents' behaviors

**Number**: ~100-500 Q-values initialized (depends on Blackboard size)

### Phase 3: Observation Period (Social Learning)

Optionally, the new agent **observes an experienced agent** before acting independently:

```python
mentor = select_experienced_agent()

observe_duration = 8 hours  # Configurable
while observing:
    mentor_state = mentor.get_state()
    mentor_action = mentor.get_action()
    mentor_reward = mentor.get_reward()

    # Reinforce own Q-values without acting
    new_agent.observe(mentor_state, mentor_action, mentor_reward)
```

**Benefits**:
- Sees "how we do things here"
- Learns from expert performance
- Accelerates learning significantly
- Number: ~1000-5000 Q-values initialized

### Initial State Summary

| Phase | Q-values Initialized | Percentage of Total |
|-------|---------------------|---------------------|
| Base Instincts | ~50-100 | ~0.001% |
| + Blackboard | ~150-600 | ~0.01% |
| + Observation | ~1150-5600 | ~0.1% |
| **Total Initialized** | ~1K-6K | **<0.1%** |
| **Total to Learn** | ~1M-10M | **>99.9%** |

**Key insight**: Initialization provides a tiny head start (<0.1%) while preserving the vast majority of learning potential. New agents still have almost everything to learn through experience.

### Configuration

```yaml
agents:
  initialization:
    use_base_instincts: true        # Enable pre-wiring
    read_blackboard: true            # Read organizational knowledge
    observation_period_hours: 8      # 0 = disable observation
```

### Accelerated Learning

With three-phase initialization, new agents learn faster because:
1. **Base instincts** avoid obvious mistakes
2. **Blackboard knowledge** provides organizational context
3. **Observation** shows expert behaviors
4. **High exploration rate** (epsilon = 0.5) encourages discovery
5. **Rapid Q-value accumulation** through experience

**Result**: New agents become productive much faster than tabula rasa agents, while still preserving the ability to discover novel strategies.

## Knowledge vs Intelligence

### Blackboard ≠ Intelligence

The Blackboard stores **facts**, not **decision functions**.

**Blackboard**: "Aisle 3 is often blocked" (fact)
**Q-values**: "When in state X, do action Y" (decision)

**Why this distinction?**
- Facts are generalizable (any agent can use)
- Decision functions are agent-specific (depend on agent's capabilities, preferences)
- Blackboard knowledge is transferrable across agent types
- Q-values are learned through personal experience

**Rationale**: Separates declarative knowledge (facts) from procedural knowledge (skills). Both are important but serve different purposes.

## Blackboard Storage

### In-Memory with Periodic Persistence

The Blackboard uses **in-memory storage** with **periodic disk saves**:

```python
class SharedKnowledgeBase:
    def __init__(self):
        # In-memory storage for ultra-fast access
        self.memory = {
            'spatial': {},      # {location_id: [facts]}
            'task_patterns': {},
            'products': {},
            'agents': {}
        }

        # Periodic persistence
        self.save_interval = 300  # Save every 5 simulated minutes
        self.last_save = None
```

**Access Patterns**:
- **Read**: Instant (nanoseconds) - directly from memory
- **Write**: Instant (nanoseconds) - directly to memory
- **Save**: Every 5 minutes - write to JSON file
- **Load**: On simulation restart - load from JSON

### Why This Approach?

**1. Performance**:
- Agents read/write constantly (every decision)
- In-memory = no disk I/O overhead
- SQLite would be slower (query parsing, disk access)
- JSON-on-every-write would be impossibly slow

**2. Simplicity**:
- Native Python structures (dict, list, set)
- No SQL schema, no migrations
- Easy to debug with `print(blackboard.memory)`

**3. Persistence**:
- Simulations run for hours
- Crash recovery = don't lose everything
- Reprise possible from last snapshot

**4. Readability**:
- JSON = human-readable
- Can inspect during/after simulation
- Offline analysis with external tools

**5. No Concurrency Issues**:
- Everything in single Python process
- No locking, no multi-threading
- One writer at a time (managed by simulation engine)

### Data Structure

```python
blackboard = {
    'spatial': {
        'zone_picking_A': [
            {'info': 'congested', 'confidence': 0.8, 'timestamp': ...},
            {'info': 'high_traffic', 'confidence': 0.9, 'timestamp': ...}
        ],
        'aisle_3': [
            {'info': 'blocked', 'confidence': 0.7, 'timestamp': ...}
        ]
    },

    'task_patterns': {
        'morning_peak': [
            {'pattern': 'urgent_9_to_11', 'confidence': 0.85, 'timestamp': ...}
        ]
    },

    'products': {
        'ABC123': [
            {'info': 'heavy', 'avg_pick_time': 45, 'confidence': 0.9},
            {'info': 'often_with_DEF456', 'confidence': 0.7}
        ]
    },

    'agents': {
        'agent_42': [
            {'info': 'specialist_picking', 'confidence': 0.8},
            {'preferred_zone': 'zone_A', 'confidence': 0.75}
        ]
    }
}
```

### Memory Management

**Periodic cleanup of obsolete facts**:
```python
def decay_old_facts():
    for category in blackboard:
        for fact_id, fact in blackboard[category].items():
            age = now - fact.timestamp
            fact.confidence *= decay_factor(age)  # Ex: 0.9^hours

    # Remove very low confidence facts
    remove_facts_with_confidence_below(0.1)
```

**Rationale**: Prevents memory bloat. Old, unused knowledge naturally decays and is removed.

