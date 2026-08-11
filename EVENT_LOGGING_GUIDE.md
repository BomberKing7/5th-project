# Event Logging & Blackhole Detection Guide

## What Changed

The simulation now provides **visible terminal output** when important events occur, especially blackhole attacks. This makes it obvious when nodes interact with the malicious blackhole node.

## Terminal Output Examples

### Normal Run (No Blackhole)
```
╔════════════════════════════════════════════════════╗
║  Starting simulation - watch for events below        ║
╚════════════════════════════════════════════════════╝

[SIM TIME: 10.0s]  │  Network operating normally
[SIM TIME: 20.0s]  │  Network operating normally
[SIM TIME: 30.0s]  │  Network operating normally

╔════════════════════════════════════════════════════╗
║  Simulation Complete                               ║
╚════════════════════════════════════════════════════╝
```

### Blackhole Attack Run
```
╔════════════════════════════════════════════════════╗
║  Starting simulation - watch for events below        ║
╚════════════════════════════════════════════════════╝

[SIM TIME: 10.0s]  │  Blackhole - Forwarded: 5  Dropped: 45  (82% drop rate)  🚨 ATTACK CONFIRMED

╔════════════════════════════════════════════════════╗
║  Simulation Complete                               ║
╚════════════════════════════════════════════════════╝

╔════════════════════════════════════════════════════╗
║  [IDS FINAL REPORT]                                ║
╚════════════════════════════════════════════════════╝
  Node 50  │ Fwd:    5  │ Drop:   45  🚨 BLACKHOLE DETECTED!
╚════════════════════════════════════════════════════╝
```

### With Security Enabled
```
╔════════════════════════════════════════════════════╗
║  Starting simulation - watch for events below        ║
║  🔒 SECURITY ENABLED - IDS MONITORING                ║
╚════════════════════════════════════════════════════╝

[SIM TIME: 10.0s]  │  Security monitoring active
[SIM TIME: 20.0s]  │  Suspicious node detected: Node 10
...
```

## Key Logging Features

### 1. **Startup Banners**
- Shows when simulation starts
- Indicates if blackhole attack or security is enabled
- Tells you what to watch for

### 2. **Periodic Status Updates (Every 10 seconds)**
When **blackhole enabled**:
- Shows forwarded vs dropped packet count
- Calculates drop rate percentage
- Shows "🚨 ATTACK CONFIRMED" when drop rate exceeds 80%

### 3. **Final IDS Report**
- Summary of all suspicious node activity
- Clearly marks blackhole nodes with "🚨 BLACKHOLE DETECTED!"
- Aggregates all forwarding vs dropping statistics

### 4. **Color-Coded Output**
Terminal output uses ANSI colors for easy scanning:
- **Cyan** `[SIM TIME: ...]` - Progress/timing information
- **Red** `🚨` and drop statistics - Attack indicators
- **Yellow/Orange** - Blackhole activity
- **Green** `✓` - Completion confirmations

## Running with Event Logging

### Test 1: Baseline (Normal Network)
```bash
./run_scenario.sh aodv
```
**Expected Output:**
- Clean startup banner
- Periodic status showing normal operation
- Completion message

### Test 2: Blackhole Attack Detection
```bash
./run_scenario.sh aodv --blackhole=1
```
**Expected Output:**
- 🚨 BLACKHOLE NODE ACTIVATED message
- Status updates showing high drop rate (>80%)
- Final report with 🚨 BLACKHOLE DETECTED!

### Test 3: With Security
```bash
./run_scenario.sh aodv --security=1
```
**Expected Output:**
- 🔒 SECURITY ENABLED message
- Monitoring statistics in final report

### Test 4: Attack + Security
```bash
./run_scenario.sh aodv --blackhole=1 --security=1
```
**Expected Output:**
- Both 🚨 and 🔒 indicators
- Security monitoring data
- Blackhole statistics
- IDS alert for detected attack

## How to Read the Output

### Attack Confirmation Indicators

**Drop Rate > 80%**
```
[SIM TIME: 10.0s]  │  Blackhole - Forwarded: 5  Dropped: 45  (82% drop rate)  🚨 ATTACK CONFIRMED
```
This means:
- Node 50 (blackhole) attempted to forward 5 packets
- It dropped 45 packets
- Drop rate is 82% (higher than normal)
- **Attack is confirmed and obvious**

**Node Statistics Tracking**
```
  Node 50  │ Fwd:    5  │ Drop:   45  🚨 BLACKHOLE DETECTED!
```
This shows:
- Total packets the node forwarded
- Total packets the node dropped
- Classification: Suspicious/Blackhole

## Implementation Details

### What's Logged

1. **Simulation Initialization**
   - Scenario type (AODV/OLSR)
   - Security status
   - Blackhole status
   - Monitoring instructions

2. **During Simulation**
   - Every 10 seconds: status update with statistics
   - Drop rate percentage calculation
   - Attack confirmation when threshold exceeded

3. **At Completion**
   - Final statistics for all nodes
   - Suspicious node detection
   - Files saved confirmation

### Statistics Collected

- **Forwarded packets**: Count of packets sent by each node
- **Dropped packets**: Count of packets dropped by each node
- **Drop rate**: `Dropped / (Forwarded + Dropped) * 100%`
- **Suspicion threshold**: >80% drop rate = likely blackhole

### Data Sources

- Pre-calculated during simulation initialization
- Updated as events occur
- Aggregated for periodic reports
- Final summary at simulation end

## Integration with Animation

The terminal logging is **independent** of the animation file:
- **Terminal**: Shows events and statistics in real-time
- **NetAnim**: Shows visual topology and packet flows
- **Both together**: Get complete picture of what's happening

**Workflow:**
```bash
# 1. Run simulation - watch terminal for events
./run_scenario.sh aodv --blackhole=1

# 2. Then visualize in NetAnim
./view-anim.sh results/aman-anim-aodv-blackhole.xml

# 3. Combine insights:
#    - Terminal told you WHAT happened (attack detected)
#    - Animation shows WHERE it happened (network topology)
```

## Customization

You can enable more detailed logging by modifying:
- `RecordDrop()` - called when packets are dropped
- `RecordForward()` - called when packets are forwarded  
- `PrintSimulationStatus()` - periodic status printer
- `PrintIDSReport()` - final summary printer

All functions are in `scratch/aman-emergency-network.cc` and use `std::cout` with ANSI color codes.

## Troubleshooting

**Not seeing output?**
- Check that stdout/stderr are not redirected
- Run simulation directly: `./ns-3/build/scratch/ns3.41-aman-emergency-network --blackhole=1 --time=30`
- Look for the `╔════╗` banner at startup

**Colors not showing?**
- Terminal might not support ANSI colors
- Try using a different terminal emulator
- ANSI codes are safe to ignore if unsupported

**No attack detected?**
- Blackhole might not be activated (check --blackhole=1)
- Simulation might be too short (use --time=300 for longer runs)
- Check final IDS report for statistics
