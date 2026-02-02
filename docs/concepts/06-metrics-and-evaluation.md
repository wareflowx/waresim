# Metrics and Evaluation

## Overview

Metrics define what "success" means in the simulation. They drive agent behavior (via reward functions) and allow us to evaluate emergent behaviors. The primary goal is **maximizing orders shipped per day**, but we track multiple dimensions to understand overall system performance.

## Primary Metric

### Orders Shipped Per Day

**Definition**: Number of complete customer orders shipped per 24-hour simulated period

**Why this is the primary metric**:
- Direct business impact: More orders = more revenue
- Captures end-to-end performance: Requires all steps to work
- Simple and unambiguous
- Real-world relevance: This is what real warehouses optimize

**How it's calculated**:
```python
orders_shipped_today = count(
    order for order in orders
    if order.shipped_date == today
)
```

**In reward function**:
- All agents receive +20 when an order ships
- Aligns individual goals with collective success

**Rationale**: Orders per day is the North Star metric. Optimizing this should be the primary goal of all agent behaviors.

## Secondary Metrics

### 1. Order Cycle Time

**Definition**: Time from order creation to order shipment

**Why it matters**:
- Customer satisfaction: Faster is better
- Warehouse efficiency: Indicates bottlenecks
- Capacity planning: Reveals system limits

**Target**: Minimize (but balanced with throughput)

**Trade-off**: Maximizing orders/day might increase cycle time (overloading system). Need balance.

### 2. Agent Utilization Rate

**Definition**: Percentage of time agents spend actively working vs idle

**Calculation**:
```python
utilization = active_time / total_time
```

**Why it matters**:
- Underutilization: Wasted resources
- Overutilization: Burnout risk, maintenance issues
- Optimal: 70-85% utilization (allows for breaks, flexibility)

**Target**: 70-85%

**Rationale**: Too low = waste, too high = fragile system. Healthy balance allows responsiveness to disruptions.

### 3. Distance Traveled

**Definition**: Total meters traveled by all agents per day

**Why it matters**:
- Efficiency: Less distance = less time wasted
- Wear and tear: Equipment lasts longer
- Energy consumption: Lower cost

**Target**: Minimize

**Agent learning**: Agents learn efficient routes, task grouping to reduce travel

### 4. Task Backlog

**Definition**: Number of unassigned or incomplete tasks at any moment

**Why it matters**:
- System health: Growing backlog = overwhelmed
- Responsiveness: Large backlog = slow response
- Bottleneck indicator: Reveals constraints

**Target**: Stable, low backlog

**Monitoring**: Spike in backlog = problem, sustained growth = capacity issue

### 5. Equipment Utilization

**Definition**: Percentage of time equipment is in use vs available

**Why it matters**:
- Resource allocation: Do we have enough equipment?
- Contention: Are agents waiting for equipment?
- Cost efficiency: Underutilized equipment = waste

**Target**: 60-80% (some idle capacity is good)

### 6. Error Rate

**Definition**: Failed tasks, dropped tasks, incorrect actions

**Why it matters**:
- Quality: Errors cost time to fix
- Reliability: High errors = unreliable system
- Learning: Agents should reduce errors over time

**Target**: Near zero (errors should be rare)

**Types of errors**:
- Picked wrong item
- Dropped task (abandoned midway)
- Collision with other agent
- Missed deadline

## Agent-Level Metrics

### Individual Performance

Each agent is evaluated on:

**Tasks Completed**: Total number of tasks completed
**Tasks Abandoned**: Tasks started but not finished
**Average Task Time**: Mean time to complete tasks
**Distance Traveled**: Total distance per day
**Equipment Usage**: Time using equipment vs manual
**Break Time**: Time spent resting

**Leaderboard**: Agents can be ranked by performance (creates mild competition, drives learning)

**Rationale**: Individual metrics help agents understand their own performance. Some agents may specialize (e.g., "I'm fast at picking but slow at receiving").

## Learning Metrics

### Convergence Indicators

**Q-Value Stability**: How much Q-values change over time
- Stable = converged (learned optimal)
- Unstable = still learning or environment changed

**Exploration Rate**: Agent's epsilon over time
- Should decrease from 0.5 to ~0.1
- Spikes indicate performance problems (adaptive re-exploration)

