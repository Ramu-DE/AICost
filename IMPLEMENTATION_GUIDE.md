# AICost Implementation Guide
## Complete 30-Day Implementation Plan

This guide walks you through implementing the complete AICost framework in your organization, from initial setup to production deployment with automated cost gates and ROI measurement.

---

## 🎯 Overview: What You're Building

By the end of this guide, you'll have:

1. **Complete ROI measurement** for all AI use cases
2. **Automated cost gates** in your CI/CD pipeline  
3. **Real-time cost attribution** at the token level
4. **Board-ready ROI narratives** for finance/leadership
5. **Automatic rollback** for cost regressions
6. **Clean cost hygiene** foundation

**Time commitment:** 2-4 hours/day for 4 weeks  
**Team size:** 1-2 engineers + 1 business analyst  
**Budget:** $100-500/month for POC

---

## 📋 Prerequisites

### Required Access
- [ ] Git repository with CI/CD pipeline (GitHub/GitLab)
- [ ] Cloud account (AWS/Azure/GCP) with AI services
- [ ] Ability to modify deployment pipelines
- [ ] Access to current AI spending data

### Required Skills
- [ ] Python 3.8+ experience
- [ ] Basic YAML configuration
- [ ] CI/CD pipeline modification
- [ ] Basic cloud cost monitoring

### Initial Data Collection
- [ ] Current monthly AI spend (total $)
- [ ] List of AI features/use cases (names + rough volume)
- [ ] Current model endpoints/APIs in use
- [ ] Team structure (who owns which AI features)

---

## 🗓️ Week 1: Foundation & Cost Hygiene

### Day 1: Setup & Assessment (2 hours)

**Morning: Environment Setup**
```bash
# 1. Clone/download the AICost framework
git clone <your-repo>/AICost
cd AICost

# 2. Install dependencies  
pip install -r requirements.txt

# 3. Test the ROI calculator
python ROI_CALCULATOR.py --examples
```

**Afternoon: Current State Assessment**
1. Run the cost hygiene self-assessment (from [COST_HYGIENE.md](COST_HYGIENE.md))
2. Document current tagging compliance (likely 0-20%)
3. Identify unallocated costs (shared endpoints, etc.)
4. List all AI-related cloud resources

**Deliverable:** Current state assessment document

### Day 2: Tag Schema Design (3 hours)

**Design your mandatory tag schema:**

```yaml
# AICost Tag Schema v1.0
mandatory_tags:
  ai:team:         [data-science, engineering, product, clinical]
  ai:product:      [search, summarization, classification, agent]  
  ai:use-case:     [free-text, max 64 chars]
  ai:environment:  [prod, staging, dev, experiment]
  ai:cost-centre:  [CC-XXXX format from finance]
  ai:data-class:   [public, internal, confidential, restricted]
  
optional_tags:
  ai:model-tier:   [frontier, standard, economy]
  ai:owner:        [email address]
```

**Implementation:**
1. Create tag validation script (adapt from [COST_HYGIENE.md](COST_HYGIENE.md))
2. Add to CI/CD pipeline as warning (not blocking yet)
3. Tag existing resources with new schema

**Deliverable:** Tag schema document + validation script

### Day 3: Baseline Cost Measurement (2 hours)

**Establish cost baselines:**

```bash
# 1. Generate current cost report by service
aws ce get-cost-and-usage \
  --time-period Start=2026-06-01,End=2026-07-01 \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --group-by Type=DIMENSION,Key=SERVICE

# 2. Save baseline for comparison
python -c "
import json
baseline = {'monthly_cost': 150.0, 'date': '2026-07-23'}
with open('.aicost_baseline.json', 'w') as f:
    json.dump(baseline, f)
"
```

**Create cost allocation spreadsheet:**
- List all AI resources and their monthly costs
- Assign ownership percentage to each team
- Identify shared resources needing allocation logic

