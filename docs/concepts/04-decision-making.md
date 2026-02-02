# Decision Making

## Overview

Agents make decisions using **Q-Learning**, a reinforcement learning algorithm where agents learn through trial-and-error. They balance exploring new behaviors with exploiting known successful strategies, all while optimizing dual objectives (local performance and global warehouse performance).

## Q-Learning Fundamentals

### Core Concept

Agents learn a **Q-function**: Q(state, action) = expected future reward

**How it works**:
1. Observe current state
2. Choose action (explore or exploit)
3. Perform action, observe reward and new state
4. Update Q-value for (state, action)
5. Repeat

### Q-Value Update

```python
Q[state][action] = Q[state][action] + α * (reward + γ * max(Q[new_state]) - Q[state][action])
```

**Where**:
- **α (alpha)**: Learning rate (how fast we update, typically 0.1)
- **γ (gamma)**: Discount factor (how much we value future rewards, typically 0.9)
- **reward**: Immediate reward received
- **max(Q[new_state])**: Best expected reward from new state

**Rationale**: Simple, well-understood, effective for discrete action spaces. No deep learning required.

## State Representation

### What an Agent Sees

An agent's state includes:

```python
state = {
    # Self
    'position': (x, y, z),
    'current_load': weight_and_volume,
    'fatigue': 0.0 to 1.0,
    'energy': 0.0 to 1.0,
    'equipment': equipment_type or None,

    # Nearby environment
    'nearby_agents': [(agent_id, position, type)],
    'nearby_tasks': [(task_id, type, priority)],
    'nearby_obstacles': [(position, type)],
    'nearby_equipment': [(equipment_id, type, available)],

    # Task queue
    'my_tasks': [(task_id, priority, age)],

    # Time
    'time_of_day': hour,
    'day_of_week': day,
    'simulation_day': day_number
}
```

**Rationale**: Rich state representation enables nuanced decision-making. Agents consider their own state, environment, opportunities, and temporal context.

## Action Space

### What an Agent Can Do

At any moment, an agent can:

```python
actions = {
    # Movement
    'move_north', 'move_south', 'move_east', 'move_west',
    'move_up', 'move_down',  # For multi-level warehouses

    # Task management
    'accept_next_task',  # Take highest priority task from queue
    'accept_specific_task',  # Choose a specific task
    'defer_task',  # Postpone a task
    'abandon_task',  # Give up on current task

    # Equipment
    'pickup_equipment',  # If equipment nearby and available
    'dropoff_equipment',  # Return equipment to its location

    # Self-care
    'take_break',  # Go to break area
    'recharge',  # For vehicles/battery
    'rest',  # Recover from fatigue

    # Knowledge
    'read_blackboard',  # Check shared knowledge
    'write_blackboard',  -# Share observation

    # Social
    'observe_agent',  # Watch another agent work
    'help_agent'  # Assist another agent (if appropriate)
}
```

**Rationale**: Comprehensive action space enables complex behaviors. Agents can work, rest, learn, and interact.

## Reward Function

### Dual Objectives with Exact Values

Agents receive rewards for **both** local performance and global warehouse performance with precisely tuned values:

```python
final_reward = (local_reward * 1.0) + (global_reward * 0.5)
```

### Local Rewards (Individual Performance)

**Positive Rewards**:
```python
task_completed = +10           # Complete a task successfully
task_completed_fast = +5       # Bonus for faster than average completion
helped_another_agent = +3      # Assist another agent
found_efficient_route = +2     # Discover a shortcut (new behavior)
taking_break_when_tired = +5   # Take break when fatigue > 0.7
equipment_dropoff = +0.5       # Return equipment (symmetric with pickup)
```

**Negative Rewards**:
```python
task_abandoned = -5            # Abandon a task
collision = -2                 # Collide with another agent
picked_wrong_item = -3         # Picking error
missed_deadline = -8           # Task completed after deadline
taking_break_when_fresh = -2   # Unjustified break (fatigue < 0.3)
working_while_exhausted = -3   # Work with fatigue > 0.9
equipment_pickup = -0.5        # Opportunity cost of taking equipment
time_spent_working = -0.01     # Per second worked (temporal penalty)
distance_traveled = -0.1       # Per meter traveled
```

**Rationale**: Coherent scale where local rewards range from -10 to +20. Task completion (+10) is the reference action. Breaks when tired are encouraged (+5) while unjustified breaks are discouraged (-2).

