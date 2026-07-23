# SHIFT_LEFT.md
## Pillar 4: Prove ROI Before the Bill Arrives

> "Instead of waiting for monthly cloud bills to assess expenses, shift-left FinOps integrates cost estimation, tagging enforcement, and budget constraints directly into infrastructure provisioning." — Firefly.ai 2026

---

## The Principle

Traditional FinOps finds cost problems **after** the bill arrives — month end, post-mortem, too late to recover.

Shift-left FinOps finds cost problems **before** spend is sunk:

```
TRADITIONAL:  Code → Deploy → Scale → Bill arrives → Discover problem → Too late
SHIFT-LEFT:   Design → PR → Deploy → Canary → Scale → Bill confirms what you already knew
                ↑         ↑         ↑          ↑
              Cost      Cost       Cost       Cost
              estimate  gate       contract   monitoring
              (Gate 1)  (Gate 2)   (Gate 3)   (Gate 4)
```

**The cost of late discovery:**
A team deploys an agentic research feature. No cost gate. After 30 days the bill shows $85K — 5x the estimate. The culprit: a prompt change 3 weeks ago doubled context window usage. By the time anyone noticed, $70K was already sunk with no ROI to show.

Shift-left would have caught this at the PR gate in week 1.

---

## Gate 1 — Design Gate (Pre-Code)

Answer these 10 questions before writing a line of code.

### The AI Feature Cost Design Checklist

```
□ 1. What is the target cost per task? ($______)
      If you don't have a number, you don't have a design.

□ 2. Which model tier is justified?
      Economy (Haiku/Nova Micro): routine classification, extraction
      Standard (Sonnet/Nova Lite): synthesis, moderate reasoning
      Frontier (Opus/Nova Pro): complex multi-step reasoning only

□ 3. What is the estimated token budget per request?
      System prompt:      _____ tokens (fixed)
      Context/RAG chunks: _____ tokens (variable)
      User input:         _____ tokens (estimated p95)
      Output:             _____ tokens (estimated p95)
      TOTAL:              _____ tokens per request

□ 4. If this is agentic: what is the max loop iterations? (______)
      Token budget = max_iterations × avg_tokens_per_step × steps_per_iteration

□ 5. What is the expected monthly volume? (______ requests/month)

□ 6. Estimated monthly cost:
      = (total_tokens_per_request / 1000) × price_per_1k × monthly_volume
      = $______/month

□ 7. What is the target outcome rate? (______%)
      Cost per SUCCESSFUL outcome = monthly_cost / (volume × success_rate)
      = $______

□ 8. What is the business value per successful outcome? ($______)
      OPT ratio = value / cost_per_outcome = ______:1
      Is this ratio ≥ 2.0? YES / NO

□ 9. What is the rollback plan if cost exceeds 125% of estimate?
      [describe]

□ 10. Is there a cheaper model that passes quality benchmarks for this task?
       Have you tested? YES / NO
```

### Model Tier Decision Tree

```
Is this task purely classification / extraction / routing?
  YES → Economy tier (Haiku, Nova Micro, Llama3-8B)
        Estimated cost: $0.001-0.005/task

Does this task require synthesis, summarisation, moderate reasoning?
  YES → Standard tier (Sonnet, Nova Lite, Llama3-70B)
        Estimated cost: $0.01-0.05/task

Does this task require complex multi-step reasoning, long context, or
high-stakes output where quality errors are expensive?
  YES → Frontier tier (Opus, Nova Pro, Claude Sonnet 4.5)
        Estimated cost: $0.05-0.50/task

Is this a real-time user-facing response where latency matters most?
  YES → Prioritise fastest model in justified tier, not cheapest
```

---

## Gate 2 — PR Gate (At Code Review)

Add an automated cost estimation check to every PR that touches AI code.

### GitHub Actions Step

```yaml
# .github/workflows/ai-cost-check.yml
name: AI Cost Gate

on:
  pull_request:
    paths:
      - 'src/**/*.py'
      - 'prompts/**'
      - 'agents/**'

jobs:
  cost-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 2  # need base commit for diff

      - name: Run AI Cost Estimator
        run: |
          pip install tiktoken
          python scripts/estimate_cost_impact.py \
            --base-commit ${{ github.event.pull_request.base.sha }} \
            --head-commit ${{ github.sha }} \
            --threshold 0.20 \
            --output github-comment

      - name: Post Cost Impact Comment
        uses: actions/github-script@v7
        with:
          script: |
            const fs = require('fs');
            const comment = fs.readFileSync('cost-impact-comment.md', 'utf8');
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: comment
            });
```