**Deliverable:** Cost baseline file + allocation spreadsheet

### Day 4-5: Tag Enforcement Implementation (4 hours)

**Implement tag enforcement:**

1. **AWS CloudFormation/CDK hook:**
```python
# In your CDK deployment
Tags.of(construct).add("ai:team", team_name)
Tags.of(construct).add("ai:product", product_name)
# ... add all mandatory tags
```

2. **Terraform validation:**
```hcl
# validation.tf
variable "mandatory_tags" {
  type = map(string)
  validation {
    condition = can(var.mandatory_tags["ai:team"])
    error_message = "ai:team tag is mandatory"
  }
}
```

3. **CI/CD integration:**
```yaml
# Add to your pipeline
- name: Validate AI Tags
  run: python AICost/scripts/validate_tags.py --strict
```

**Test the enforcement:**
- Try deploying without tags → should fail
- Deploy with all tags → should succeed
- Verify tags appear in cost reporting

**Deliverable:** Working tag enforcement in CI/CD

---

## 🗓️ Week 2: Token Attribution & Measurement

### Day 6: Attribution Implementation (4 hours)

**Instrument your top AI use case:**

1. **Choose your pilot use case** (pick the highest volume one)
2. **Add attribution callback:**

```python
# For LangChain/LangGraph
from AICost.attribution import CostAttributionCallback

callback = CostAttributionCallback(
    team="data-science",
    feature="clinical-search", 
    use_case="biomedical-query"
)

result = agent.run(query, callbacks=[callback])
```

3. **For direct API calls:**
```python
import boto3
from AICost.attribution import log_bedrock_usage

# After Bedrock call
log_bedrock_usage(
    team="data-science",
    feature="clinical-search",
    model="claude-sonnet-4-5",
    input_tokens=response["usage"]["input_tokens"],
    output_tokens=response["usage"]["output_tokens"]
)
```

**Deliverable:** Attribution working for 1 use case

### Day 7: Metrics Collection (3 hours)

**Set up CloudWatch dashboards:**

1. **Create custom metrics namespace:**
```python
import boto3
cw = boto3.client('cloudwatch')

# Emit attributed costs
cw.put_metric_data(
    Namespace='AICost/Attribution',
    MetricData=[{
        'MetricName': 'CostPerTask',
        'Dimensions': [
            {'Name': 'Team', 'Value': 'data-science'},
            {'Name': 'UseCase', 'Value': 'clinical-search'}
        ],
        'Value': 0.045,
        'Unit': 'Count'
    }]
)
```

2. **Create dashboard widgets:**
- Cost per task by team
- Daily spend trend  
- Success rate by use case
- Token efficiency score

**Deliverable:** CloudWatch dashboard with attributed metrics

### Day 8-9: Unit Economics KPIs (4 hours)

**Implement the 8 core KPIs** (from [TOKEN_ATTRIBUTION.md](TOKEN_ATTRIBUTION.md)):

```python
# Create KPI calculator
from AICost.kpis import calculate_unit_economics

metrics = calculate_unit_economics(
    team="data-science",
    use_case="clinical-search",
    time_period="7d"
)

print(f"Cost per task: ${metrics['cost_per_task']:.3f}")
print(f"Cost per user: ${metrics['cost_per_user']:.2f}")
print(f"Token efficiency: {metrics['token_efficiency']:.2f}")
```

**Set up alerts:**
```python
# Cost regression alert
cw.put_metric_alarm(
    AlarmName='CostPerTask-Regression',
    ComparisonOperator='GreaterThanThreshold',
    EvaluationPeriods=2,
    MetricName='CostPerTask',
    Namespace='AICost/Attribution', 
    Period=3600,
    Statistic='Average',
    Threshold=0.055,  # 20% above baseline
    ActionsEnabled=True,
    AlarmActions=['arn:aws:sns:us-west-2:123456789012:cost-alerts']
)
```