### Global Rewards (Warehouse Performance)

**Positive Rewards** (all agents receive):
```python
order_shipped = +20            # Order completely shipped (primary objective)
record_throughput = +10        # Daily record broken
bottleneck_cleared = +5        # Critical bottleneck resolved
all_shipped_on_time = +8       # 100% on-time delivery rate
```

**Negative Rewards** (all agents receive):
```python
order_delayed = -5             # Order shipped late
backlog_increasing = -2        # Backlog growing
low_throughput_hour = -1       # Hour below target throughput
```

**Rationale**: Order shipped (+20) is twice a task completion, making it the dominant global objective. All agents benefit when warehouse succeeds, creating natural cooperation.

### Reward Balance

**Why 1.0:0.5 local:global ratio?**
- Local reward more important (agent must survive individually)
- Global reward still 33% of total (creates meaningful tension)
- No objective dominates completely
- Balanced incentives for cooperation and self-interest

### Example Scenarios

**Scenario 1: Agent completes 3 tasks in one hour**
```
Tasks: 3 × (+10) = +30
Distance: 150m × (-0.1) = -15
Time: 3600s × (-0.01) = -36
Local total = -21

Global (5 orders shipped): 5 × (+20) × 0.5 = +50

Final reward = +29
```

**Scenario 2: Agent takes break when tired**
```
Break (fatigued): +5
Time (no work penalty): 0
Fatigue recovered: +20 implicit (future performance)
Local total = +5 (but recovers from fatigue)

Global: continues receiving global rewards

Valid and encouraged strategy
```

**Scenario 3: Agent abandons task**
```
Abandon: -5
Missed completion: 0 instead of +10 = -10 opportunity cost

Immediate cost = -15

Agent avoids wasted time/congestion (may be optimal in some cases)
```

## Q-Learning Implementation

### Tabular Q-Learning with State Hashing

**Choice**: Tabular Q-learning (not Deep Q-Networks)

```python
class QTable:
    def __init__(self):
        self.q_values = {}  # state_hash -> {action: q_value}

    def get(self, state_hash, action):
        if state_hash not in self.q_values:
            self.q_values[state_hash] = {}
        return self.q_values[state_hash].get(action, 0.0)

    def update(self, state_hash, action, value):
        if state_hash not in self.q_values:
            self.q_values[state_hash] = {}
        self.q_values[state_hash][action] = value

    def _hash_state(self, state):
        return tuple(sorted(state.items()))
```

### Why Tabular Q-Learning?

**Advantages**:
- **Simple**: Few lines of Python, no deep learning frameworks
- **Interpretable**: Can inspect Q-values for debugging
- **Lightweight**: No neural network training overhead
- **Deterministic**: No stochasticity from network initialization
- **Fast**: O(1) dictionary lookup

**Why NOT Deep Q-Networks (DQN)?**
| Aspect | DQN | Tabular Q-Learning |
|--------|-----|-------------------|
| Complexity | High (neural networks) | Low (dict) |
| Dependencies | TensorFlow/PyTorch | None |
| Performance | Slow (training) | Fast (lookup) |
| Memory | Higher | Lower |
| Debug | Difficult (black box) | Easy (read values) |
| Stability | Unstable (vanishing gradients) | Stable |

**Our scale**: ~100 agents, ~1-10M state space = tabular Q-learning is sufficient.

### Q-Learning Update

```python
class OptimizedQLearning:
    def __init__(self, learning_rate=0.1, discount=0.9, epsilon=0.5):
        self.alpha = learning_rate      # How fast we update
        self.gamma = discount           # Future reward importance
        self.epsilon = epsilon          # Exploration rate
        self.q_table = QTable()

    def update(self, state, action, reward, next_state):
        current_q = self.q_table.get(state, action)
        max_next_q = self.get_max_q(next_state)

        new_q = current_q + self.alpha * (
            reward + self.gamma * max_next_q - current_q
        )

        self.q_table.set_q(state, action, new_q)
```

**Hyperparameters**:
- **α (alpha) = 0.1**: Moderate learning rate (balances stability vs adaptability)
- **γ (gamma) = 0.9**: Values future rewards (agents plan ahead)
- **ε (epsilon)**: Starts at 0.5, decays to 0.1 (adaptive exploration)

## Exploration vs Exploitation

### Epsilon-Greedy Strategy

Agents randomly explore with probability **epsilon**:

```python
if random() < epsilon:
    action = random_action()  # Explore
else:
    action = argmax(Q[state])  # Exploit
```

### Adaptive Epsilon

Epsilon changes based on agent age and performance:

```python
# Initial high exploration
epsilon = 0.5  # Young agents explore 50% of time

# Decay with experience
epsilon = max(0.1, 0.5 * exp(-age/100))
# Asymptotically approaches 10% exploration

# Adapt to performance
if recent_rewards < average_rewards * 0.8:
    epsilon = min(0.8, epsilon * 1.5)  # Explore more if struggling
elif recent_rewards > average_rewards * 1.2:
    epsilon = max(0.05, epsilon * 0.9)  # Explore less if thriving
```

**Rationale**:
- Young agents explore heavily (discover strategies)
- Old agents exploit knowledge (use proven strategies)
- Struggling agents explore more (find new solutions)
- Thriving agents exploit more (refine successful strategies)

### Exploration Strategies

When exploring, agents may:
1. **Random action**: Try any valid action
2. **Similar to previous**: Try action similar to what worked before
3. **Opposite of previous**: Try something different
4. **Imitate successful**: Copy what worked for others

**Rationale**: Random exploration is simple but inefficient. More sophisticated exploration accelerates learning.

## State Representation

### Compact State for Q-Learning

To keep the Q-table manageable, agent states are **bucketized** (discretized) to reduce the state space while preserving important distinctions.

### Full State (For Analysis)

```python
full_state = {
    # Position
    'position': (x, y, z),

    # Agent status
    'fatigue': 0.0 to 1.0,
    'energy': 0.0 to 1.0,
    'load_ratio': current_load / max_load,
    'has_equipment': True/False,
    'equipment_type': equipment_type or None,

    # Tasks
    'n_tasks_in_queue': 0-20+,
    'oldest_task_age': seconds,
    'highest_task_priority': 0.0-1.0,

    # Environment (within vision radius)
    'n_nearby_agents': 0-10+,
    'n_nearby_tasks': 0-10+,
    'n_nearby_equipment': 0-5+,

    # Temporal
    'hour_of_day': 0-23,
    'day_of_week': 0-6,

    # Recent performance
    'recent_success_rate': 0.0-1.0,
    'recent_rewards': average,
}
```

**Size**: ~20 continuous features

### Compact State (For Q-Learning)

```python
def bucketize(value, n_buckets):
    return int(value * n_buckets)  # 0 to n_buckets-1

compact_state = {
    # Position bucketized (10x10x10 grid)
    'x_bucket': bucketize(x / warehouse_width, 10),
    'y_bucket': bucketize(y / warehouse_length, 10),
    'z_bucket': bucketize(z / warehouse_height, 10),

    # Agent status bucketized
    'fatigue_bucket': bucketize(fatigue, 5),      # 5 levels
    'energy_bucket': bucketize(energy, 5),        # 5 levels
    'load_bucket': bucketize(load_ratio, 3),      # 3 levels

    # Tasks bucketized
    'n_tasks': bucketize_min(n_tasks, 6, 5),      # 0, 1, 2-3, 4-7, 8+
    'oldest_task_age': bucketize(age / 3600, 6), # 0-5+ hours

    # Environment bucketized
    'n_agents': bucketize_min(n_nearby_agents, 4, 3),  # 0, 1, 2-3, 4+
    'n_tasks_nearby': bucketize_min(n_nearby_tasks, 6, 4),

    # Temporal discretized
    'time_period': discretize_hour(hour, 6),      # 6 periods of 4h
    'day_type': discretize_day(day, 3),          # weekday, weekend, holiday

    # Categorical
    'zone': zone_id,
    'activity': activity_type,
    'has_equipment': True/False,
}

def bucketize_min(value, max_bucket, n_buckets):
    """Bucketize with max cap for large values"""
    if value >= max_bucket:
        return n_buckets - 1
    return int((value / max_bucket) * n_buckets)
```

### State Hashing

```python
def hash_state(compact_state):
    """Create unique hash for Q-table lookup"""
    return tuple(sorted(compact_state.items()))
```

### State Space Size

```
Total states = 10 × 10 × 10           # Position (x, y, z)
            × 5 × 5 × 3               # Fatigue, energy, load
            × 5 × 6                   # Tasks, age
            × 3 × 4                   # Nearby agents, tasks
            × 6 × 3                   # Time period, day type
            × 8 × 5 × 2               # Zone, activity, equipment

≈ 90,000,000 theoretical states
```