**Knowledge Base Growth**: Number of facts in Blackboard
- Should grow initially, then stabilize
- High churn = unstable environment

**Rationale**: Learning metrics tell us if agents are actually learning or just flailing.

## Emergent Behavior Metrics

### Patterns to Observe

**Specialization**:
- Do agents specialize in specific task types?
- Do agents have preferred zones?

**Cooperation**:
- Do agents help each other?
- Do agents avoid interfering with each other?

**Innovation**:
- Do agents discover novel strategies?
- Do agents deviate from WMS priorities effectively?

**Efficiency**:
- Do agents group tasks intelligently?
- Do agents optimize routes?

**Adaptability**:
- How do agents respond to disruptions?
- Do agents recover from breakdowns?

**Rationale**: These metrics reveal the "interesting" behaviors. We want to see agents discover strategies we didn't program.

## Comparative Metrics

### A/B Testing

To evaluate if a behavior is "better", compare:

**Baseline**: Default WMS rules (agents follow priorities)
**Learned**: Agent-discovered strategies

**Comparison points**:
- Orders/day (primary)
- Cycle time (secondary)
- Agent satisfaction (breaks, fatigue)

**Transfer to real world**:
- If learned strategy beats baseline in simulation
- And strategy is interpretable
- Then test in real warehouse

**Rationale**: The ultimate goal is discovering transferable innovations. Comparative metrics tell us what's better.

## Data Collection

### Logging Strategy

**Event-level logging**:
```python
log_event({
    'timestamp': t,
    'agent_id': id,
    'event_type': 'task_completed' | 'movement' | 'collision',
    'details': {...}
})
```

**Snapshot logging**:
```python
log_snapshot({
    'timestamp': t,
    'orders_shipped_today': count,
    'backlog_size': size,
    'agent_positions': [(id, x, y, z)],
    'equipment_states': [...]
})
```

**Sampling**:
- Event logs: Every event (complete)
- Snapshot logs: Every simulated hour (manageable size)

**Rationale**: Need both fine-grained data (for analysis) and coarse snapshots (for trends).

## Analysis and Visualization

### Time Series Analysis

Track metrics over time:
- Orders/day trends (improving? stable?)
- Backlog dynamics (spikes? patterns?)
- Agent performance over lifetime (learning curve?)

**Patterns to look for**:
- **Improvement trend**: Agents getting better over time
- **Plateau**: Convergence to optimal behavior
- **Oscillation**: Unstable or periodic behavior
- **Sudden drops**: Disruptions, agent death, learning events

### Comparative Analysis

Compare across scenarios:
- Different warehouse layouts
- Different agent counts
- Different demand patterns
- Different reward weights

**Goal**: Find robust strategies that work across conditions

### Behavior Clustering

Cluster agents by behavior:
- Task preferences (picking vs replenishment)
- Zone preferences (zone A vs zone B)
- Equipment preferences (forklift vs manual)
- Risk tolerance (exploration rate)

**Goal**: Understand natural agent specialization and roles

## Success Criteria

### What Defines a Successful Simulation?

**Minimum viable**:
- Agents complete tasks reliably
- Orders ship at acceptable rate
- System doesn't collapse

**Good**:
- Agents outperform baseline WMS rules
- Stable operation over long periods
- Emergent specialization visible

**Excellent**:
- Significant improvement over baseline (20%+ more orders/day)
- Novel, interpretable strategies discovered
- Strategies transferable to real warehouse

**Breakthrough**:
- Entirely new operational paradigm discovered
- Challenges conventional warehouse wisdom
- Successfully implemented in real warehouse

**Rationale**: Clear success criteria guide the research. We're not just building a simulation—we're discovering innovations.

## Ethical Considerations

### Agent "Welfare"

While these are simulated agents, we may want to consider:

**Fatigue management**: Agents shouldn't be perpetually exhausted
**Break fairness**: All agents should get adequate rest
**Work distribution**: Work should be reasonably balanced

**Why this matters**:
- Unbalanced systems may not be sustainable
- Real warehouse workers have labor protections
- Agents may discover exploitative strategies (ignore them)

**Rationale**: We want to discover efficient strategies, not brutal ones. The simulation should reflect ethical constraints.