**Deliverable:** 8 KPI calculations + alerting

### Day 10: Attribution Expansion (2 hours)

**Add attribution to 2 more use cases:**
- Follow same pattern as Day 6
- Verify metrics appear in dashboard
- Test alert thresholds

**Deliverable:** Attribution working for 3 use cases total

---

## 🗓️ Week 3: Outcome Mapping & ROI Calculation

### Day 11-12: Outcome Value Mapping (6 hours)

**Map each use case to business outcomes:**

1. **Clinical Document Search:**
```python
clinical_search = UseCase(
    name="Clinical Document Search",
    description="AI-powered biomedical research queries",
    model="claude-sonnet-4-5",
    tokens_per_task=8500,
    monthly_volume=1200,
    success_rate=0.88,
    time_saved_hours_per_task=2.5,  # Key outcome metric
    hourly_rate=95  # Loaded researcher rate
)

# Calculate ROI
calculator = ROICalculator()
calculator.add_use_case(clinical_search)
print(calculator.generate_detailed_analysis())
```

2. **For each use case, choose primary value driver:**
   - **Time saved:** Hours replaced × hourly rate
   - **Error reduced:** Error rate delta × cost per error  
   - **Revenue enabled:** Revenue influenced × attribution %
   - **Risk avoided:** Risk probability × incident cost

3. **Gather baseline measurements:**
   - Survey users for time spent on tasks before AI
   - Measure error rates from quality systems
   - Get revenue attribution from sales/marketing
   - Calculate risk costs from compliance/legal

**Deliverable:** Outcome mapping for all 3 use cases

### Day 13: ROI Calculator Integration (3 hours)

**Automate ROI calculation:**

```bash
# 1. Create monthly ROI report
python ROI_CALCULATOR.py --batch-file use_cases.csv > monthly_roi_report.txt

# 2. Schedule monthly generation
# Add to crontab or CI/CD schedule:
0 1 1 * * python /path/to/ROI_CALCULATOR.py --batch-file use_cases.csv --email-report
```

**Create use cases CSV:**
```csv
name,model,tokens_per_task,monthly_volume,success_rate,time_saved_hours_per_task,hourly_rate
Clinical Search,claude-sonnet-4-5,8500,1200,0.88,2.5,95
Document Classification,claude-haiku-4-5,1200,5000,0.94,0.0,85
Market Intelligence,claude-opus-4-5,25000,150,0.92,0.0,85
```

**Deliverable:** Automated monthly ROI calculation

### Day 14-15: Board Narrative Creation (4 hours)

**Create board-ready presentation:**

1. **Generate quarterly ROI summary:**
```python
portfolio = calculator.calculate_portfolio_metrics()
board_report = calculator.generate_board_report()
```

2. **Create PowerPoint template:**
   - Use templates from [OUTCOME_PER_TOKEN.md](OUTCOME_PER_TOKEN.md)
   - Add your specific use cases and ROI ratios
   - Include trend charts and projections

3. **Practice the story:**
   - "We invested $X in AI this quarter"
   - "It returned $Y in measurable business value"  
   - "Net ROI is Z:1, here's the evidence..."
   - "Here's what we're optimizing next quarter"

**Deliverable:** Board presentation deck + talking points

---

## 🗓️ Week 4: Shift-Left Cost Gates

### Day 16-17: CI/CD Cost Gate Implementation (5 hours)

**Add cost estimation to pull requests:**

1. **GitHub Actions integration:**
```bash
# Copy the workflow file
cp AICost/.github-workflows-ai-cost-gate.yml .github/workflows/

# Customize thresholds in the workflow
vim .github/workflows/ai-cost-gate.yml
```

2. **Test the cost gate:**
```bash
# Make a change that increases costs
echo 'system_prompt = "You are a helpful assistant. Always provide detailed, comprehensive responses with extensive examples and thorough explanations..."' >> src/prompts.py

# Commit and create PR
git add src/prompts.py
git commit -m "Expand system prompt for better responses"
git push origin feature/expand-prompt

# Check PR for cost impact comment
```

