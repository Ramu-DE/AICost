# AICost Framework
## Turning AI Spend into Provable Business Returns

> "Between Q1 2025 and Q1 2026, the blended cost of AI fell 67% per token. Yet enterprise AI bills went up. Cheaper tokens did not produce cheaper AI." — FinOps X 2026

---

## The Problem

Most organisations treating AI spend like a cloud infrastructure line item. They track tokens consumed. They don't track outcomes produced. The result: finance sees a growing cost centre, engineering sees a black box, and leadership can't answer the one question that matters —

**"What is our AI actually returning?"**

This framework gives you the answer — and the process to keep getting it.

---

## The Four Pillars

```
┌─────────────────────────────────────────────────────────────────┐
│              AI COST → BUSINESS RETURN FRAMEWORK                │
├──────────────┬──────────────┬─────────────────┬────────────────┤
│  PILLAR 1    │  PILLAR 2    │   PILLAR 3      │  PILLAR 4      │
│              │              │                 │                │
│  TOKEN       │  OUTCOME     │   COST          │  SHIFT         │
│  ATTRIBUTION │  PER TOKEN   │   HYGIENE       │  LEFT          │
│              │              │                 │                │
│  What are    │  What is     │   Is the        │  Prove ROI     │
│  your tokens │  each token  │   foundation    │  before the    │
│  actually    │  returning   │   clean enough  │  bill arrives  │
│  doing?      │  in business │   to measure?   │                │
│              │  value?      │                 │                │
├──────────────┴──────────────┴─────────────────┴────────────────┤
│                    OUTCOME: Board-Ready AI ROI                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Why This Is Urgent Now — Market Context

### The Token Economics Paradox (2026)
- Enterprise AI spend grew **36% YoY** (avg monthly: $63K → $85.5K) — CloudZero 2025
- Token cost per unit fell **67%** in 12 months — yet bills went up
- Reason: **Reasoning models think 3x more tokens per task**. Agentic loops consume **10-100x** more tokens than chat. Longer context windows bloat every request.
- Result: Volume exploded faster than unit cost fell

### The Accountability Gap
- **GPU spend is now the #1 FinOps concern** for AI-first orgs, surpassing general cloud — FinOps Foundation 2026
- **Most enterprises cannot answer**: which team owns which slice of AI spend?
- BCG 2026: CFOs, CIOs, and CTOs "inherit a big new cost" — tokens consumed to produce business outcomes — with no standard way to measure it
- Gartner: **50% of GenAI projects will overrun budgets by 2028** due to poor architecture and lack of operational know-how

### The Opportunity
- Teams that connect token spend to business outcomes get **budget protection** (finance can't cut what has proven ROI)
- Teams with clean cost attribution move **3x faster** on AI investment decisions
- Shift-left cost guardrails reduce AI waste by **40-60%** before it's sunk — Harness FinOps 2026

---

## The Framework at a Glance

### Pillar 1 — Token Attribution
*See what your AI tokens are actually returning*

**What it is:** Token-level tagging and attribution that traces every token to the team, feature, use case, and outcome that consumed it.

**The gap it closes:** Right now your AI bill is one number. Attribution turns it into: "Our clinical search feature consumed $12K last month at $0.043/query and returned 847 successful researcher sessions."

**Core components:**
- Dimensional tagging taxonomy (team / feature / use-case / model / environment)
- Unit economics KPIs: cost-per-task, cost-per-user, cost-per-outcome
- Attribution at the agent loop level (not just API call level)

→ Full detail: [TOKEN_ATTRIBUTION.md](TOKEN_ATTRIBUTION.md)

---

### Pillar 2 — Outcome Per Token
*Connect every token to an outcome*

**What it is:** A framework mapping token spend to the business value it produces — in metrics finance and engineering both accept.

**The gap it closes:** Token spend is an input metric. Business value is the output metric. Right now there's no bridge. Outcome-per-token builds the bridge.

**Core components:**
- Outcome taxonomy: time saved, error reduced, revenue enabled, risk avoided
- ROI narrative templates for board/CFO presentations
- The 3-tier value stack: operational → functional → strategic value
- Token efficiency score: (business value produced) / (tokens consumed)

→ Full detail: [OUTCOME_PER_TOKEN.md](OUTCOME_PER_TOKEN.md)

---

### Pillar 3 — Cost Hygiene
*Fix the foundation before AI spend exposes it*

**What it is:** The foundational practices — tagging governance, cost allocation, commitment strategy — that make measurement possible.

**The gap it closes:** Poor tagging makes attribution impossible. Weak allocation means teams can't own their costs. Misaligned commitments waste 30-40% on reserved capacity that doesn't match actual usage patterns.

**Core components:**
- Mandatory tag schema enforcement at deployment time
- Chargeback vs showback models
- Reserved capacity vs on-demand vs spot strategy for AI workloads
- Anomaly detection thresholds and alerting

→ Full detail: [COST_HYGIENE.md](COST_HYGIENE.md)

---

### Pillar 4 — Shift Left
*Prove ROI before the bill arrives*

**What it is:** Embedding cost guardrails and outcome targets directly into the CI/CD pipeline so engineers see cost impact before deployment.

**The gap it closes:** Most teams discover AI cost problems after the bill arrives. Shift-left moves cost visibility to the pull request, the deployment, the canary release — before spend is sunk.

**Core components:**
- Cost estimation gates in CI/CD (estimated token cost per PR)
- Outcome target contracts (deploy only if projected ROI ≥ threshold)
- Budget burn alerts wired to deployment decisions
- Cost-per-feature regression testing

→ Full detail: [SHIFT_LEFT.md](SHIFT_LEFT.md)

---

## The Measurement Stack

```
BUSINESS OUTCOMES (What the board sees)
    ↑
    │  Outcome-per-token ratio
    │  Board-ready ROI narratives
    │
