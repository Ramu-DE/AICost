# COST_HYGIENE.md
## Pillar 3: Fix the Foundation Before AI Spend Exposes It

> "GPU spend is now the #1 FinOps concern for AI-first orgs, surpassing general cloud costs for the first time. The problem isn't the size of the bill — it's that nobody knows which team owns which slice of it." — FinOps Foundation 2026

---

## Why Poor Hygiene Makes ROI Measurement Impossible

Bad hygiene isn't just waste — it's **measurement blindness**. You cannot prove ROI from costs you can't attribute.

**The 3 hygiene failures:**

**Failure 1 — Untagged Resources**
40% of enterprise AI spend is unattributable in organisations with immature tagging.
Impact: Cannot link cost to team, feature, or outcome. ROI calculation is guesswork.

**Failure 2 — Unallocated Costs**
Shared model endpoints, shared vector databases, shared embedding pipelines — costs pooled with no allocation logic.
Impact: Teams that optimise get no credit. Teams that overspend face no accountability.

**Failure 3 — Wrong Commitment Tier**
Paying on-demand rates for predictable baseline workloads. Or paying for reserved capacity that runs at 20% utilisation.
Impact: 30-40% of AI spend wasted on the wrong pricing tier.

**The compounding effect:**
Bad hygiene today → impossible ROI proof in 90 days → finance cuts AI budget → you lose the capability before it could prove its value.

---

## The Mandatory Tag Schema

### 8 Required Tags (enforce at deploy time)

| Tag Key | Required Values | Enforcement |
|---|---|---|
| `ai:team` | engineering / data-science / product / clinical / medical-affairs | Block deploy if missing |
| `ai:product` | platform / search / summarisation / agent / pipeline | Block deploy if missing |
| `ai:use-case` | free text, max 64 chars | Alert if missing |
| `ai:environment` | prod / staging / dev / experiment | Block deploy if missing |
| `ai:model-tier` | frontier / standard / economy / fine-tuned | Alert if missing |
| `ai:cost-centre` | CC-[4 digit code] | Block deploy if missing |
| `ai:owner` | email address | Alert if missing |
| `ai:data-class` | public / internal / confidential / restricted | Block deploy if missing |

### Tag Validation Rules

```python
VALID_TEAMS = {"engineering", "data-science", "product", "clinical", "medical-affairs"}
VALID_ENVS  = {"prod", "staging", "dev", "experiment"}
VALID_TIERS = {"frontier", "standard", "economy", "fine-tuned"}
VALID_DATA  = {"public", "internal", "confidential", "restricted"}

def validate_tags(tags: dict) -> tuple[bool, list[str]]:
    errors = []
    required = ["ai:team", "ai:product", "ai:environment",
                "ai:cost-centre", "ai:data-class"]
    for tag in required:
        if tag not in tags or not tags[tag]:
            errors.append(f"Missing required tag: {tag}")

    if tags.get("ai:team") not in VALID_TEAMS:
        errors.append(f"Invalid ai:team: {tags.get('ai:team')}")
    if tags.get("ai:environment") not in VALID_ENVS:
        errors.append(f"Invalid ai:environment: {tags.get('ai:environment')}")
    if tags.get("ai:data-class") not in VALID_DATA:
        errors.append(f"Invalid ai:data-class: {tags.get('ai:data-class')}")

    return len(errors) == 0, errors
```

### Provider-Specific Tag Implementation

**AWS Bedrock:**
```bash
# Tag Lambda functions calling Bedrock
aws lambda tag-resource \
  --resource arn:aws:lambda:us-west-2:123456:function:research-agent \
  --tags '{"ai:team":"data-science","ai:product":"research-agent",
           "ai:use-case":"biomedical-synthesis","ai:environment":"prod",
           "ai:cost-centre":"CC-1042","ai:data-class":"confidential"}'

# Tag via CloudFormation / CDK:
Tags:
  - Key: "ai:team"        Value: "data-science"
  - Key: "ai:product"     Value: "research-agent"
  - Key: "ai:environment" Value: "prod"
  - Key: "ai:cost-centre" Value: "CC-1042"
```

**Azure OpenAI:**
```bash
az resource tag \
  --ids /subscriptions/{sub}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account} \
  --tags "ai-team=data-science" "ai-product=research-agent" \
         "ai-environment=prod" "ai-cost-centre=CC-1042"
```