### Cost Estimator Script

```python
# scripts/estimate_cost_impact.py
import ast, re, sys, json
from pathlib import Path

PRICE_PER_1K = {
    "claude-sonnet-4-5":  {"input": 0.003,  "output": 0.015},
    "claude-haiku-4-5":   {"input": 0.00025,"output": 0.00125},
    "claude-opus-4-5":    {"input": 0.015,  "output": 0.075},
    "nova-pro":           {"input": 0.0008, "output": 0.0032},
    "nova-lite":          {"input": 0.00006,"output": 0.00024},
    "gpt-4o":             {"input": 0.0025, "output": 0.010},
    "gpt-4o-mini":        {"input": 0.00015,"output": 0.0006},
    "llama3-70b":         {"input": 0.00099,"output": 0.00099},
}

def estimate_tokens(text: str) -> int:
    """Rough token estimate: ~4 chars per token."""
    return max(1, len(text) // 4)

def find_prompt_changes(diff_text: str) -> list[dict]:
    """Extract prompt template changes from git diff."""
    changes = []
    current_file = None
    for line in diff_text.split('\n'):
        if line.startswith('+++ b/'):
            current_file = line[6:]
        if line.startswith('+') and not line.startswith('+++'):
            # Heuristic: lines with common prompt patterns
            if any(kw in line.lower() for kw in
                   ['system_prompt', 'user_prompt', 'messages', 'content', 'template']):
                changes.append({
                    'file': current_file,
                    'line': line[1:],
                    'estimated_tokens': estimate_tokens(line)
                })
    return changes

def generate_comment(changes: list, baseline_cost: float,
                     new_cost: float, threshold: float) -> str:
    delta_pct = ((new_cost - baseline_cost) / max(baseline_cost, 0.001)) * 100
    status = "✅ PASS" if abs(delta_pct) <= threshold * 100 else "⚠️ REVIEW REQUIRED"

    lines = [
        f"## AI Cost Impact Analysis — {status}",
        f"",
        f"| Metric | Baseline | Estimated New | Delta |",
        f"|--------|----------|---------------|-------|",
        f"| Monthly cost (1K req/day) | ${baseline_cost:.2f} | ${new_cost:.2f} | {delta_pct:+.1f}% |",
        f"",
    ]
    if abs(delta_pct) > threshold * 100:
        lines += [
            f"**Cost regression detected: {delta_pct:+.1f}% change exceeds {threshold*100:.0f}% threshold.**",
            f"Tech lead approval required before merge.",
        ]
    if changes:
        lines += ["", "**Prompt changes detected:**"]
        for c in changes[:5]:
            lines.append(f"- `{c['file']}`: ~{c['estimated_tokens']} token change")
    return '\n'.join(lines)

# Run from CI
if __name__ == "__main__":
    import subprocess, argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-commit")
    parser.add_argument("--head-commit")
    parser.add_argument("--threshold", type=float, default=0.20)
    parser.add_argument("--output", default="stdout")
    args = parser.parse_args()

    diff = subprocess.check_output(
        ["git", "diff", args.base_commit, args.head_commit], text=True
    )
    changes = find_prompt_changes(diff)
    token_delta = sum(c['estimated_tokens'] for c in changes)

    baseline_cost = 100.0   # placeholder — replace with real baseline from metrics store
    new_cost = baseline_cost * (1 + token_delta / 10000)
    comment = generate_comment(changes, baseline_cost, new_cost, args.threshold)

    if args.output == "github-comment":
        Path("cost-impact-comment.md").write_text(comment)
    else:
        print(comment)

    # Exit 1 if threshold breached (will fail CI check)
    delta = abs((new_cost - baseline_cost) / max(baseline_cost, 0.001))
    sys.exit(1 if delta > args.threshold else 0)
```

### PR Pass/Fail Criteria

```
Cost regression ≤ 10%:  ✅ Auto-approve cost gate
Cost regression 10-25%: ⚠️  Flag for review — tech lead must acknowledge
Cost regression > 25%:  ❌ Block merge — requires explicit override + justification
Cost improvement:       ✅ Always approve + highlight saving
```

---

## Gate 3 — Deployment Gate (Pre-Prod)

Run a cost load test before promoting to production.

### Deployment Gate Contract (YAML)

