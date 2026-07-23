#!/usr/bin/env python3
"""
AICost Framework ROI Calculator
==============================

Complete Python calculator for AI cost attribution and ROI analysis.
Part of the 4-pillar AICost framework for turning AI spend into provable business returns.

Usage:
    python ROI_CALCULATOR.py --interactive    # Interactive mode
    python ROI_CALCULATOR.py --use-case clinical-search --tokens-per-month 2500000 --model claude-sonnet-4-5
    python ROI_CALCULATOR.py --batch-file use_cases.csv
"""

import argparse
import csv
import json
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import sys

# Current model pricing (per 1K tokens) as of July 2026
MODEL_PRICING = {
    "claude-sonnet-4-5": {"input": 0.003, "output": 0.015},
    "claude-haiku-4-5": {"input": 0.00025, "output": 0.00125},
    "claude-opus-4-5": {"input": 0.015, "output": 0.075},
    "gpt-4o": {"input": 0.0025, "output": 0.010},
    "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
    "llama3-70b": {"input": 0.00099, "output": 0.00099},
    "nova-pro": {"input": 0.0008, "output": 0.0032},
    "nova-lite": {"input": 0.00006, "output": 0.00024},
    "nova-micro": {"input": 0.000035, "output": 0.00014},
}

@dataclass
class UseCase:
    """Represents an AI use case with all cost and outcome metrics."""
    name: str
    description: str = ""
    
    # Cost inputs
    model: str = "claude-sonnet-4-5"
    tokens_per_task: int = 5000
    input_output_ratio: float = 0.7  # 70% input, 30% output tokens
    monthly_volume: int = 1000
    success_rate: float = 0.85
    
    # Outcome value (choose one primary category)
    time_saved_hours_per_task: float = 0
    hourly_rate: float = 85
    error_reduction_value: float = 0
    revenue_influenced: float = 0
    risk_avoided_value: float = 0
    
    # Calculated fields
    monthly_cost: float = field(init=False)
    monthly_value: float = field(init=False)
    roi_ratio: float = field(init=False)
    opt_ratio: float = field(init=False)  # Outcome Per Token
    token_efficiency_score: float = field(init=False)
    grade: str = field(init=False)
    payback_months: float = field(init=False)
    
    def __post_init__(self):
        self.calculate_metrics()
    
    def calculate_metrics(self):
        """Calculate all derived metrics."""
        if self.model not in MODEL_PRICING:
            raise ValueError(f"Unknown model: {self.model}")
        
        pricing = MODEL_PRICING[self.model]
        
        # Split tokens into input/output
        input_tokens = self.tokens_per_task * self.input_output_ratio
        output_tokens = self.tokens_per_task * (1 - self.input_output_ratio)
        
        # Cost per task
        cost_per_task = (input_tokens/1000 * pricing["input"] + 
                        output_tokens/1000 * pricing["output"])
        
        # Monthly costs
        self.monthly_cost = cost_per_task * self.monthly_volume
        
        # Calculate primary value category
        value_per_task = self._calculate_value_per_task()
        successful_tasks = self.monthly_volume * self.success_rate
        self.monthly_value = value_per_task * successful_tasks
        
        # ROI metrics
        annual_cost = self.monthly_cost * 12
        annual_value = self.monthly_value * 12
        self.roi_ratio = annual_value / annual_cost if annual_cost > 0 else 0
        
        # Token efficiency
        monthly_tokens = self.tokens_per_task * self.monthly_volume
        self.opt_ratio = self.monthly_value / monthly_tokens if monthly_tokens > 0 else 0
        self.token_efficiency_score = self.monthly_value / self.monthly_cost if self.monthly_cost > 0 else 0
        
        # Grade and payback
        self.grade = self._calculate_grade()
        self.payback_months = annual_cost / annual_value * 12 if annual_value > 0 else float('inf')
    
    def _calculate_value_per_task(self) -> float:
        """Calculate business value per successful task."""
        # Time saved (most common)
        if self.time_saved_hours_per_task > 0:
            return self.time_saved_hours_per_task * self.hourly_rate
        
        # Error reduction
        if self.error_reduction_value > 0:
            return self.error_reduction_value
        
        # Revenue influenced  
        if self.revenue_influenced > 0:
            return self.revenue_influenced
        
        # Risk avoided
        if self.risk_avoided_value > 0:
            return self.risk_avoided_value
        
        return 0
    
    def _calculate_grade(self) -> str:
        """Calculate letter grade based on Token Efficiency Score."""
        if self.token_efficiency_score >= 10.0:
            return "A+"
        elif self.token_efficiency_score >= 5.0:
            return "A"
        elif self.token_efficiency_score >= 2.0:
            return "B"
        elif self.token_efficiency_score >= 0.5:
            return "C"
        else:
            return "F"
    
    def get_value_category(self) -> str:
        """Return the primary value category being used."""
        if self.time_saved_hours_per_task > 0:
            return "Time Saved"
        elif self.error_reduction_value > 0:
            return "Error Reduced"
        elif self.revenue_influenced > 0:
            return "Revenue Enabled"
        elif self.risk_avoided_value > 0:
            return "Risk Avoided"
        else:
            return "No Value Defined"

