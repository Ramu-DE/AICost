# OUTCOME_PER_TOKEN.md
## Pillar 2: Connect Every Token to an Outcome

> "Enterprise AI spend reached $37B in 2025 — a 3.2x YoY increase. Yet most organisations cannot tell you the ROI of a single use case." — Glean 2026

---

## The Core Problem

Token spend is an input metric. Business value is an output metric. Finance speaks in outputs. Engineering speaks in inputs. Without a bridge, AI becomes a black budget line that finance wants to cut and engineering can't defend.

**Outcome Per Token (OPT)** is that bridge.

```
OPT = Business Value Produced ($) / Total Tokens Consumed
```

An OPT of 0.0001 means every token produces $0.0001 of business value.
Multiply by monthly tokens to get monthly business value.
Divide business value by AI cost to get ROI ratio.

---

## The Outcome Taxonomy

Four categories of business value AI produces — measurable, with formulas.

---

### Category 1: Time Saved

**What it is:** Human hours replaced or accelerated by AI.

**Formula:**
```
annual_value = hours_saved_per_week × 52 × fte_hourly_rate × team_size
roi_ratio    = annual_value / annual_ai_cost
```

**Example — Biomedical Research (Takeda context):**
```
Researchers: 30
Hours saved per researcher per week: 6 (from 40% search time → 10%)
FTE hourly rate (loaded): $85/hour
Annual AI cost: $180,000

annual_value = 6 × 52 × $85 × 30 = $795,600
roi_ratio    = $795,600 / $180,000 = 4.4:1
payback      = 12 / 4.4 = 2.7 months
```

**Data sources:** Time tracking, user surveys, workflow instrumentation (before/after task duration).

---

### Category 2: Error Reduced

**What it is:** Quality improvement — fewer mistakes, lower rework cost, better accuracy.

**Formula:**
```
error_value   = (error_rate_before - error_rate_after) × monthly_volume × cost_per_error
annual_value  = error_value × 12
roi_ratio     = annual_value / annual_ai_cost
```

**Example — Clinical Document Classification:**
```
Error rate before AI:    12% (manual classification)
Error rate after AI:      2% (AI-assisted with SHACL validation)
Monthly document volume:  5,000
Cost per misclassification: $250 (rework + compliance risk)
Annual AI cost:           $60,000

error_value  = (0.12 - 0.02) × 5,000 × $250 = $125,000/month
annual_value = $125,000 × 12 = $1,500,000
roi_ratio    = $1,500,000 / $60,000 = 25:1
```

**Data sources:** Error logs, QA system, compliance audit trails, helpdesk tickets.

---

### Category 3: Revenue Enabled

**What it is:** Revenue that AI made possible — faster deals, better targeting, upsell identification.

**Formula:**
```
influenced_revenue = deals_per_month × avg_deal_value × ai_influence_rate
annual_value       = influenced_revenue × 12
roi_ratio          = annual_value / annual_ai_cost
```

**Example — Market Access Intelligence:**
```
HTA submissions per month:  4
Avg submission value:       $2,000,000 (drug approval lifecycle value)
AI influence rate:          8% (faster submission = faster approval)
Annual AI cost:             $120,000

annual_value = 4 × $2,000,000 × 0.08 × 12 = $7,680,000
roi_ratio    = $7,680,000 / $120,000 = 64:1
```

**Data sources:** CRM pipeline, deal velocity metrics, win/loss analysis.

---

### Category 4: Risk Avoided

**What it is:** Compliance failures prevented, hallucinations caught, security incidents avoided.

**Formula:**
```
risk_value   = incident_probability × avg_incident_cost × incidents_prevented_rate
annual_value = risk_value × 12
roi_ratio    = annual_value / annual_ai_cost
```

**Example — AI Hallucination Prevention (SHACL validation):**
```
Monthly AI queries:             500
Hallucination rate without guard: 8%
Hallucination rate with SHACL:    0.4% (95% reduction)
Cost per hallucination incident:  $15,000 (incorrect clinical decision, rework)
Annual AI cost for guardrails:    $30,000

prevented_per_month = 500 × (0.08 - 0.004) = 38 incidents/month
risk_value_month    = 38 × $15,000 = $570,000
annual_value        = $570,000 × 12 = $6,840,000
roi_ratio           = $6,840,000 / $30,000 = 228:1
```

**Data sources:** Incident management system, compliance audit, SHACL validation logs.

---

## The 3-Tier Value Stack

