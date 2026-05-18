# Quick Start Guide

## Setup

This is the fastest way to get the application running.

### Terminal 1: Start Backend

```bash
cd ~/Desktop/dome-rescue/backend
source venv/bin/activate
pip install -r requirements.txt
python run.py
```

Wait for: `INFO:     Uvicorn running on http://0.0.0.0:8000`

### Terminal 2: Start Frontend

```bash
cd ~/Desktop/dome-rescue/frontend
npm install
npm start
```

Wait for browser to open to http://localhost:3000

### That's It!

The application is now running. Go to http://localhost:3000 and start using it.

## What You'll See

### Dispatch Configuration Tab
- Controls to set number of resources and emergencies
- "Run Allocation" button
- Information about the three algorithms

### Map View Tab (After Running Allocation)
- Visualization of resource and emergency locations
- Dropdown to switch between algorithms
- Assignment details below

### Algorithm Comparison Tab (After Running Allocation)
- Performance cards for each algorithm
- Comparison charts
- Detailed analysis

## What the Algorithms Do

**Your Problem:** You have helicopters, ground teams, and drones. Hikers are in danger on Half Dome. Which resource should you send to each emergency?

**Greedy Algorithm:** Quickly picks the best resource for each emergency, one by one. Fast (1ms) but not always optimal.

**Hungarian Algorithm:** Mathematically finds the absolute best assignment by considering all options at once. Slow (10ms) but guaranteed optimal.

**Domain-Aware:** Combines speed with Half Dome terrain knowledge. Understands that helicopters are better at high elevation, ground teams better at low elevation.

## Test Run

1. Keep defaults (4 resources, 3 emergencies)
2. Click "Run Allocation"
3. Switch to "Algorithm Comparison" tab
4. Notice: All three algorithms handle the emergencies differently
5. Check "Map View" to see visual assignments

---