class ROICalculator:
    """Main calculator class for AI ROI analysis."""
    
    def __init__(self):
        self.use_cases: List[UseCase] = []
    
    def add_use_case(self, use_case: UseCase):
        """Add a use case to the analysis."""
        self.use_cases.append(use_case)
    
    def calculate_portfolio_metrics(self) -> Dict:
        """Calculate portfolio-level metrics across all use cases."""
        if not self.use_cases:
            return {}
        
        total_cost = sum(uc.monthly_cost for uc in self.use_cases)
        total_value = sum(uc.monthly_value for uc in self.use_cases)
        total_tokens = sum(uc.tokens_per_task * uc.monthly_volume for uc in self.use_cases)
        
        portfolio_roi = total_value * 12 / (total_cost * 12) if total_cost > 0 else 0
        portfolio_opt = total_value / total_tokens if total_tokens > 0 else 0
        
        # Best and worst use cases
        best_uc = max(self.use_cases, key=lambda x: x.roi_ratio)
        worst_uc = min(self.use_cases, key=lambda x: x.roi_ratio)
        
        return {
            "total_monthly_cost": total_cost,
            "total_monthly_value": total_value,
            "portfolio_roi": portfolio_roi,
            "portfolio_opt": portfolio_opt,
            "best_use_case": {"name": best_uc.name, "roi": best_uc.roi_ratio},
            "worst_use_case": {"name": worst_uc.name, "roi": worst_uc.roi_ratio},
            "use_cases_count": len(self.use_cases)
        }
    
    def generate_board_report(self) -> str:
        """Generate board-ready ROI summary."""
        portfolio = self.calculate_portfolio_metrics()
        if not portfolio:
            return "No use cases defined for analysis."
        
        report = f"""
AI Investment ROI Summary — {datetime.now().strftime('%B %Y')}
{'='*60}
Total AI Spend:        ${portfolio['total_monthly_cost']:,.0f}/month (${portfolio['total_monthly_cost']*12:,.0f}/year)
Active Use Cases:      {portfolio['use_cases_count']} across organization
Total Value Created:   ${portfolio['total_monthly_value']:,.0f}/month (${portfolio['total_monthly_value']*12:,.0f}/year)
Net Monthly Benefit:   ${portfolio['total_monthly_value'] - portfolio['total_monthly_cost']:,.0f}
Blended ROI:           {portfolio['portfolio_roi']:.1f}:1

Top Performing Use Case:
  {portfolio['best_use_case']['name']} — {portfolio['best_use_case']['roi']:.1f}:1 ROI

Lowest Performing Use Case:
  {portfolio['worst_use_case']['name']} — {portfolio['worst_use_case']['roi']:.1f}:1 ROI

Next Quarter Target:
  Improve token efficiency across portfolio
  Focus optimization on sub-2.0 ROI use cases
{'='*60}
"""
        return report
    
    def generate_detailed_analysis(self) -> str:
        """Generate detailed use case analysis."""
        if not self.use_cases:
            return "No use cases to analyze."
        
        analysis = "Detailed Use Case Analysis\n"
        analysis += "=" * 50 + "\n\n"
        
        # Sort by ROI ratio (best first)
        sorted_cases = sorted(self.use_cases, key=lambda x: x.roi_ratio, reverse=True)
        
        for uc in sorted_cases:
            analysis += f"Use Case: {uc.name}\n"
            analysis += f"Description: {uc.description}\n"
            analysis += f"Model: {uc.model}\n"
            analysis += f"Monthly Volume: {uc.monthly_volume:,} tasks\n"
            analysis += f"Tokens per Task: {uc.tokens_per_task:,}\n"
            analysis += f"Success Rate: {uc.success_rate:.1%}\n"
            analysis += f"Value Category: {uc.get_value_category()}\n"
            analysis += f"\nCosts:\n"
            analysis += f"  Monthly Cost: ${uc.monthly_cost:,.2f}\n"
            analysis += f"  Cost per Task: ${uc.monthly_cost/uc.monthly_volume:.3f}\n"
            analysis += f"\nValue:\n"
            analysis += f"  Monthly Value: ${uc.monthly_value:,.2f}\n"
            analysis += f"  Value per Task: ${uc.monthly_value/(uc.monthly_volume * uc.success_rate):.2f}\n"
            analysis += f"\nMetrics:\n"
            analysis += f"  ROI Ratio: {uc.roi_ratio:.1f}:1\n"
            analysis += f"  Token Efficiency Score: {uc.token_efficiency_score:.2f}\n"
            analysis += f"  Grade: {uc.grade}\n"
            analysis += f"  Payback Period: {uc.payback_months:.1f} months\n"
            analysis += f"  OPT Ratio: {uc.opt_ratio:.6f}\n"
            analysis += "\n" + "-" * 50 + "\n\n"
        
        return analysis