Outcomes stack into three tiers. Most teams only measure Tier 1. The real ROI story is in Tier 3.

```
┌─────────────────────────────────────────────────────────────┐
│  TIER 3 — STRATEGIC VALUE                                   │
│  Competitive advantage. New capabilities. Market position.  │
│  "AI enables us to launch a product we couldn't build       │
│   without it." Hard to measure. Highest premium.           │
│  Metrics: new revenue streams, market share, innovation     │
│           velocity, talent attraction, NPS from AI features │
├─────────────────────────────────────────────────────────────┤
│  TIER 2 — FUNCTIONAL VALUE                                  │
│  Quality improvements. Capability expansion. Better outputs.│
│  "AI makes our existing product materially better."         │
│  Metrics: accuracy improvement, NPS delta, feature          │
│           adoption rate, retention improvement              │
├─────────────────────────────────────────────────────────────┤
│  TIER 1 — OPERATIONAL VALUE                                 │
│  Efficiency. Time saved. Cost reduced. Errors avoided.      │
│  "AI makes our team faster and cheaper."                    │
│  Metrics: hours saved, cost per task, error rate,           │
│           throughput increase                               │
└─────────────────────────────────────────────────────────────┘
```

**How to climb the stack over time:**
- Month 1-3: Prove Tier 1 (easiest, fastest, finance trusts it)
- Month 4-9: Add Tier 2 metrics (requires product instrumentation)
- Month 10+: Build Tier 3 narrative (requires business context + leadership buy-in)

---

## Token Efficiency Score

**Formula:**
```
TES = (Business Value Produced $) / (Tokens Consumed × Cost per 1K tokens / 1000)
    = Business Value / Total AI Cost
```

**Grading scale:**

| TES | Grade | Meaning | Action |
|---|---|---|---|
| > 10.0 | A+ | Exceptional — protect and scale | Invest more |
| 5.0 – 10.0 | A | Strong ROI | Scale carefully |
| 2.0 – 5.0 | B | Acceptable | Optimise prompts/model tier |
| 0.5 – 2.0 | C | Marginal | Redesign or rethink use case |
| < 0.5 | F | Destroying value | Kill or fundamentally rebuild |

---

## Outcome Per Token by Use Case

Benchmarks across 8 common enterprise AI use cases:

```
┌──────────────────────┬──────────────┬────────────────┬───────────┬───────┐
│ Use Case             │ Avg Tokens   │ Outcome Value  │ OPT Ratio │ Grade │
│                      │ per Task     │ per Task ($)   │           │       │
├──────────────────────┼──────────────┼────────────────┼───────────┼───────┤
│ Document Summary     │    2,500     │     $8.50      │  3.4      │  B+   │
│ Code Review          │    4,000     │    $25.00      │  6.3      │  A    │
│ Customer Support     │    1,200     │    $18.00      │ 15.0      │  A+   │
│ Research Synthesis   │   18,000     │   $120.00      │  6.7      │  A    │
│ Data Extraction      │    3,500     │    $12.00      │  3.4      │  B+   │
│ Report Generation    │    8,000     │    $45.00      │  5.6      │  A    │
│ Anomaly Detection    │    2,000     │    $95.00      │ 47.5      │  A+   │
│ Compliance Checking  │    5,500     │   $200.00      │ 36.4      │  A+   │
└──────────────────────┴──────────────┴────────────────┴───────────┴───────┘
Note: Outcome values are estimates based on FTE time + error cost benchmarks.
Calibrate to your organisation's actual hourly rates and error costs.
```

**Key insight:** Anomaly detection and compliance checking have the highest OPT because the avoided cost (incident, audit failure) is very high. These are where AI ROI is easiest to defend to finance.

---

## Board-Ready ROI Narrative Templates

### Template 1: Quarterly AI ROI Summary (CFO/Board Deck)

```
AI Investment Q[X] 20[XX]:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total AI Spend:        $[X]
Active Use Cases:      [N] across [M] teams
Total Value Created:   $[Y]
Net Benefit:           $[Y - X]
Blended ROI:           [Y/X]:1

Top Performing Use Case:
  [Use case name] — $[value] value / $[cost] cost = [ratio]:1 ROI
  Key metric: [e.g., "847 researcher sessions at 6 hrs saved each"]

Lowest Performing Use Case:
  [Use case name] — $[value] value / $[cost] cost = [ratio]:1 ROI
  Action: [kill / redesign / optimise model tier]

Next Quarter Target:
  Improve blended token efficiency by [X]% by [specific action]
  Expected impact: $[savings] cost reduction or $[value] additional value
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Template 2: Use-Case ROI Case (Business Sponsor)

```
AI Use Case: [Name]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Problem Solved:    [1 sentence — what humans were doing manually]
AI Solution:       [1 sentence — what AI now does]