**In practice**: Only 1-10M states actually visited (~1-11% of theoretical space)

**Memory**: ~1-10M states × ~100 bytes/state = ~100 MB - 1 GB per agent

## Q-Table Memory Management

### LRU with Frequency and Age

Q-tables can grow indefinitely. To manage memory, we use **LRU (Least Recently Used) with minimum frequency and maximum age**.

```python
class QTableManager:
    def __init__(self, max_entries=2_000_000, min_visits=10, max_age_hours=168):
        """
        max_entries: Max 2M entries per agent (~200 MB)
        min_visits: Delete if visited < 10 times (noise)
        max_age_hours: Delete if unused for 1 week (stale)
        """
        self.max_entries = max_entries
        self.min_visits = min_visits
        self.max_age_hours = max_age_hours

        self.q_values = {}    # state_hash -> {action: q_value}
        self.metadata = {}    # state_hash -> {visits, last_access, created}

    def get(self, state_hash, action):
        if state_hash in self.q_values:
            # Update metadata
            self.metadata[state_hash]['visits'] += 1
            self.metadata[state_hash]['last_access'] = now()
            return self.q_values[state_hash].get(action, 0.0)
        return 0.0

    def update(self, state_hash, action, value):
        if state_hash not in self.q_values:
            self.q_values[state_hash] = {}
            self.metadata[state_hash] = {
                'visits': 0,
                'last_access': now(),
                'created': now()
            }

        self.q_values[state_hash][action] = value
        self.metadata[state_hash]['visits'] += 1
        self.metadata[state_hash]['last_access'] = now()

        # Cleanup if necessary
        if len(self.q_values) > self.max_entries:
            self._cleanup()

    def _cleanup(self):
        """Remove least important entries"""
        to_remove = []

        for state_hash, meta in self.metadata.items():
            age_hours = (now() - meta['last_access']) / 3600

            if meta['visits'] < self.min_visits:
                # Rarely used (noise)
                to_remove.append(state_hash)
            elif age_hours > self.max_age_hours:
                # Stale (not used recently)
                to_remove.append(state_hash)

        # If still too many, remove oldest
        if len(to_remove) < len(self.q_values) - self.max_entries:
            sorted_by_age = sorted(
                self.metadata.items(),
                key=lambda x: x[1]['last_access']
            )
            excess = len(self.q_values) - self.max_entries
            for state_hash, _ in sorted_by_age[:excess]:
                to_remove.append(state_hash)

        # Delete
        for state_hash in to_remove:
            del self.q_values[state_hash]
            del self.metadata[state_hash]
```

### Why This Strategy?

**Three-level cleanup**:
1. **Frequency filter**: States visited < 10 times = anomalies (remove)
2. **Age filter**: States unused for 1 week = stale (remove)
3. **LRU fallback**: Remove oldest if still over limit

**Benefits**:
- Keeps important, frequently-used states
- Removes noise (rare states)
- Adapts to changing environment (old states)
- Prevents unbounded memory growth

**In practice**:
- Young agents: Rapid growth, then stabilize
- Old agents: Stable size, occasional cleanup
- Total memory: ~500 MB - 2 GB for 100 agents

## Agent Initialization

### Three-Phase Initialization

New agents don't start completely blank. They receive **base instincts**, read the **Blackboard**, and optionally **observe** experienced agents.

### Phase 1: Base Instincts

```python
class NewAgentInitializer:
    def initialize_with_instincts(self, agent):
        """Pre-wire basic survival behaviors"""

        # Instinct 1: If tired → take break
        for state in states_with(fatigue > 0.7):
            agent.set_q_value(state, 'take_break', +5)
            agent.set_q_value(state, 'continue_work', -10)

        # Instinct 2: If battery low → recharge
        for state in states_with(battery < 0.2):
            agent.set_q_value(state, 'recharge', +10)
            agent.set_q_value(state, 'continue_work', -15)

        # Instinct 3: If task available → consider it
        for state in states_with_available_tasks():
            agent.set_q_value(state, 'accept_task', +2)

        # Instinct 4: Avoid collisions
        for state in states_near_obstacle():
            agent.set_q_value(state, 'wait', +1)
            agent.set_q_value(state, 'move_forward', -5)

        # Instinct 5: Equipment for heavy loads
        for state in states_with_heavy_load():
            agent.set_q_value(state, 'use_equipment', +3)
            agent.set_q_value(state, 'carry_manual', -2)
```