**GCP Vertex AI (labels):**
```yaml
# In deployment config
labels:
  ai-team: "data-science"
  ai-product: "research-agent"
  ai-environment: "prod"
  ai-cost-centre: "cc-1042"
```

---

## Cost Allocation Models

### Showback vs Chargeback

| | Showback | Chargeback |
|---|---|---|
| What it is | Show teams their costs, no financial transfer | Actually bill teams from a central AI budget |
| When to use | Early maturity, building culture | Mature org, accountability needed |
| Pros | Low friction, educational | Real accountability, optimisation incentive |
| Cons | No teeth — teams ignore it | Political friction, needs finance buy-in |
| Org fit | < 50 engineers on AI | > 50 engineers or multiple business units |

### Allocation Models by Maturity

**Level 1 — Direct Allocation (simplest)**
```
Each team has its own API keys / endpoints.
Cost attribution = 100% direct from billing report.
Works when: teams have separate workloads with no sharing.
Doesn't work when: shared platform or shared model endpoints.
```

**Level 2 — Proportional Allocation**
```
Shared cost pool split by token consumption proportion.
Formula: team_cost = (team_tokens / total_tokens) × shared_pool_cost

Example:
  Shared Bedrock endpoint cost: $10,000/month
  Team A consumed: 4.2M tokens (42%)  → allocated $4,200
  Team B consumed: 3.8M tokens (38%)  → allocated $3,800
  Team C consumed: 2.0M tokens (20%)  → allocated $2,000
```

**Level 3 — Activity-Based Allocation (most accurate)**
```
Cost split by outcome units produced, not tokens consumed.
Formula: team_cost = (team_outcomes / total_outcomes) × shared_pool_cost

Example:
  Shared RAG pipeline cost: $8,000/month
  Clinical team: 420 successful queries → $3,360 (42%)
  Medical affairs: 380 queries → $3,040 (38%)
  Regulatory: 200 queries → $1,600 (20%)

Why it's better: teams that produce more outcomes pay proportionally,
not teams that consume more tokens (which may indicate inefficiency).
```

### Decision Matrix: Which Allocation Model?

```
Org size < 20 engineers on AI?
  YES → Direct Allocation (simple, no overhead)

Shared platform serving multiple teams?
  YES, teams have clear outcome metrics → Activity-Based
  YES, outcome metrics unclear → Proportional

Finance requires chargeback?
  YES → Proportional or Activity-Based with finance sign-off
  NO  → Showback to start
```

---

## Commitment Strategy

### The 3-Tier Ladder

```
TIER 1 — ON DEMAND
  Pay as you go. No commitment. Full flexibility.
  Use for: experiments, dev/test, unpredictable workloads
  Cost: 100% of list price
  Risk: overpaying on predictable baseline workloads

TIER 2 — PROVISIONED THROUGHPUT
  Commit to minimum throughput for 1 or 6 months.
  Use for: production workloads with predictable baseline volume
  Cost: 30-60% cheaper than on-demand at utilisation > 60%
  Risk: paying for reserved capacity at low utilisation

TIER 3 — RESERVED / COMMITTED USE
  1-3 year commitment. Deepest discounts.
  Use for: stable production workloads only
  Cost: 40-72% cheaper than on-demand
  Risk: locked in if workload changes significantly
```

### AWS Bedrock Provisioned Throughput — Break-Even

```
On-demand price (Claude Sonnet 4.5):  $0.003/1K input, $0.015/1K output
Provisioned Throughput (1-month):     ~40% discount at sufficient volume

Break-even formula:
  monthly_token_volume × on_demand_rate × 0.60 = provisioned_cost
  Break-even utilisation = provisioned_cost / (max_throughput × on_demand_rate)

Rule: Only provision if your measured utilisation exceeds 60% of the provisioned capacity.
Below 60%: on-demand is cheaper when you factor in idle capacity cost.
```

### Azure OpenAI PTU — Break-Even Calculator

```
PTU (Provisioned Throughput Unit) cost: ~$2/hour per PTU
Each PTU serves approximately 1,000 tokens/minute at peak

If your workload averages 800 tokens/minute:
  PTU utilisation = 800/1000 = 80% → PTU is likely cheaper
  Monthly PTU cost = 1 PTU × $2 × 24h × 30d = $1,440
  Equivalent on-demand: 800 tok/min × 60min × 24h × 30d = 34.6M tokens
  At $0.01/1K tokens = $346 on-demand

In this case: on-demand is cheaper at 800 tok/min.
PTU pays off at sustained >2,000 tokens/minute sustained load.
```

