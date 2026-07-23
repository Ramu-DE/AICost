#!/usr/bin/env python3
"""
AICost CLI - Command Line Interface for AI Cost Management
========================================================

Unified CLI for all AICost framework operations:
- ROI calculation and analysis
- Cost impact estimation
- Deployment gates
- Canary monitoring
- Attribution setup

Usage:
    aicost roi --interactive
    aicost estimate --base-commit abc123 --head-commit def456
    aicost deploy --contract contract.yaml
    aicost monitor --config canary.yaml --simulate
    aicost init --team data-science
"""

import argparse
import sys
import subprocess
import json
from pathlib import Path
from typing import List, Dict, Any

class AICostCLI:
    """Main CLI class for AICost framework."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.scripts_dir = self.base_dir / "scripts"
    
    def run_roi_calculator(self, args):
        """Run the ROI calculator."""
        cmd = [sys.executable, str(self.base_dir / "ROI_CALCULATOR.py")]
        
        if args.interactive:
            cmd.append("--interactive")
        elif args.examples:
            cmd.append("--examples")
        elif args.batch_file:
            cmd.extend(["--batch-file", args.batch_file])
        elif args.use_case and args.tokens_per_month:
            cmd.extend(["--use-case", args.use_case])
            cmd.extend(["--tokens-per-month", str(args.tokens_per_month)])
            if args.model:
                cmd.extend(["--model", args.model])
        
        return subprocess.run(cmd)
    
    def run_cost_estimation(self, args):
        """Run cost impact estimation."""
        cmd = [sys.executable, str(self.scripts_dir / "estimate_cost_impact.py")]
        
        if args.base_commit and args.head_commit:
            cmd.extend(["--base-commit", args.base_commit])
            cmd.extend(["--head-commit", args.head_commit])
        elif args.diff_file:
            cmd.extend(["--diff-file", args.diff_file])
        else:
            print("Error: Must provide either commits or diff file")
            return subprocess.CompletedProcess(args=cmd, returncode=1)
        
        if args.threshold:
            cmd.extend(["--threshold", str(args.threshold)])
        if args.baseline_cost:
            cmd.extend(["--baseline-cost", str(args.baseline_cost)])
        if args.output:
            cmd.extend(["--output", args.output])
        
        return subprocess.run(cmd)
    
    def run_deployment_gate(self, args):
        """Run deployment gate validation."""
        cmd = [sys.executable, str(self.scripts_dir / "deployment_gate.py")]
        
        if args.create_sample:
            cmd.append("--create-sample")
        elif args.contract:
            cmd.append(args.contract)
            if args.dry_run:
                cmd.append("--dry-run")
            if args.load_test_only:
                cmd.append("--load-test-only")
        else:
            print("Error: Must provide --contract or --create-sample")
            return subprocess.CompletedProcess(args=cmd, returncode=1)
        
        return subprocess.run(cmd)
    
    def run_canary_monitor(self, args):
        """Run canary monitoring."""
        cmd = [sys.executable, str(self.scripts_dir / "canary_monitor.py")]
        
        if args.create_sample:
            cmd.append("--create-sample")
        elif args.config:
            cmd.extend(["--config", args.config])
            if args.duration:
                cmd.extend(["--duration", str(args.duration)])
            if args.simulate:
                cmd.append("--simulate")
            if args.traffic_rate:
                cmd.extend(["--traffic-rate", str(args.traffic_rate)])
        else:
            print("Error: Must provide --config or --create-sample")
            return subprocess.CompletedProcess(args=cmd, returncode=1)
        
        return subprocess.run(cmd)
    
    def init_project(self, args):
        """Initialize AICost framework for a new project."""
        print(f"Initializing AICost framework for team: {args.team}")
        
        # Create directory structure
        project_dir = Path(f"aicost-{args.team}")
        project_dir.mkdir(exist_ok=True)
        
        configs_dir = project_dir / "configs"
        configs_dir.mkdir(exist_ok=True)
        
        # Create team-specific configuration
        team_config = {
            "team": args.team,
            "mandatory_tags": {
                "ai:team": args.team,
                "ai:environment": "prod",
                "ai:cost-centre": args.cost_centre or "CC-0000"
            },
            "baseline_cost": 100.0,
            "cost_thresholds": {
                "warning": 0.15,  # 15% cost increase triggers warning
                "blocking": 0.25   # 25% cost increase blocks deployment
            },
            "outcome_targets": {
                "min_roi_ratio": 2.0,
                "min_success_rate": 0.80,
                "target_token_efficiency": 3.0
            }
        }
        
        config_file = configs_dir / f"{args.team}_config.yaml"
        import yaml
        with open(config_file, 'w') as f:
            yaml.dump(team_config, f, default_flow_style=False, indent=2)
        
        # Copy template files
        templates = [
            "sample_queries.json",
            "requirements.txt",
            ".github-workflows-ai-cost-gate.yml"
        ]
        
        for template in templates:
            src = self.base_dir / template
            if src.exists():
                import shutil
                dest = project_dir / template.replace('.github-workflows-', '.github/workflows/')
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
        
        # Create README
        readme_content = f"""# AICost Framework - {args.team.title()} Team