3. **Configure thresholds:**
   - 10% cost increase: ✅ Auto-approve
   - 10-25% increase: ⚠️ Flag for review  
   - >25% increase: ❌ Block merge

**Deliverable:** Working cost gate in CI/CD

### Day 18-19: Deployment Gate Implementation (5 hours)

**Add pre-production cost validation:**

1. **Create deployment contract:**
```yaml
# contracts/clinical-search.yaml
name: clinical-search-v2
cost_contract:
  target_cost_per_task_usd: 0.045
  tolerance_pct: 15
  max_cost_per_task_usd: 0.055
outcome_contract:
  target_success_rate_pct: 88
  min_success_rate_pct: 80
load_test:
  request_count: 100
  sample_queries: "AICost/sample_queries.json"
on_breach:
  action: block
```

2. **Add to deployment pipeline:**
```yaml
# In your deployment workflow
- name: Deployment Gate
  run: |
    python AICost/scripts/deployment_gate.py contracts/clinical-search.yaml
```

3. **Test the gate:**
```bash
# Test with sample contract
python AICost/scripts/deployment_gate.py --create-sample
python AICost/scripts/deployment_gate.py sample_contract.yaml --dry-run
```

**Deliverable:** Deployment gate blocking bad cost/quality

### Day 20: Canary Monitoring Setup (3 hours)

**Add post-deployment monitoring:**

1. **Create canary config:**
```bash
python AICost/scripts/canary_monitor.py --create-sample
```

2. **Test canary simulation:**
```bash
python AICost/scripts/canary_monitor.py \
  --config canary_config.yaml \
  --simulate \
  --duration 0.1  # 6 minute demo
```

3. **Configure for production:**
   - Set baseline cost and quality metrics
   - Configure rollback thresholds (25% cost, 10% quality)
   - Set up notifications (Slack, email, PagerDuty)

**Deliverable:** Canary monitoring with auto-rollback

---

## 🎯 Week 4 Final: Integration & Validation

### Day 21-23: End-to-End Testing (6 hours)

**Test the complete flow:**

1. **Make a prompt change:**
   - Create PR with significant prompt modification
   - Verify cost gate triggers and comments on PR
   - Merge after review

2. **Deploy with cost contract:**
   - Run deployment gate with realistic contract
   - Verify it passes/fails correctly based on load test results

3. **Monitor canary deployment:**
   - Deploy to canary environment (or simulate)
   - Watch monitoring detect cost/quality changes
   - Test rollback trigger

**Deliverable:** Complete flow working end-to-end

### Day 24: Documentation & Training (4 hours)

**Create team documentation:**

1. **Developer runbook:**
   - How to add attribution to new AI features
   - How to interpret cost gate feedback
   - When cost gates should be overridden

2. **Operations runbook:**
   - How to respond to cost alerts
   - How to analyze cost regressions
   - How to update contracts and thresholds

3. **Business stakeholder guide:**
   - How to read ROI reports
   - How to interpret outcome metrics
   - When to approve/reject AI investments

**Deliverable:** Complete documentation suite

### Day 25: Stakeholder Demo (2 hours)

**Demo to leadership:**

1. **Show the ROI dashboard**
2. **Walk through board report**
3. **Demonstrate cost gate preventing bad deployment**
4. **Show automated rollback in action**

**Get sign-off for production rollout**

**Deliverable:** Leadership buy-in + rollout approval

---

## 📊 Success Metrics & Validation

### After Week 1 (Cost Hygiene)
- [ ] Tag compliance >95% for new deployments
- [ ] Cost allocation covering >90% of AI spend
- [ ] Baseline cost measurement established