Investment:        $[monthly cost] / month ($[annual] / year)
Value Created:
  Time saved:      [N] hours/week × [rate] × [team size] = $[annual]
  Errors reduced:  [X]% → [Y]% error rate × [cost/error] = $[annual]
  Risk avoided:    [N] incidents/month prevented × $[cost] = $[annual]
  Total value:     $[sum] / year

ROI Ratio:         [value/cost]:1
Payback Period:    [months] months
Token Efficiency:  [TES score] ([grade])

Evidence:
  Before metric:   [baseline measurement]
  After metric:    [current measurement]
  Delta:           [improvement]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Template 3: AI Investment Justification (New Use Case)

```
Proposed AI Use Case: [Name]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Current State:     [What happens today without AI — time, cost, quality]
Proposed Change:   [What AI will do — be specific]

Projected Cost:    $[monthly] based on [N tokens × model × volume estimate]
Projected Value:
  Primary driver:  [time saved / error reduced / revenue / risk]
  Calculation:     [show the formula with your numbers]
  Annual value:    $[X]

Projected ROI:     [X]:1 (conservative) / [Y]:1 (optimistic)
Break-even:        Month [N]

Proof Plan:
  Week 1-4:  Pilot with [N] users / [M] transactions
  Success gate: cost-per-task < $[X] AND outcome rate > [Y]%
  Go/no-go: Month 2 based on pilot metrics
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Template 4: AI Cost Optimisation Result

```
Optimisation: [What was changed]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
What we changed:   [e.g., "Moved summarisation from Claude Sonnet to Haiku"]
Why:               [e.g., "Quality benchmarks showed no difference for this task"]

Before:  $[X] / month | [N] tokens / task | [quality score]
After:   $[Y] / month | [M] tokens / task | [quality score]

Cost saving:       $[X-Y] / month ($[annual] / year)
Quality delta:     [maintained / improved / acceptable degradation]
Token efficiency:  [before TES] → [after TES]

No ROI degradation: [confirm outcome metrics unchanged]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Finance + Engineering Alignment

### The Translation Table

| What Engineers Track | What Finance Needs | How to Bridge |
|---|---|---|
| Tokens per request | Cost per business transaction | tokens × price / transactions |
| p95 latency | SLA cost of failures | latency SLA breach rate × business impact |
| Model version | Unit economics stability | cost-per-task trend over model versions |
| Retry rate | Waste ratio | failed retries / total calls × cost |
| Context window usage | Efficiency opportunity | avg context fill % → prompt optimisation |
| Tool call count | Agentic cost multiplier | calls per query × cost per call |

### The 3 Questions Every CFO Asks

**Q1: "Is our AI spend going up or down per unit of output?"**
Answer with: cost-per-task trend chart (monthly, rolling 3-month average)

**Q2: "Which use cases are worth it and which aren't?"**
Answer with: OPT ratio table ranked from highest to lowest ROI

**Q3: "What would happen if we cut AI spend by 20%?"**
Answer with: scenario analysis — which use cases you'd cut, what value would be lost

### The Kill / Keep / Scale Decision Framework

```
Token Efficiency Score ≥ 2.0 AND ROI ratio ≥ 3:1  →  SCALE
Token Efficiency Score 0.5–2.0 OR ROI ratio 1–3:1 →  OPTIMISE (90 days)
Token Efficiency Score < 0.5 OR ROI ratio < 1:1   →  KILL or REBUILD
```

Exception: strategic use cases (Tier 3 value) may justify negative short-term ROI if the capability is competitively essential — but this must be a deliberate leadership decision, not an accident.

---

## Implementation Checklist

- [ ] Define outcome categories for your top 3 AI use cases (time / error / revenue / risk)
- [ ] Instrument measurement for each outcome (source system identified)
- [ ] Calculate baseline OPT for each use case
- [ ] Build quarterly ROI summary using Template 1
- [ ] Schedule monthly Finance + Engineering alignment review
- [ ] Set kill/keep/scale criteria and review cadence

→ Next: [COST_HYGIENE.md](COST_HYGIENE.md)
