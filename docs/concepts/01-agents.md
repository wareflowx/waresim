# Agents

## Overview

Agents are autonomous entities that operate within the warehouse environment. They have local objectives, contribute to global warehouse goals, and continuously learn through experience. Approximately 100 agents operate simultaneously in long-term simulations (months to years).

## Agent Types

All agent types are modeled to represent different warehouse roles:

- **Picker**: Order fulfillment and preparation
- **Stocker/Replenisher**: Restocking shelves and inventory management
- **Forklift Operator**: Heavy load movement (pallets)
- **Receiver**: Processing incoming goods
- **Return Handler**: Processing returned items
- **Coordinator/Supervisor**: Higher-level decision making (optional)

Each agent type has specific capabilities, preferred zones, and local objectives.

## Agent Capabilities

### Physical Attributes

Every agent possesses physical characteristics:
- **Speed**: Movement velocity (base speed modified by equipment and fatigue)
- **Carry Capacity**: Maximum weight and volume they can transport
- **Current Load**: What they are currently carrying (weight and volume)
- **Fatigue Level**: Increases with work, decreases performance, requires breaks
- **Energy Level**: Decreases with activity, requires periodic recharging/rest

### Cognitive Capabilities

- **Local Memory**: Episodic memory storing personal experiences (state → action → outcome)
- **Decision Making**: Q-learning based action selection with exploration/exploitation balance
- **Spatial Awareness**: Knowledge of own position, nearby objects, nearby agents
- **Vision**: Can see within a 5-cell radius (~15 meters), blocked by obstacles
- **Knowledge Access**: Read and write capabilities to the shared knowledge base

**Vision Details**:
- Vision radius: 5 cells in all directions (approximately 100-150 cells maximum)
- Obstacles block vision (cannot see through shelves, walls)
- Agents see: nearby agents, obstacles, equipment, items (on visible shelves), zones
- Enables anticipation, congestion avoidance, and equipment finding

### Equipment Usage

Agents can operate equipment to modify their capabilities:
- **Hand Truck**: Moderate speed (0.8×), increased capacity (3×)
- **Forklift**: Reduced speed (0.4×), high capacity (50×)
- **Pallet Jack**: Reduced speed (0.6×), high capacity (10×)
- **Scanner**: Increased task speed (1.2×)

**Equipment Placement**:
- Agents are **free to place equipment anywhere** they want
- No dedicated equipment storage zones
- Agents learn optimal placement through experience
- Creates emergent optimization problems (where to leave equipment for next use?)
- Equipment found only through vision (agents must physically see it)
- First-come-first-served for equipment contention

**Rationale**: Free equipment placement enables discovery of optimal locations. Agents learn through trial and error where equipment is most useful, creating evolving equipment distribution patterns.

## Agent Lifecycle

### Birth

New agents enter the simulation regularly (1-2 per simulated week):
- Start with **empty Q-values** (tabula rasa)
- Start with **empty local memory**
- Have access to **shared knowledge base** (collective memory)
- May observe experienced agents to learn

### Learning Phase

Young agents have high exploration rates (50% random actions) that gradually decrease with experience.

### Prime Working Period

Experienced agents have low exploration rates (10-20%) and primarily exploit learned knowledge.

### Death/Departure

Agents leave the simulation after a period (6-12 simulated months):
- **No knowledge transfer** - agents leave without transmitting individual knowledge
- Q-values and local memory are lost (individual knowledge dies with them)
- Only their contributions to the shared knowledge base remain

**Rationale**: Prevents stagnation by allowing new agents to bring fresh perspectives. Corporate memory persists through the Blackboard, but individual learning dies with each agent, enabling continuous evolution and innovation.

## Decision Making

### Exploration vs Exploitation

Agents balance trying new behaviors (exploration) with using known successful behaviors (exploitation):

```python
# High exploration for young agents
epsilon = 0.5  # 50% exploration initially

# Decreases with experience
epsilon = max(0.1, 0.5 * exp(-age/100))

# Increases if rewards drop (adaptation)
if recent_rewards < average_rewards:
    epsilon = min(0.8, epsilon * 1.5)
```

**Rationale**: Young agents explore heavily to discover effective strategies. Experienced agents exploit knowledge. If performance degrades, agents increase exploration to find new solutions.

### Dual Objectives

Each agent optimizes two objectives simultaneously:

1. **Local Objectives**: Personal performance metrics
   - Tasks completed
   - Time efficiency
   - Distance traveled

2. **Global Objectives**: Warehouse-wide performance
   - Orders shipped per day (primary metric)
   - Overall throughput
   - Resource utilization

**Rationale**: Agents must balance self-interest with collective good, creating complex emergent behaviors (cooperation, specialization, coordination).

## Fatigue and Energy

### Human Agents (Pickers, Stockers, etc.)

- **Fatigue accumulates** with work intensity and time
- **Performance decreases** as fatigue increases (up to -30% speed)
- **Mandatory breaks** every 4 hours simulated time
- **Energy recovers** during breaks

### Vehicles (Forklifts, Equipment)

- **Battery depletes** based on load and distance
- **Performance decreases** as battery lowers
- **Mandatory recharging** when below 20% capacity
- **Charging time** creates natural downtime

**Rationale**: Realistic constraints create interesting optimization problems. Agents learn to schedule breaks strategically, manage energy, and coordinate handoffs.

## Autonomy

Agents are **free to ignore WMS orders**. The WMS emits tasks, but agents decide:
- Whether to accept a task
- Which task to prioritize from their queue
- When to take breaks
- Whether to help another agent
- Whether to switch activities entirely

**Rationale**: True autonomy enables discovery of novel behaviors. Agents may invent new workflows that traditional WMS systems don't consider.

## Communication

### No Direct Agent-to-Agent Communication

Agents cannot send direct messages to each other. All knowledge sharing occurs through:
- **Shared Knowledge Base (Blackboard)**: Public memory accessible to all
- **Observation**: Watching other agents work and learning from their actions

**Rationale**: Removes complexity of direct communication protocols while still enabling social learning. The blackboard becomes the "corporate knowledge" of the warehouse.

### Knowledge Transfer

Experienced agents help novices through three mechanisms:

1. **Blackboard Writing**: Experts write observations, rules, patterns to shared base
2. **Observation**: Novices watch experts work and reinforce similar behaviors
3. **Mentorship (Optional)**: Experts can provide targeted advice in critical situations

**Rationale**: Mirrors real-world organizational learning. Corporate knowledge persists beyond individual employees.