def interactive_mode():
    """Run interactive calculator mode."""
    print("AICost Framework ROI Calculator - Interactive Mode")
    print("=" * 50)
    
    calculator = ROICalculator()
    
    while True:
        print("\n1. Add new use case")
        print("2. View current portfolio")
        print("3. Generate board report")
        print("4. Generate detailed analysis")
        print("5. Export to CSV")
        print("6. Exit")
        
        choice = input("\nSelect option (1-6): ").strip()
        
        if choice == "1":
            uc = create_use_case_interactive()
            if uc:
                calculator.add_use_case(uc)
                print(f"✓ Added use case: {uc.name}")
        
        elif choice == "2":
            if calculator.use_cases:
                portfolio = calculator.calculate_portfolio_metrics()
                print(f"\nPortfolio Summary:")
                print(f"Use cases: {len(calculator.use_cases)}")
                print(f"Monthly cost: ${portfolio['total_monthly_cost']:,.2f}")
                print(f"Monthly value: ${portfolio['total_monthly_value']:,.2f}")
                print(f"Portfolio ROI: {portfolio['portfolio_roi']:.1f}:1")
            else:
                print("No use cases defined yet.")
        
        elif choice == "3":
            print(calculator.generate_board_report())
        
        elif choice == "4":
            print(calculator.generate_detailed_analysis())
        
        elif choice == "5":
            filename = f"ai_roi_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            export_to_csv(calculator.use_cases, filename)
            print(f"✓ Exported to {filename}")
        
        elif choice == "6":
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Please select 1-6.")