**Why base instincts?**
- Avoids stupid behaviors (working until collapse)
- Accelerates learning (starts with common sense)
- More realistic (like employee training)
- Non-dogmatic (can be unlearned if wrong)

### Phase 2: Read Blackboard

```python
def initialize_from_blackboard(agent):
    """Agent reads organizational knowledge"""

    # Spatial facts
    spatial_facts = agent.read_blackboard('spatial')
    for fact in spatial_facts:
        if fact['confidence'] > 0.7:  # Only reliable facts
            if fact['info'] == 'congested':
                state = create_state_with_location(fact['location'])
                agent.set_q_value(state, 'avoid_zone', +1)
            elif fact['info'] == 'fast_path':
                agent.set_q_value(state, 'prefer_path', +1)

    # Product knowledge
    product_facts = agent.read_blackboard('products')
    for fact in product_facts:
        if fact['confidence'] > 0.7:
            if 'heavy' in fact['info']:
                state = create_state_with_product(fact['product_id'])
                agent.set_q_value(state, 'use_equipment', +2)
```

**Why read Blackboard?**
- Agent arrives with "employee handbook"
- Knows problem zones, special products
- Avoids repeating others' mistakes

### Phase 3: Observation Period (Optional)

```python
class ObservationPeriod:
    def __init__(self, duration_hours=8):
        self.duration = duration_hours

    def observe(self, new_agent, experienced_agents):
        """New agent watches experienced agent work"""

        mentor = random.choice(experienced_agents)

        start_time = now()
        while now() - start_time < self.duration:
            mentor_state = mentor.get_state()
            mentor_action = mentor.get_last_action()
            mentor_reward = mentor.get_last_reward()

            # Reinforce own Q-values (without acting)
            new_agent.observe_transition(
                state=mentor_state,
                action=mentor_action,
                reward=mentor_reward
            )
```

**Why observation?**
- Social learning (like on-the-job training)
- Accelerates learning even more
- Sees "how we do things here"

### Initialization Levels

```yaml
agents:
  initialization:
    use_base_instincts: true      # ~50-100 Q-values
    read_blackboard: true          # ~100-500 Q-values
    observation_period_hours: 8    # ~1000-5000 Q-values
                                   # Set to 0 to disable
```

### Total Initial Q-Values

- **Base instincts only**: ~50-100 Q-values
- **+ Blackboard**: ~150-600 Q-values
- **+ Observation**: ~1150-5600 Q-values
- **Remaining**: Start at 0 (explore and learn)

**Compared to total**: ~1-10M Q-values per agent

**Conclusion**: Initialization provides a tiny head start (<1%) while preserving most learning potential.

## Task Selection

### Personal Task Queue

Each agent maintains a prioritized queue of WMS-assigned tasks:

```python
my_tasks = [
    {'id': 1, 'type': 'pick', 'priority': 0.9, 'age': 120},
    {'id': 2, 'type': 'stock', 'priority': 0.5, 'age': 45},
    {'id': 3, 'type': 'pick', 'priority': 0.7, 'age': 200}
]
```

### Selection Decision

When choosing a task, agent considers:
- **Task priority**: WMS assigned priority
- **Task age**: How long has it been waiting?
- **Task type**: Do I prefer this type of work?
- **Task location**: Is it convenient to my current position?
- **My current state**: Am I too tired? Do I have capacity?
- **Global context**: Is the warehouse overwhelmed?

**Decision**:
- Agent may ignore WMS priority entirely
- Agent may choose based on personal preferences
- Agent may consider global needs

**Rationale**: Autonomy enables discovery of novel prioritization strategies. Agents may find better ways than WMS rules.

## Long-Term Learning

### Knowledge Accumulation

Over months/years of simulation:
- Q-values converge to optimal policies
- Blackboard accumulates rich knowledge
- Agent behaviors become increasingly sophisticated

### Forgetting and Relearning

- Old Q-values may decay if not used
- Blackboard facts decay over time
- Agents can "unlearn" obsolete strategies

**Rationale**: Warehouses change. Agents must adapt, not just converge once and stay static.

### Cross-Generational Learning

When old agents die and new agents arrive:
- Individual Q-values are lost (death)
- Valuable insights remain in Blackboard (survival)
- New agents learn faster from collective knowledge
- New agents may discover new strategies (innovation)

**Rationale**: Like real organizations, corporate memory persists but individuals bring fresh perspectives.
