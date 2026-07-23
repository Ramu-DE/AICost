# AICost Framework
## Turning AI Spend into Provable Business Returns

> "Between Q1 2025 and Q1 2026, the blended cost of AI fell 67% per token. Yet enterprise AI bills went up. Cheaper tokens did not produce cheaper AI." — FinOps X 2026

---

## 🎯 What This Framework Solves

**The Problem:** Most organizations treating AI spend like infrastructure. They track tokens consumed, not outcomes produced. Finance sees a growing cost center, engineering sees a black box, and leadership can't answer: **"What is our AI actually returning?"**

**The Solution:** A complete 4-pillar framework connecting every token to business outcomes with board-ready ROI narratives.

---

## 🏗️ The Four Pillars

| Pillar | What It Does | Document |
|--------|--------------|----------|
| **1. Token Attribution** | See what your AI tokens actually do | [TOKEN_ATTRIBUTION.md](TOKEN_ATTRIBUTION.md) |
| **2. Outcome Per Token** | Connect every token to business value | [OUTCOME_PER_TOKEN.md](OUTCOME_PER_TOKEN.md) |
| **3. Cost Hygiene** | Fix the foundation before AI exposes it | [COST_HYGIENE.md](COST_HYGIENE.md) |
| **4. Shift Left** | Prove ROI before the bill arrives | [SHIFT_LEFT.md](SHIFT_LEFT.md) |

---

## ⚡ Quick Start (5 Minutes)

### Step 1: Run the ROI Calculator
```bash
cd AICost
python ROI_CALCULATOR.py --examples
```

### Step 2: Calculate Your Use Case
```bash
python ROI_CALCULATOR.py --interactive
```

### Step 3: Generate Board Report
The calculator will produce a board-ready ROI summary like this:
```
AI Investment ROI Summary — July 2026
============================================================
Total AI Spend:        $8,420/month ($101,040/year)
Active Use Cases:      3 across organization
Total Value Created:   $42,150/month ($505,800/year)
Net Monthly Benefit:   $33,730
Blended ROI:           5.0:1

Top Performing Use Case:
  Market Access Intelligence — 28.4:1 ROI

Lowest Performing Use Case:
  Clinical Document Search — 2.8:1 ROI
============================================================
```

---

## 📋 Complete File Guide

| File | Purpose | Use When |
|------|---------|----------|
| **[FRAMEWORK.md](FRAMEWORK.md)** | Master overview of all 4 pillars | Getting started, explaining to stakeholders |
| **[TOKEN_ATTRIBUTION.md](TOKEN_ATTRIBUTION.md)** | Tag taxonomy, unit economics, agent loops | Setting up cost tracking |
| **[OUTCOME_PER_TOKEN.md](OUTCOME_PER_TOKEN.md)** | ROI formulas, board narratives, efficiency scoring | Proving business value |
| **[COST_HYGIENE.md](COST_HYGIENE.md)** | Tagging enforcement, allocation, commitments | Cleaning up cost foundation |
| **[SHIFT_LEFT.md](SHIFT_LEFT.md)** | Pipeline gates, pre-deployment ROI | Preventing cost problems |
| **[ROI_CALCULATOR.py](ROI_CALCULATOR.py)** | Working Python calculator | Daily ROI analysis |

---

## 🎓 Implementation Roadmap

### Week 1: Foundation (Cost Hygiene)
- [ ] Define mandatory tag schema (8 tags minimum)
- [ ] Enforce tags at deploy time
- [ ] Choose allocation model (direct/proportional/activity-based)
- [ ] Set up anomaly detection alerts

### Week 2: Attribution (Token Attribution)
- [ ] Instrument top 3 use cases with cost tracking
- [ ] Set up agent loop-level attribution
- [ ] Configure unit economics dashboards
- [ ] Establish 8 KPI baseline measurements

### Week 3: Value Mapping (Outcome Per Token)
- [ ] Map each use case to business outcome
- [ ] Calculate baseline OPT ratios
- [ ] Create board-ready ROI narrative
- [ ] Set kill/keep/scale criteria

### Week 4: Prevention (Shift Left)
- [ ] Add cost estimation to CI/CD pipeline
- [ ] Implement deployment cost contracts
- [ ] Set up canary monitoring with rollback
- [ ] Configure outcome SLO tracking

**Result**: Complete AI ROI measurement and control system in 30 days.

---

## 💰 ROI Calculator Examples

### Pharmaceutical Research Use Cases

```python
# Clinical Document Search
UseCase(
    name="Clinical Document Search",
    model="claude-sonnet-4-5",
    tokens_per_task=8500,
    monthly_volume=1200,
    time_saved_hours_per_task=2.5,
    hourly_rate=95
)
# Result: 2.8:1 ROI, Grade B+

# Regulatory Classification  
UseCase(
    name="Regulatory Classification",
    model="claude-haiku-4-5",  # Cheaper model
    tokens_per_task=1200,
    monthly_volume=5000,
    error_reduction_value=75
)
# Result: 18.5:1 ROI, Grade A+

# Market Access Intelligence
UseCase(
    name="Market Access Intelligence", 
    model="claude-opus-4-5",  # Premium for critical analysis
    tokens_per_task=25000,
    monthly_volume=150,
    revenue_influenced=8500
)
# Result: 28.4:1 ROI, Grade A+
```

