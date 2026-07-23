# TOKEN_ATTRIBUTION.md
## Pillar 1: See What Your AI Tokens Are Actually Returning

> "A single GPU-backed agentic workflow can burn through $10,000 a month before anyone notices." — FinOps 2026

---

## Why Attribution Fails Today

Most teams have three attribution gaps:

**Gap 1 — No Tags**
API calls hit the model endpoint with no metadata. The bill shows one number: total tokens consumed. No team, no feature, no use case attached.

**Gap 2 — Wrong Granularity**
Teams tag at the application level ("our-ai-app") but not at the feature or task level. You know the app costs $50K/month but not which of its 8 features consumes 80% of that.

**Gap 3 — No Outcome Linkage**
Even teams with good tagging track tokens consumed, not outcomes produced. Token consumption is an input metric. Without linking it to an output, it tells you nothing about value.

**The Agentic Amplifier**
A single user query to a research agent triggers:
```
User query (1 call)
  → Classification node       (~500 tokens)
  → Research Brief generation (~2,000 tokens)
  → Tool call 1: web search   (~1,500 tokens)
  → Tool call 2: doc retrieval (~3,000 tokens)
  → Tool call 3: PubMed       (~2,500 tokens)
  → Synthesis node            (~4,000 tokens)
  → Final report generation   (~3,000 tokens)
                              ─────────────
  TOTAL                       ~16,500 tokens
```
Standard API-level attribution captures 1 call. It misses the 7 internal steps. You see $0.02 in billing when the real cost is $0.50.

---

## The Token Attribution Taxonomy

### 5-Dimension Core Tag Schema

```
┌─────────────────────────────────────────────────────────────┐
│                   TAG HIERARCHY                             │
│                                                             │
│  team          ──► engineering / data-science / product    │
│    │                                                        │
│    └── feature ──► search / summarisation / classification │
│          │                                                  │
│          └── use-case ──► clinical-query / doc-processing  │
│                │                                           │
│                └── model ──► claude-sonnet / llama3-70b    │
│                      │                                     │
│                      └── environment ──► prod / staging    │
└─────────────────────────────────────────────────────────────┘
```

### Extended Tags (add as maturity grows)

| Tag | Values | Why |
|---|---|---|
| `tenant` | customer-id | Multi-tenant: who triggered the cost |
| `request-type` | query / batch / async | Latency vs throughput workloads priced differently |
| `agent-step` | classifier / retriever / generator | Attribution within agentic loop |
| `quality-signal` | success / failure / partial | Link cost to outcome quality |
| `cost-centre` | CC-1234 | Finance chargeback |
| `owner-email` | user@company.com | Accountability |
| `data-classification` | internal / confidential / restricted | Compliance |

---

## Tag Payloads by Provider

### AWS Bedrock
```python
import boto3

bedrock = boto3.client("bedrock-runtime", region_name="us-west-2")

response = bedrock.invoke_model(
    modelId="anthropic.claude-sonnet-4-5-20250929-v1:0",
    body=json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": query}]
    }),
    # Attribution tags via AWS resource tags on the request
    # Use CloudWatch dimensions for cost attribution:
)

# Tag Bedrock usage via CloudWatch custom metrics:
cloudwatch.put_metric_data(
    Namespace="AICost/Attribution",
    MetricData=[{
        "MetricName": "TokensConsumed",
        "Dimensions": [
            {"Name": "team",        "Value": "data-science"},
            {"Name": "feature",     "Value": "clinical-search"},
            {"Name": "use-case",    "Value": "biomedical-query"},
            {"Name": "model",       "Value": "claude-sonnet-4-5"},
            {"Name": "environment", "Value": "prod"},
            {"Name": "quality",     "Value": "success"},
        ],
        "Value": response["usage"]["input_tokens"] + response["usage"]["output_tokens"],
        "Unit": "Count"
    }]
)
```

### OpenAI / Azure OpenAI
```python
from openai import OpenAI

client = OpenAI()
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": query}],
    # Use response metadata + your own tagging:
    extra_headers={
        "X-Team": "data-science",
        "X-Feature": "document-processing",
        "X-Use-Case": "regulatory-extraction",
    }
)
# Log with tags:
log_attribution(
    team="data-science",
    feature="document-processing",
    use_case="regulatory-extraction",
    model="gpt-4o",
    input_tokens=response.usage.prompt_tokens,
    output_tokens=response.usage.completion_tokens,
    quality="success"
)
```

### LangChain / LangGraph Callback (Agent Loop Attribution)
```python
from langchain.callbacks.base import BaseCallbackHandler

class CostAttributionCallback(BaseCallbackHandler):
    def __init__(self, team: str, feature: str, use_case: str):
        self.team = team
        self.feature = feature
        self.use_case = use_case
        self.step_costs = []

    def on_llm_end(self, response, **kwargs):
        usage = response.llm_output.get("token_usage", {})
        step_cost = {
            "team":         self.team,
            "feature":      self.feature,
            "use_case":     self.use_case,
            "agent_step":   kwargs.get("name", "unknown"),
            "input_tokens": usage.get("prompt_tokens", 0),
            "output_tokens":usage.get("completion_tokens", 0),
            "timestamp":    time.time(),
        }
        self.step_costs.append(step_cost)
        emit_to_cloudwatch(step_cost)  # or Langfuse / MLflow

# Usage:
callback = CostAttributionCallback(
    team="data-science",
    feature="research-agent",
    use_case="biomedical-synthesis"
)
result = agent.run(query, callbacks=[callback])
print(f"Total steps: {len(callback.step_costs)}")
print(f"Total tokens: {sum(s['input_tokens']+s['output_tokens'] for s in callback.step_costs)}")
```