FUNCTIONAL METRICS (What product sees)
    ↑
    │  Cost-per-feature, cost-per-task
    │  Token efficiency score
    │
UNIT ECONOMICS (What engineering sees)
    ↑
    │  Cost-per-1K tokens, cost-per-agent-loop
    │  Model-level and request-level attribution
    │
TOKEN ATTRIBUTION (The foundation)
    │  Team / Feature / Use-case / Model / Environment tags
    │  Dimensional cost allocation
    └──────────────────────────────────────────────────────────
```

---

## The ROI Narrative (Board-Ready)

The single slide that finance needs:

```
AI Investment:         $X spent on tokens this quarter
Attributed to:         N use cases across M teams
Top ROI use case:      [Use case] — $Y value / $Z cost = X:1 ROI
Worst ROI use case:    [Use case] — should be cut or redesigned
Net quarter ROI:       [Total value created] / [Total AI spend]
Next quarter target:   Improve token efficiency by X% by doing Y
```

---

## Quick Start — Use This Today

**Week 1:** Implement tag taxonomy (Pillar 3 — Cost Hygiene)
**Week 2:** Instrument your top 3 use cases with cost attribution (Pillar 1)
**Week 3:** Map each use case to a business outcome metric (Pillar 2)
**Week 4:** Add cost gate to your deployment pipeline (Pillar 4)

→ Run the calculator: [ROI_CALCULATOR.py](ROI_CALCULATOR.py)

---

## Files in This Framework

| File | What it covers |
|---|---|
| `FRAMEWORK.md` | This document — master overview |
| `TOKEN_ATTRIBUTION.md` | Token tagging, unit economics, attribution |
| `OUTCOME_PER_TOKEN.md` | ROI mapping, board narratives, efficiency scores |
| `COST_HYGIENE.md` | Tagging governance, allocation, commitments |
| `SHIFT_LEFT.md` | Pipeline guardrails, cost gates, pre-deployment ROI |
| `ROI_CALCULATOR.py` | Working Python calculator — use today |

---

*Framework based on: BCG AI Token Cost 2026, FinOps Foundation AI Working Group, Deloitte AI Token Economics for CFOs, Gartner GenAI Cost Predictions, CloudZero State of AI Costs 2025, Harness FinOps Excellence Summit 2026*