### Technology Benchmarks

| Use Case | Avg Tokens | ROI Range | Best Model Tier |
|----------|------------|-----------|----------------|
| Document Summary | 2,500 | 2-5:1 | Economy (Haiku) |
| Code Review | 4,000 | 4-8:1 | Standard (Sonnet) |
| Research Synthesis | 18,000 | 5-15:1 | Standard/Frontier |
| Compliance Checking | 5,500 | 20-50:1 | Standard (high accuracy) |
| Customer Support | 1,200 | 10-25:1 | Economy (volume) |

---

## 📊 Business Case Template

### Executive Summary
```
AI Investment Request: $[X]/month
Expected ROI: [Y]:1 ratio
Payback Period: [Z] months

Value Drivers:
• Time Saved: [N] hours/month × $[rate] = $[value]/month
• Errors Reduced: [%] reduction × $[cost/error] = $[value]/month  
• Revenue Enabled: [%] influence × $[revenue] = $[value]/month
• Risk Avoided: [incidents] × $[cost/incident] = $[value]/month

Total Monthly Value: $[sum]
Net Benefit: $[value - cost]/month
```

### Evidence Package
- [ ] Pilot results (30-day minimum)
- [ ] Token efficiency score vs benchmarks
- [ ] Cost per successful outcome measurement
- [ ] User productivity metrics (before/after)
- [ ] Error rate reduction data
- [ ] Comparable use case ROI ratios

---

## 🛠️ Technical Integration

### AWS Integration
```python
# CloudWatch metrics for attribution
cloudwatch.put_metric_data(
    Namespace="AICost/Attribution",
    MetricData=[{
        "MetricName": "TokensConsumed",
        "Dimensions": [
            {"Name": "team", "Value": "data-science"},
            {"Name": "feature", "Value": "clinical-search"},
            {"Name": "model", "Value": "claude-sonnet-4-5"}
        ],
        "Value": total_tokens
    }]
)
```

### LangChain/LangGraph Attribution
```python
from AICost import CostAttributionCallback

callback = CostAttributionCallback(
    team="data-science",
    feature="research-agent", 
    use_case="biomedical-synthesis"
)
result = agent.run(query, callbacks=[callback])
```

### CI/CD Cost Gate
```yaml
# In GitHub Actions
- name: AI Cost Gate
  run: python scripts/estimate_cost_impact.py --threshold 0.20
```

---

## 📈 Success Metrics

### After 30 Days
- ✅ ROI calculated for top 3 use cases
- ✅ Cost attribution >95% coverage
- ✅ Board-ready ROI narrative complete
- ✅ Shift-left cost gates operational

### After 90 Days
- ✅ Portfolio-level ROI >2:1 demonstrated
- ✅ 1 use case optimized (model tier/prompt)
- ✅ Finance team comfortable with metrics
- ✅ Automated anomaly detection preventing cost spikes

### After 180 Days
- ✅ AI budget protection achieved (proven ROI)
- ✅ 3x faster investment decision velocity
- ✅ Cost per outcome improved 20-40%
- ✅ Expansion funding approved based on demonstrated returns

---

## 🤝 Support & Community

### Documentation
- Complete implementation in this directory
- Working Python calculator included
- Board presentation templates ready

### Professional Services
- **Neo4j Professional Services**: Semantic layer integration
- **AWS Professional Services**: Bedrock cost optimization
- **Independent Consultants**: FinOps AI specialization

---

## 🔬 Academic Foundation

Framework based on:
- BCG AI Token Economics for CFOs (2026)
- FinOps Foundation AI Working Group Guidelines
- Gartner GenAI Cost Prediction Models
- CloudZero State of AI Costs Survey (2025)
- Harness FinOps Excellence Summit Research (2026)

---

## 📝 License & Attribution

This framework is provided for educational and commercial use. Based on publicly available FinOps research and industry best practices.

**Note**: Model pricing updated July 2026. Pricing may change - update `MODEL_PRICING` dictionary in ROI_CALCULATOR.py as needed.

---

## 🚀 Next Steps

1. **Today**: Run `python ROI_CALCULATOR.py --examples` to see sample calculations
2. **This week**: Use interactive mode to calculate ROI for your top use case  
3. **Next week**: Implement Pillar 3 (Cost Hygiene) - tag enforcement
4. **Month 2**: Add Pillar 1 (Token Attribution) to your production systems
5. **Month 3**: Deploy Pillar 4 (Shift Left) cost gates in CI/CD

**Key insight**: Start with outcome measurement (Pillar 2) to get finance buy-in, then build the operational foundation (Pillars 1, 3, 4) to sustain and scale it.

→ **Begin with**: [FRAMEWORK.md](FRAMEWORK.md) for complete overview  
→ **Quick ROI**: `python ROI_CALCULATOR.py --interactive`  
→ **Implementation**: Follow the 4-week roadmap above