```yaml
# deploy-contracts/research-agent.yaml
name: research-agent
version: "1.3.2"

cost_contract:
  # Measured from load test (simulate 1000 requests)
  target_cost_per_task_usd:  0.45
  tolerance_pct:             15        # actual must be within ±15% of target
  max_cost_per_task_usd:     0.55      # hard ceiling — never deploy above this

outcome_contract:
  target_success_rate_pct:   88
  min_success_rate_pct:      80        # hard floor — never deploy below this
  target_token_efficiency:   4.5
  min_token_efficiency:      2.0

load_test:
  request_count:    1000
  concurrency:      10
  sample_queries:   "tests/load/sample_queries.json"
  timeout_seconds:  120

# On contract breach:
on_breach:
  action:       block   # block | warn | notify
  notify:       ["team-lead@company.com", "#ai-deployments"]
  block_reason: "Cost or outcome contract breach — manual override required"
```

### Deployment Gate Runner

```python
# scripts/deployment_gate.py
import json, sys
from pathlib import Path

def run_load_test(contract: dict, queries_path: str) -> dict:
    """Run load test and return actual metrics."""
    # In production: call your actual inference endpoint
    # Here: placeholder that returns measured values
    return {
        "actual_cost_per_task":  0.43,   # from load test
        "actual_success_rate":   91.2,   # %
        "actual_token_efficiency": 5.1,  # TES
        "p95_cost_per_task":     0.68,
        "requests_tested":       1000,
    }

def evaluate_contract(contract: dict, actuals: dict) -> tuple[bool, list[str]]:
    failures = []
    cc = contract["cost_contract"]
    oc = contract["outcome_contract"]

    # Cost check
    target = cc["target_cost_per_task_usd"]
    tolerance = cc["tolerance_pct"] / 100
    actual_cost = actuals["actual_cost_per_task"]

    if actual_cost > cc["max_cost_per_task_usd"]:
        failures.append(
            f"HARD FAIL: Cost ${actual_cost:.3f} exceeds ceiling ${cc['max_cost_per_task_usd']:.3f}"
        )
    elif abs(actual_cost - target) / target > tolerance:
        failures.append(
            f"Cost ${actual_cost:.3f} outside ±{cc['tolerance_pct']}% of target ${target:.3f}"
        )

    # Outcome check
    if actuals["actual_success_rate"] < oc["min_success_rate_pct"]:
        failures.append(
            f"HARD FAIL: Success rate {actuals['actual_success_rate']:.1f}% "
            f"below minimum {oc['min_success_rate_pct']}%"
        )
    if actuals["actual_token_efficiency"] < oc["min_token_efficiency"]:
        failures.append(
            f"Token efficiency {actuals['actual_token_efficiency']:.2f} "
            f"below minimum {oc['min_token_efficiency']:.2f}"
        )

    return len(failures) == 0, failures

if __name__ == "__main__":
    contract_path = sys.argv[1]
    contract = json.loads(Path(contract_path).read_text())
    actuals  = run_load_test(contract, contract["load_test"]["sample_queries"])
    passed, failures = evaluate_contract(contract, actuals)

    print(f"\n{'='*50}")
    print(f"DEPLOYMENT GATE: {'✅ PASS' if passed else '❌ FAIL'}")
    print(f"{'='*50}")
    for k, v in actuals.items():
        print(f"  {k}: {v}")
    if failures:
        print("\nFAILURES:")
        for f in failures:
            print(f"  ✗ {f}")

    sys.exit(0 if passed else 1)
```

---

## Gate 4 — Canary Gate (Post-Deploy, Pre-Scale)

Route 5-10% of traffic to the new version. Monitor for 24 hours before full rollout.

### Canary Metrics to Watch (First 24 Hours)

```
COST METRICS:
  cost_per_task:       ≤ contract target × 1.15
  p95_cost_per_task:   ≤ contract target × 1.50
  daily_burn_rate:     ≤ projected × 1.20

QUALITY METRICS:
  success_rate:        ≥ contract minimum
  token_efficiency:    ≥ contract minimum
  waste_ratio:         ≤ 0.20

AUTOMATIC ROLLBACK TRIGGERS:
  cost_per_task increases > 25% vs baseline  →  ROLLBACK
  success_rate drops > 10% vs baseline       →  ROLLBACK
  waste_ratio spikes > 40%                   →  ROLLBACK
  any hard ceiling breached                  →  IMMEDIATE ROLLBACK
```

### LangGraph Agent Canary with Cost Monitoring