### After Week 2 (Attribution)  
- [ ] Token-level attribution for top 3 use cases
- [ ] 8 unit economics KPIs tracked
- [ ] Cost regression alerts configured

### After Week 3 (Outcomes)
- [ ] ROI calculated for all tracked use cases
- [ ] Board-ready narrative created
- [ ] Monthly ROI reporting automated

### After Week 4 (Shift Left)
- [ ] Cost gates in CI/CD blocking >25% regressions
- [ ] Deployment contracts enforcing cost/quality
- [ ] Canary monitoring with automatic rollback

### 30-Day Portfolio Metrics
- **Cost visibility:** 100% of AI spend attributed
- **ROI measurement:** Board-ready narrative with evidence
- **Prevention:** Cost problems caught before deployment
- **Recovery:** Automatic rollback from cost regressions

---

## 🚀 Going to Production

### Month 2: Scale & Optimize

**Week 5-6: Expand Coverage**
- Add attribution to remaining AI features
- Refine outcome metrics based on learnings
- Optimize model tier selection using cost data

**Week 7-8: Advanced Features**
- Implement activity-based cost allocation
- Add chargeback to business units
- Build cost optimization recommendations engine

### Month 3: Advanced Analytics

**Week 9-10: Predictive Modeling**
- Build cost forecasting models
- Implement capacity planning for reservations
- Add anomaly detection for usage patterns

**Week 11-12: Business Integration**
- Integrate with financial planning & budgeting
- Add ROI tracking to quarterly business reviews
- Build AI investment decision framework

---

## 🛠️ Tools & Resources Reference

### Scripts Created
| Script | Purpose | Usage |
|--------|---------|-------|
| `ROI_CALCULATOR.py` | Calculate use case ROI | `python ROI_CALCULATOR.py --interactive` |
| `estimate_cost_impact.py` | PR cost estimation | Used in GitHub Actions |
| `deployment_gate.py` | Pre-prod cost validation | `python deployment_gate.py contract.yaml` |
| `canary_monitor.py` | Post-deploy monitoring | `python canary_monitor.py --config canary.yaml` |

### Configuration Files
| File | Purpose |
|------|---------|
| `sample_queries.json` | Load test queries |
| `.aicost_baseline.json` | Cost baseline tracking |
| `canary_config.yaml` | Canary monitoring config |
| `sample_contract.yaml` | Deployment contract template |

### Key Metrics to Track
| Metric | Frequency | Audience |
|--------|-----------|----------|
| Cost per task | Daily | Engineering |
| ROI ratio | Monthly | Finance/Leadership |
| Token efficiency | Weekly | Product |
| Success rate | Daily | Operations |

---

## ❓ Troubleshooting

### Common Issues

**"Cost gate is too sensitive"**
- Increase threshold from 20% to 30%
- Exclude certain file patterns from analysis
- Add baseline cost smoothing

**"ROI calculations seem too high"**
- Verify outcome measurement methodology
- Check for double-counting of benefits
- Validate hourly rates and success rates

**"Attribution data is missing"**
- Check callback integration in agent code
- Verify CloudWatch permissions
- Ensure tags are properly formatted

**"Deployment gate keeps failing"**
- Lower contract requirements temporarily
- Check if load test endpoint is reachable
- Verify sample queries are appropriate

### Getting Help

1. **Check the documentation** in each pillar file
2. **Review the scripts** for configuration options
3. **Test with --dry-run** or --simulate flags
4. **Start small** with one use case before scaling

---

## 🎉 Success! What You've Built

After 30 days, you have a complete AI cost management system that:

✅ **Prevents cost disasters** before they happen  
✅ **Proves ROI** to finance and leadership  
✅ **Automates cost optimization** decisions  
✅ **Scales** to any number of AI use cases  
✅ **Integrates** with existing development workflows  

**Most importantly:** You can now confidently answer the question that matters most:

**"What is our AI actually returning?"**

The answer is data-driven, defensible, and ready for the board.