def create_use_case_interactive() -> Optional[UseCase]:
    """Create a use case through interactive prompts."""
    try:
        print("\nCreate New Use Case")
        print("-" * 20)
        
        name = input("Use case name: ").strip()
        if not name:
            print("Name is required.")
            return None
        
        description = input("Description (optional): ").strip()
        
        print("\nModel selection:")
        models = list(MODEL_PRICING.keys())
        for i, model in enumerate(models, 1):
            print(f"  {i}. {model}")
        
        model_choice = input(f"Select model (1-{len(models)}): ").strip()
        try:
            model = models[int(model_choice) - 1]
        except (ValueError, IndexError):
            print("Invalid model selection.")
            return None
        
        tokens_per_task = int(input("Tokens per task (default 5000): ") or "5000")
        monthly_volume = int(input("Monthly volume (tasks per month): "))
        success_rate = float(input("Success rate (0.0-1.0, default 0.85): ") or "0.85")
        
        print("\nValue category:")
        print("1. Time saved")
        print("2. Error reduction")
        print("3. Revenue enabled")
        print("4. Risk avoided")
        
        value_choice = input("Select value category (1-4): ").strip()
        
        time_saved = error_reduction = revenue_influenced = risk_avoided = 0
        
        if value_choice == "1":
            time_saved = float(input("Hours saved per task: "))
            hourly_rate = float(input("Hourly rate (default $85): ") or "85")
        elif value_choice == "2":
            error_reduction = float(input("Value of error reduction per task ($): "))
            hourly_rate = 85
        elif value_choice == "3":
            revenue_influenced = float(input("Revenue influenced per task ($): "))
            hourly_rate = 85
        elif value_choice == "4":
            risk_avoided = float(input("Risk avoided value per task ($): "))
            hourly_rate = 85
        else:
            print("Invalid value category.")
            return None
        
        use_case = UseCase(
            name=name,
            description=description,
            model=model,
            tokens_per_task=tokens_per_task,
            monthly_volume=monthly_volume,
            success_rate=success_rate,
            time_saved_hours_per_task=time_saved,
            hourly_rate=hourly_rate,
            error_reduction_value=error_reduction,
            revenue_influenced=revenue_influenced,
            risk_avoided_value=risk_avoided
        )
        
        return use_case
        
    except (ValueError, KeyboardInterrupt) as e:
        print(f"Error creating use case: {e}")
        return None

def export_to_csv(use_cases: List[UseCase], filename: str):
    """Export use cases to CSV file."""
    fieldnames = [
        'name', 'description', 'model', 'tokens_per_task', 'monthly_volume', 
        'success_rate', 'monthly_cost', 'monthly_value', 'roi_ratio', 
        'token_efficiency_score', 'grade', 'payback_months', 'value_category'
    ]
    
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for uc in use_cases:
            writer.writerow({
                'name': uc.name,
                'description': uc.description,
                'model': uc.model,
                'tokens_per_task': uc.tokens_per_task,
                'monthly_volume': uc.monthly_volume,
                'success_rate': uc.success_rate,
                'monthly_cost': uc.monthly_cost,
                'monthly_value': uc.monthly_value,
                'roi_ratio': uc.roi_ratio,
                'token_efficiency_score': uc.token_efficiency_score,
                'grade': uc.grade,
                'payback_months': uc.payback_months,
                'value_category': uc.get_value_category()
            })