```python
import random, time
from dataclasses import dataclass, field

@dataclass
class CanaryMonitor:
    baseline_cost_per_task: float
    baseline_success_rate:  float
    canary_pct:             float = 0.05  # 5% canary traffic
    rollback_threshold_cost: float = 0.25  # 25% regression triggers rollback

    costs_canary:   list = field(default_factory=list)
    costs_baseline: list = field(default_factory=list)
    outcomes:       list = field(default_factory=list)

    def route_request(self, request_id: str) -> str:
        """Route request to canary or baseline."""
        return "canary" if random.random() < self.canary_pct else "baseline"

    def record_result(self, version: str, cost: float, success: bool):
        if version == "canary":
            self.costs_canary.append(cost)
        else:
            self.costs_baseline.append(cost)
        self.outcomes.append({"version": version, "success": success, "cost": cost})

    def should_rollback(self) -> tuple[bool, str]:
        if len(self.costs_canary) < 50:
            return False, "Insufficient canary sample"

        avg_canary   = sum(self.costs_canary)   / len(self.costs_canary)
        avg_baseline = sum(self.costs_baseline) / len(self.costs_baseline) if self.costs_baseline else self.baseline_cost_per_task

        cost_regression = (avg_canary - avg_baseline) / avg_baseline

        canary_successes = [o for o in self.outcomes if o["version"]=="canary" and o["success"]]
        canary_success_rate = len(canary_successes) / max(1, sum(1 for o in self.outcomes if o["version"]=="canary"))

        if cost_regression > self.rollback_threshold_cost:
            return True, f"Cost regression {cost_regression*100:.1f}% exceeds {self.rollback_threshold_cost*100:.0f}% threshold"
        if canary_success_rate < self.baseline_success_rate * 0.90:
            return True, f"Success rate {canary_success_rate*100:.1f}% dropped >10% from baseline"

        return False, f"Canary healthy: cost regression {cost_regression*100:+.1f}%, success rate {canary_success_rate*100:.1f}%"
```

---

## Outcome Targets as SLOs

### Defining an AI Outcome SLO

```yaml
# slos/research-agent-slo.yaml
name: research-agent-outcome-slo
description: "Research agent must deliver business value above cost threshold"

slos:
  - name: cost-per-task
    description: "Cost per successful research query"
    target:    0.45  # USD
    ceiling:   0.55  # hard limit
    window:    7d

  - name: token-efficiency
    description: "Business value per dollar of AI spend"
    target:    4.5
    floor:     2.0   # hard minimum
    window:    30d

  - name: success-rate
    description: "Queries returning useful, cited output"
    target:    90    # percent
    floor:     80    # hard minimum
    window:    7d

on_slo_breach:
  - alert: "#ai-platform-oncall"
  - create_ticket: true
  - escalate_after: 4h
```

---

## Tooling Reference

### Open Source
| Tool | What it does | Best for |
|---|---|---|
| OpenCost | K8s workload cost attribution | GPU / Kubernetes AI workloads |
| Kubecost | K8s cost + GPU tracking | Milvus, vLLM on EKS |
| MLflow | Experiment cost tracking | Training + fine-tuning cost |
| Langfuse | LLM trace + cost attribution | LangChain / LangGraph agents |
| Helicone | LLM proxy with cost tagging | OpenAI / Anthropic API |

### Cloud Native
| Tool | Provider | Strength |
|---|---|---|
| AWS Cost Explorer + Budgets | AWS | Tag-based allocation, anomaly detection |
| AWS Bedrock Model Invocation Logs | AWS | Per-request token tracking |
| Azure Cost Management | Azure | Tag enforcement, chargeback |
| GCP Billing Export to BigQuery | GCP | SQL-queryable cost data |

### Commercial
| Tool | Strength |
|---|---|
| CloudZero | AI-specific cost attribution, outcome linking |
| Harness CCM | Shift-left FinOps, pipeline integration |
| Apptio Cloudability | Finance-grade reporting |

---

## Implementation Checklist

- [ ] Complete cost design checklist for every new AI feature (Gate 1)
- [ ] Add cost estimation PR check to CI pipeline (Gate 2)
- [ ] Write deployment cost contracts for each production AI feature (Gate 3)
- [ ] Implement canary monitoring with automatic rollback triggers (Gate 4)
- [ ] Define outcome SLOs for top 3 use cases
- [ ] Wire SLO breaches to on-call alerting

→ Use the calculator: [ROI_CALCULATOR.py](ROI_CALCULATOR.py)