---

## Unit Economics KPIs

### The 8 Metrics to Track

**1. Cost per 1K Tokens (input vs output split)**
```
cost_per_1k_input  = (monthly_input_tokens  / 1000) × input_price_per_1k
cost_per_1k_output = (monthly_output_tokens / 1000) × output_price_per_1k
```
Why split matters: output tokens cost 3-15x more than input tokens on most models.

**2. Cost Per Task**
```
cost_per_task = total_monthly_cost / total_tasks_completed
```
Benchmark: document summarisation $0.01-0.05, complex research query $0.20-1.50, agentic workflow $0.50-5.00

**3. Cost Per User (monthly)**
```
cost_per_user = total_monthly_cost / monthly_active_users
```
SaaS benchmark: sustainable if < 20% of revenue per user

**4. Cost Per Agent Loop**
```
cost_per_loop = sum(tokens_per_step × price_per_token for all steps in loop)
```
Critical for agentic systems — a loop with 5 steps at 3K tokens each = 15K total vs naive 3K estimate

**5. Cost Per Successful Outcome**
```
cost_per_success = total_cost / (total_tasks × success_rate)
```
If success rate is 80% and cost per task is $0.10, true cost per successful outcome = $0.125

**6. Token Efficiency Ratio**
```
token_efficiency = business_value_produced_usd / total_tokens_consumed
```
Higher = better. Use to compare models and architectures for same use case.

**7. Waste Ratio**
```
waste_ratio = tokens_consumed_on_failed_outcomes / total_tokens_consumed
```
Target: < 15%. Above 30% = your retry logic or prompt quality needs work.

**8. p95 Cost Per Request**
```
Sort all request costs → take 95th percentile value
```
Prevents expensive outliers (runaway agent loops) from being hidden in averages.

---

## Attribution at Agent Loop Level — Before vs After

**Before (API-level only):**
```
Billing shows: 1 request, 3,200 tokens, $0.048
Reality: 8 internal LLM calls, 28,400 tokens, $0.426
Error: 88% of cost invisible
```

**After (loop-level attribution):**
```
Step 1 — Classification:     500 tokens  | $0.0075 | team:ds | feature:research-agent | step:classifier
Step 2 — Research Brief:   2,100 tokens  | $0.0315 | team:ds | feature:research-agent | step:brief-gen
Step 3 — PubMed Retrieval: 4,200 tokens  | $0.0630 | team:ds | feature:research-agent | step:tool-pubmed
Step 4 — Doc Retrieval:    3,800 tokens  | $0.0570 | team:ds | feature:research-agent | step:tool-docs
Step 5 — HTA Tool:         3,200 tokens  | $0.0480 | team:ds | feature:research-agent | step:tool-hta
Step 6 — Synthesis:        5,400 tokens  | $0.0810 | team:ds | feature:research-agent | step:synthesiser
Step 7 — Report Gen:       4,200 tokens  | $0.0630 | team:ds | feature:research-agent | step:report-gen
Step 8 — Citation Check:   5,000 tokens  | $0.0750 | team:ds | feature:research-agent | step:citation
                          ─────────────────────────
TOTAL                     28,400 tokens  | $0.4260 | use-case:biomedical-synthesis
```
Now you know: Step 3 + Step 8 together = 32% of cost. Can they be optimised? Can Step 1 route simpler queries to a cheaper model?

---

## Dashboard Template

### 5 Views — Cadence and Audience

| View | Audience | Cadence | Key Metrics |
|---|---|---|---|
| By Team | Engineering leads | Daily | Cost/day, cost/task, waste ratio |
| By Feature | Product managers | Weekly | Cost per feature, ROI per feature |
| By Model | Platform / FinOps | Weekly | Cost by model tier, model efficiency |
| By Use Case | Business sponsors | Monthly | Outcome per token, ROI ratio |
| Trend | Finance / Leadership | Monthly | MoM spend, efficiency trend, projection |

### Alert Thresholds

```
DAILY BUDGET BURN
  Green:  burn_rate × 30 ≤ monthly_budget × 0.90
  Yellow: burn_rate × 30 ≤ monthly_budget × 1.10
  Red:    burn_rate × 30 >  monthly_budget × 1.10

COST PER TASK REGRESSION
  Green:  current_cost_per_task ≤ baseline × 1.10
  Yellow: current_cost_per_task ≤ baseline × 1.25
  Red:    current_cost_per_task >  baseline × 1.25   ← page on-call

WASTE RATIO SPIKE
  Green:  waste_ratio ≤ 0.15
  Yellow: waste_ratio ≤ 0.30
  Red:    waste_ratio >  0.30   ← retry storm or prompt failure
```

---

## Implementation Checklist

- [ ] Define tag taxonomy (team, feature, use-case, model, environment minimum)
- [ ] Enforce tags at deployment time (block deploy if required tags missing)
- [ ] Instrument agent callbacks for loop-level attribution
- [ ] Emit tagged metrics to CloudWatch / Azure Monitor / GCP Monitoring
- [ ] Set up 8 unit economics KPI dashboards
- [ ] Configure 3 alert thresholds (budget burn, cost regression, waste spike)
- [ ] Run weekly attribution review with engineering team
- [ ] Run monthly attribution review with finance team

→ Next: [OUTCOME_PER_TOKEN.md](OUTCOME_PER_TOKEN.md)