### The Golden Rule

> **Only commit what you can prove runs at >60% utilisation consistently over the past 30 days.**

Anything below 60% utilisation: on-demand is cheaper. Anything above: start with a 1-month provisioned commitment before moving to longer terms.

---

## Anomaly Detection and Alerting

### 5 Patterns to Monitor

**Pattern 1 — Cost Spike**
```
Trigger: daily_cost > (30d_avg × 2.0)
Meaning: runaway agent loop, batch job gone wrong, or traffic spike
Action:  page on-call immediately — check for infinite loops or abuse
```

**Pattern 2 — Waste Spike**
```
Trigger: waste_ratio > 0.30 (30% of tokens on failed outcomes)
Meaning: prompt regression, tool failure causing retries, model degradation
Action:  alert engineering — check recent prompt/model changes
```

**Pattern 3 — Model Tier Drift**
```
Trigger: frontier_model_pct > (baseline + 15%)
Meaning: code change routed cheap tasks to expensive model
Action:  alert team lead — review model routing logic
```

**Pattern 4 — Unused Reservation**
```
Trigger: reserved_capacity_utilisation < 0.40 for 7 consecutive days
Meaning: workload changed but commitment wasn't adjusted
Action:  alert FinOps — consider releasing reservation at next renewal
```

**Pattern 5 — Budget Burn Rate**
```
Trigger: projected_monthly_spend > monthly_budget × 1.10
Meaning: on track to overshoot budget by >10%
Action:  alert product and engineering — activate cost controls
```

### Alert Configuration (AWS CloudWatch example)

```python
import boto3

cw = boto3.client("cloudwatch", region_name="us-west-2")

# Daily cost spike alert
cw.put_metric_alarm(
    AlarmName="AI-DailyCostSpike",
    MetricName="DailyAICost",
    Namespace="AICost/Attribution",
    Statistic="Sum",
    Period=86400,           # 1 day
    EvaluationPeriods=1,
    Threshold=500,          # $500/day trigger
    ComparisonOperator="GreaterThanThreshold",
    AlarmActions=["arn:aws:sns:us-west-2:123456:ai-cost-alerts"],
    TreatMissingData="notBreaching"
)

# Waste ratio alert
cw.put_metric_alarm(
    AlarmName="AI-WasteRatioHigh",
    MetricName="WasteRatio",
    Namespace="AICost/Attribution",
    Statistic="Average",
    Period=3600,            # 1 hour
    EvaluationPeriods=3,
    Threshold=0.30,
    ComparisonOperator="GreaterThanThreshold",
    AlarmActions=["arn:aws:sns:us-west-2:123456:ai-cost-alerts"],
)
```

---

## The Cost Hygiene Maturity Model

### Self-Assessment

**Level 1 — Visible** ✓ if all are true:
- [ ] You can see total AI spend by month
- [ ] You know which AWS accounts / subscriptions generate AI costs
- [ ] Billing data is accessible to the team

**Level 2 — Allocated** ✓ if all are true:
- [ ] Every AI resource has mandatory tags applied
- [ ] Tag compliance > 95% (verified monthly)
- [ ] Cost allocation report runs automatically weekly

**Level 3 — Attributed** ✓ if all are true:
- [ ] Every dollar is linked to a specific use case
- [ ] Cost-per-task is tracked for each use case
- [ ] Unit economics reviewed monthly with engineering

**Level 4 — Outcome-Linked** ✓ if all are true:
- [ ] OPT ratio calculated for each use case
- [ ] ROI narrative exists for board/CFO review
- [ ] Kill/keep/scale decisions made with data

**Level 5 — Predictive** ✓ if all are true:
- [ ] Cost forecast generated before each new deployment
- [ ] Shift-left cost gates in CI/CD pipeline
- [ ] Budget commitments sized from usage analytics

---

## Implementation Checklist

- [ ] Define and document mandatory tag schema (8 tags minimum)
- [ ] Enforce tags at deploy time (CI/CD gate — block if missing)
- [ ] Choose allocation model (direct / proportional / activity-based)
- [ ] Choose showback vs chargeback based on org maturity
- [ ] Audit current commitments — identify under-utilised reservations
- [ ] Set up 5 anomaly detection alerts
- [ ] Run monthly commitment strategy review
- [ ] Self-assess maturity level quarterly and target next level

→ Next: [SHIFT_LEFT.md](SHIFT_LEFT.md)