def load_from_csv(filename: str) -> ROICalculator:
    """Load use cases from CSV file."""
    calculator = ROICalculator()
    
    with open(filename, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Determine value category and set appropriate field
            value_category = row.get('value_category', '')
            time_saved = error_reduction = revenue_influenced = risk_avoided = 0
            
            if 'Time' in value_category:
                time_saved = float(row.get('monthly_value', 0)) / (
                    float(row.get('monthly_volume', 1)) * float(row.get('success_rate', 0.85)) * 85
                )
            elif 'Error' in value_category:
                error_reduction = float(row.get('monthly_value', 0)) / (
                    float(row.get('monthly_volume', 1)) * float(row.get('success_rate', 0.85))
                )
            elif 'Revenue' in value_category:
                revenue_influenced = float(row.get('monthly_value', 0)) / (
                    float(row.get('monthly_volume', 1)) * float(row.get('success_rate', 0.85))
                )
            elif 'Risk' in value_category:
                risk_avoided = float(row.get('monthly_value', 0)) / (
                    float(row.get('monthly_volume', 1)) * float(row.get('success_rate', 0.85))
                )
            
            uc = UseCase(
                name=row['name'],
                description=row.get('description', ''),
                model=row.get('model', 'claude-sonnet-4-5'),
                tokens_per_task=int(row.get('tokens_per_task', 5000)),
                monthly_volume=int(row.get('monthly_volume', 1000)),
                success_rate=float(row.get('success_rate', 0.85)),
                time_saved_hours_per_task=time_saved,
                error_reduction_value=error_reduction,
                revenue_influenced=revenue_influenced,
                risk_avoided_value=risk_avoided
            )
            calculator.add_use_case(uc)
    
    return calculator

def run_examples():
    """Run example calculations to demonstrate the calculator."""
    print("AICost Framework - Example Calculations")
    print("=" * 50)
    
    calculator = ROICalculator()
    
    # Example 1: Clinical document search
    clinical_search = UseCase(
        name="Clinical Document Search",
        description="AI-powered search for biomedical research",
        model="claude-sonnet-4-5",
        tokens_per_task=8500,
        monthly_volume=1200,
        success_rate=0.88,
        time_saved_hours_per_task=2.5,  # 2.5 hours saved per successful search
        hourly_rate=95  # Loaded researcher rate
    )
    
    # Example 2: Regulatory document classification
    doc_classification = UseCase(
        name="Regulatory Classification",
        description="Automated classification of regulatory documents",
        model="claude-haiku-4-5",  # Cheaper model for classification
        tokens_per_task=1200,
        monthly_volume=5000,
        success_rate=0.94,
        error_reduction_value=75  # $75 value per error avoided
    )
    
    # Example 3: Market access intelligence (high-value, low-volume)
    market_access = UseCase(
        name="Market Access Intelligence",
        description="HTA submission analysis and competitive intelligence",
        model="claude-opus-4-5",  # Premium model for critical analysis
        tokens_per_task=25000,
        monthly_volume=150,
        success_rate=0.92,
        revenue_influenced=8500  # High revenue impact per analysis
    )
    
    calculator.add_use_case(clinical_search)
    calculator.add_use_case(doc_classification)
    calculator.add_use_case(market_access)
    
    print(calculator.generate_board_report())
    print(calculator.generate_detailed_analysis())

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="AICost Framework ROI Calculator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python ROI_CALCULATOR.py --interactive
  python ROI_CALCULATOR.py --examples
  python ROI_CALCULATOR.py --batch-file use_cases.csv
  python ROI_CALCULATOR.py --use-case "Document Search" --tokens-per-month 2500000 --model claude-sonnet-4-5
        """
    )
    
    parser.add_argument("--interactive", action="store_true", 
                       help="Run in interactive mode")
    parser.add_argument("--examples", action="store_true",
                       help="Run example calculations")
    parser.add_argument("--batch-file", type=str,
                       help="Load use cases from CSV file")
    parser.add_argument("--use-case", type=str,
                       help="Single use case name")
    parser.add_argument("--tokens-per-month", type=int,
                       help="Total tokens per month for single use case")
    parser.add_argument("--model", type=str, default="claude-sonnet-4-5",
                       choices=list(MODEL_PRICING.keys()),
                       help="Model to use for single use case")
    
    args = parser.parse_args()
    
    if args.interactive:
        interactive_mode()
    elif args.examples:
        run_examples()
    elif args.batch_file:
        calculator = load_from_csv(args.batch_file)
        print(calculator.generate_board_report())
        print(calculator.generate_detailed_analysis())
    elif args.use_case and args.tokens_per_month:
        # Quick single use case calculation
        # This is a simplified version - user would need to provide more details for full analysis
        print(f"Quick calculation for: {args.use_case}")
        print(f"Model: {args.model}")
        print(f"Tokens per month: {args.tokens_per_month:,}")
        
        # Estimate cost
        pricing = MODEL_PRICING[args.model]
        avg_cost = (pricing["input"] + pricing["output"]) / 2  # Rough average
        monthly_cost = (args.tokens_per_month / 1000) * avg_cost
        
        print(f"Estimated monthly cost: ${monthly_cost:.2f}")
        print("\nFor complete ROI analysis including business value, use --interactive mode.")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()