This directory contains the AICost framework configuration for the {args.team} team.

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Calculate ROI for your use cases:**
   ```bash
   aicost roi --interactive
   ```

3. **Set up cost gates in CI/CD:**
   - Copy `.github/workflows/ai-cost-gate.yml` to your repository
   - Customize thresholds in `configs/{args.team}_config.yaml`

4. **Add attribution to your AI code:**
   ```python
   from AICost.attribution import CostAttributionCallback
   
   callback = CostAttributionCallback(
       team="{args.team}",
       feature="your-feature-name",
       use_case="your-use-case"
   )
   result = agent.run(query, callbacks=[callback])
   ```

## Files

- `configs/{args.team}_config.yaml` - Team configuration
- `sample_queries.json` - Sample queries for load testing
- `.github/workflows/ai-cost-gate.yml` - GitHub Actions cost gate

## Next Steps

1. Review and customize `configs/{args.team}_config.yaml`
2. Add your actual use cases to the ROI calculator
3. Set up attribution in your AI features
4. Configure deployment contracts for production systems

For full documentation, see the main AICost framework directory.
"""
        
        with open(project_dir / "README.md", 'w') as f:
            f.write(readme_content)
        
        print(f"✓ Initialized project in {project_dir}/")
        print(f"✓ Created team config: {config_file}")
        print(f"✓ Next steps:")
        print(f"   1. Review {config_file}")
        print(f"   2. Run: cd {project_dir} && aicost roi --interactive")
        print(f"   3. Set up attribution in your AI features")
        
        return subprocess.CompletedProcess(args=[], returncode=0)
    
    def show_status(self, args):
        """Show current AICost framework status."""
        print("AICost Framework Status")
        print("=" * 50)
        
        # Check if files exist
        files_to_check = [
            ("ROI Calculator", self.base_dir / "ROI_CALCULATOR.py"),
            ("Cost Estimator", self.scripts_dir / "estimate_cost_impact.py"),
            ("Deployment Gate", self.scripts_dir / "deployment_gate.py"),
            ("Canary Monitor", self.scripts_dir / "canary_monitor.py"),
            ("Attribution Module", self.base_dir / "attribution.py"),
            ("Requirements", self.base_dir / "requirements.txt")
        ]
        
        print("Framework Components:")
        for name, path in files_to_check:
            status = "✓" if path.exists() else "✗"
            print(f"  {status} {name}")
        
        # Check for existing configurations
        print(f"\nLocal Configurations:")
        
        baseline_file = Path(".aicost_baseline.json")
        if baseline_file.exists():
            try:
                with open(baseline_file) as f:
                    baseline = json.load(f)
                print(f"  ✓ Cost baseline: ${baseline.get('monthly_cost', 0):.2f}/month")
            except:
                print(f"  ⚠ Cost baseline file exists but unreadable")
        else:
            print(f"  • No cost baseline set (run aicost estimate --save-baseline)")
        
        # Check for team configs
        config_files = list(Path(".").glob("**/configs/*_config.yaml"))
        if config_files:
            print(f"  ✓ Team configs found:")
            for config in config_files:
                print(f"    - {config}")
        else:
            print(f"  • No team configs (run aicost init --team <team-name>)")
        
        print(f"\nQuick Commands:")
        print(f"  aicost roi --examples          # See example ROI calculations")
        print(f"  aicost init --team data-science # Initialize for a team")
        print(f"  aicost deploy --create-sample   # Create sample deployment contract")
        
        return subprocess.CompletedProcess(args=[], returncode=0)

def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="aicost",
        description="AICost Framework - AI Cost Management CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # ROI Analysis
  aicost roi --interactive
  aicost roi --examples
  aicost roi --use-case "Clinical Search" --tokens-per-month 2500000

  # Cost Impact Estimation
  aicost estimate --base-commit abc123 --head-commit def456
  aicost estimate --diff-file changes.patch --threshold 0.20

  # Deployment Gates
  aicost deploy --contract contract.yaml
  aicost deploy --create-sample

  # Canary Monitoring
  aicost monitor --config canary.yaml --simulate
  aicost monitor --create-sample

  # Project Setup
  aicost init --team data-science
  aicost status
        """
    )
    
    # Add subcommands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # ROI calculator
    roi_parser = subparsers.add_parser("roi", help="ROI calculation and analysis")
    roi_group = roi_parser.add_mutually_exclusive_group()
    roi_group.add_argument("--interactive", action="store_true", help="Interactive mode")
    roi_group.add_argument("--examples", action="store_true", help="Run example calculations")
    roi_group.add_argument("--batch-file", type=str, help="Load use cases from CSV")
    roi_parser.add_argument("--use-case", type=str, help="Single use case name")
    roi_parser.add_argument("--tokens-per-month", type=int, help="Tokens per month")
    roi_parser.add_argument("--model", type=str, help="Model name")
    
    # Cost estimation
    est_parser = subparsers.add_parser("estimate", help="Cost impact estimation")
    est_group = est_parser.add_mutually_exclusive_group(required=True)
    est_group.add_argument("--base-commit", type=str, help="Base commit")
    est_group.add_argument("--diff-file", type=str, help="Diff file path")
    est_parser.add_argument("--head-commit", type=str, help="Head commit")
    est_parser.add_argument("--threshold", type=float, help="Cost threshold")
    est_parser.add_argument("--baseline-cost", type=float, help="Baseline cost")
    est_parser.add_argument("--output", choices=["stdout", "github-comment", "json"], help="Output format")
    
    # Deployment gate
    deploy_parser = subparsers.add_parser("deploy", help="Deployment gate validation")
    deploy_group = deploy_parser.add_mutually_exclusive_group(required=True)
    deploy_group.add_argument("--contract", type=str, help="Contract YAML file")
    deploy_group.add_argument("--create-sample", action="store_true", help="Create sample contract")
    deploy_parser.add_argument("--dry-run", action="store_true", help="Dry run mode")
    deploy_parser.add_argument("--load-test-only", action="store_true", help="Load test only")
    
    # Canary monitoring
    monitor_parser = subparsers.add_parser("monitor", help="Canary monitoring")
    monitor_group = monitor_parser.add_mutually_exclusive_group(required=True)
    monitor_group.add_argument("--config", type=str, help="Canary config YAML")
    monitor_group.add_argument("--create-sample", action="store_true", help="Create sample config")
    monitor_parser.add_argument("--duration", type=float, help="Duration in hours")
    monitor_parser.add_argument("--simulate", action="store_true", help="Simulation mode")
    monitor_parser.add_argument("--traffic-rate", type=int, help="Requests per minute")
    
    # Project initialization
    init_parser = subparsers.add_parser("init", help="Initialize AICost for a project")
    init_parser.add_argument("--team", type=str, required=True, help="Team name")
    init_parser.add_argument("--cost-centre", type=str, help="Cost centre code")
    
    # Status
    status_parser = subparsers.add_parser("status", help="Show framework status")
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Initialize CLI
    cli = AICostCLI()
    
    # Route to appropriate handler
    if args.command == "roi":
        result = cli.run_roi_calculator(args)
    elif args.command == "estimate":
        result = cli.run_cost_estimation(args)
    elif args.command == "deploy":
        result = cli.run_deployment_gate(args)
    elif args.command == "monitor":
        result = cli.run_canary_monitor(args)
    elif args.command == "init":
        result = cli.init_project(args)
    elif args.command == "status":
        result = cli.show_status(args)
    else:
        print(f"Unknown command: {args.command}")
        return 1
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(main())