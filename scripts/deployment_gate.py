#!/usr/bin/env python3
"""
Deployment Gate Runner for AI Cost Contracts
==========================================

Runs cost and outcome validation before promoting AI features to production.
Enforces cost contracts defined in YAML and performs load testing to validate projections.

Usage:
    python deployment_gate.py contract.yaml
    python deployment_gate.py contract.yaml --dry-run
    python deployment_gate.py contract.yaml --load-test-only
"""

import json
import sys
import time
import yaml
import argparse
import asyncio
import statistics
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import concurrent.futures
import requests

@dataclass
class LoadTestResult:
    """Results from a load test run."""
    requests_sent: int
    requests_successful: int
    requests_failed: int
    success_rate: float
    avg_cost_per_task: float
    p95_cost_per_task: float
    avg_response_time: float
    p95_response_time: float
    total_cost: float
    token_efficiency: float
    error_details: List[str] = field(default_factory=list)

@dataclass
class ContractEvaluation:
    """Evaluation of contract compliance."""
    passed: bool
    failures: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)

class LoadTester:
    """Performs load testing against AI endpoints."""
    
    def __init__(self, endpoint_url: str, auth_headers: Dict[str, str] = None):
        self.endpoint_url = endpoint_url
        self.auth_headers = auth_headers or {}
    
    async def single_request(self, session, query: str, timeout: float = 120.0) -> Tuple[bool, float, float, int]:
        """
        Make a single request and return (success, cost, response_time, tokens).
        
        Returns:
            Tuple of (success, estimated_cost, response_time_seconds, token_count)
        """
        start_time = time.time()
        
        try:
            # Mock implementation - replace with actual API call
            # In production, this would call your AI service endpoint
            await asyncio.sleep(0.1)  # Simulate network delay
            
            # Mock response data - replace with actual parsing
            response_time = time.time() - start_time
            success = True  # Parse from actual response
            estimated_cost = 0.045  # Parse from actual response or calculate
            token_count = 1500  # Parse from actual response
            
            return success, estimated_cost, response_time, token_count
            
        except Exception as e:
            response_time = time.time() - start_time
            print(f"Request failed: {e}")
            return False, 0.0, response_time, 0
    
    def load_sample_queries(self, queries_file: str) -> List[str]:
        """Load sample queries from JSON file."""
        try:
            with open(queries_file, 'r') as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                elif isinstance(data, dict) and 'queries' in data:
                    return data['queries']
                else:
                    raise ValueError("Queries file must contain a list or dict with 'queries' key")
        except Exception as e:
            print(f"Error loading queries from {queries_file}: {e}")
            return [
                "What are the key regulatory requirements for drug approval?",
                "Summarize the clinical trial results for this compound",
                "Compare the safety profiles of these two treatments"
            ]  # Fallback queries
    
    async def run_load_test(self, queries: List[str], request_count: int, 
                          concurrency: int, timeout: float) -> LoadTestResult:
        """Run the load test with specified parameters."""
        print(f"Starting load test: {request_count} requests, {concurrency} concurrent")
        
        # Cycle through queries to reach request_count
        test_queries = (queries * ((request_count // len(queries)) + 1))[:request_count]
        
        results = []
        
        # Use asyncio semaphore to limit concurrency
        semaphore = asyncio.Semaphore(concurrency)
        
        async def bounded_request(session, query):
            async with semaphore:
                return await self.single_request(session, query, timeout)
        
        # In a real implementation, you'd use aiohttp or similar
        # For now, we'll simulate with asyncio
        session = None  # Placeholder for actual session
        
        tasks = [bounded_request(session, query) for query in test_queries]
        
        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)
        except Exception as e:
            print(f"Load test failed: {e}")
            return LoadTestResult(
                requests_sent=request_count,
                requests_successful=0,
                requests_failed=request_count,
                success_rate=0.0,
                avg_cost_per_task=0.0,
                p95_cost_per_task=0.0,
                avg_response_time=0.0,
                p95_response_time=0.0,
                total_cost=0.0,
                token_efficiency=0.0,
                error_details=["Load test execution failed"]
            )
        
        # Process results
        successful_results = []
        failed_count = 0
        error_details = []
        
        for result in results:
            if isinstance(result, Exception):
                failed_count += 1
                error_details.append(str(result))
            else:
                success, cost, response_time, tokens = result
                if success:
                    successful_results.append({
                        'cost': cost,
                        'response_time': response_time,
                        'tokens': tokens
                    })
                else:
                    failed_count += 1
        
        # Calculate metrics
        success_count = len(successful_results)
        success_rate = success_count / request_count if request_count > 0 else 0
        
        if successful_results:
            costs = [r['cost'] for r in successful_results]
            response_times = [r['response_time'] for r in successful_results]
            tokens = [r['tokens'] for r in successful_results]
            
            avg_cost = statistics.mean(costs)
            p95_cost = statistics.quantiles(costs, n=20)[18] if len(costs) >= 20 else max(costs)
            avg_response_time = statistics.mean(response_times)
            p95_response_time = statistics.quantiles(response_times, n=20)[18] if len(response_times) >= 20 else max(response_times)
            total_cost = sum(costs)
            
            # Mock token efficiency calculation
            # In production: (business_value_produced) / (total_tokens_consumed)
            avg_tokens = statistics.mean(tokens) if tokens else 0
            token_efficiency = avg_cost / (avg_tokens / 1000) if avg_tokens > 0 else 0
        else:
            avg_cost = p95_cost = avg_response_time = p95_response_time = total_cost = token_efficiency = 0.0
        
        return LoadTestResult(
            requests_sent=request_count,
            requests_successful=success_count,
            requests_failed=failed_count,
            success_rate=success_rate,
            avg_cost_per_task=avg_cost,
            p95_cost_per_task=p95_cost,
            avg_response_time=avg_response_time,
            p95_response_time=p95_response_time,
            total_cost=total_cost,
            token_efficiency=token_efficiency,
            error_details=error_details[:10]  # Limit error details
        )

class DeploymentGate:
    """Evaluates deployment readiness based on cost and outcome contracts."""
    
    def __init__(self, contract_path: str):
        self.contract_path = contract_path
        self.contract = self.load_contract()
    
    def load_contract(self) -> Dict:
        """Load deployment contract from YAML file."""
        try:
            with open(self.contract_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading contract from {self.contract_path}: {e}")
            sys.exit(1)
    
    def evaluate_cost_contract(self, results: LoadTestResult) -> ContractEvaluation:
        """Evaluate cost contract compliance."""
        if 'cost_contract' not in self.contract:
            return ContractEvaluation(passed=True, warnings=["No cost contract defined"])
        
        cc = self.contract['cost_contract']
        failures = []
        warnings = []
        
        # Check hard ceiling
        max_cost = cc.get('max_cost_per_task_usd')
        if max_cost and results.avg_cost_per_task > max_cost:
            failures.append(
                f"HARD FAIL: Cost ${results.avg_cost_per_task:.3f} exceeds ceiling ${max_cost:.3f}"
            )
        
        # Check target with tolerance
        target_cost = cc.get('target_cost_per_task_usd')
        tolerance_pct = cc.get('tolerance_pct', 15) / 100
        
        if target_cost:
            delta = abs(results.avg_cost_per_task - target_cost) / target_cost
            if delta > tolerance_pct:
                if results.avg_cost_per_task > target_cost * (1 + tolerance_pct):
                    failures.append(
                        f"Cost ${results.avg_cost_per_task:.3f} exceeds target ${target_cost:.3f} "
                        f"by more than {tolerance_pct*100:.0f}%"
                    )
                else:
                    warnings.append(
                        f"Cost ${results.avg_cost_per_task:.3f} below target ${target_cost:.3f} "
                        f"by more than {tolerance_pct*100:.0f}% (unusually low)"
                    )
        
        # Check p95 cost
        if results.p95_cost_per_task > results.avg_cost_per_task * 2.0:
            warnings.append(
                f"p95 cost ${results.p95_cost_per_task:.3f} is >2x average cost "
                f"${results.avg_cost_per_task:.3f} - high variance"
            )
        
        return ContractEvaluation(
            passed=len(failures) == 0,
            failures=failures,
            warnings=warnings,
            metrics={
                'avg_cost_per_task': results.avg_cost_per_task,
                'target_cost_per_task': target_cost,
                'max_cost_per_task': max_cost,
                'cost_tolerance_pct': tolerance_pct * 100
            }
        )
    
    def evaluate_outcome_contract(self, results: LoadTestResult) -> ContractEvaluation:
        """Evaluate outcome contract compliance."""
        if 'outcome_contract' not in self.contract:
            return ContractEvaluation(passed=True, warnings=["No outcome contract defined"])
        
        oc = self.contract['outcome_contract']
        failures = []
        warnings = []
        
        # Check success rate
        min_success_rate = oc.get('min_success_rate_pct')
        if min_success_rate and results.success_rate * 100 < min_success_rate:
            failures.append(
                f"HARD FAIL: Success rate {results.success_rate*100:.1f}% "
                f"below minimum {min_success_rate}%"
            )
        
        target_success_rate = oc.get('target_success_rate_pct')
        if target_success_rate and results.success_rate * 100 < target_success_rate:
            warnings.append(
                f"Success rate {results.success_rate*100:.1f}% below target {target_success_rate}%"
            )
        
        # Check token efficiency
        min_token_efficiency = oc.get('min_token_efficiency')
        if min_token_efficiency and results.token_efficiency < min_token_efficiency:
            failures.append(
                f"Token efficiency {results.token_efficiency:.2f} "
                f"below minimum {min_token_efficiency:.2f}"
            )
        
        target_token_efficiency = oc.get('target_token_efficiency')
        if target_token_efficiency and results.token_efficiency < target_token_efficiency:
            warnings.append(
                f"Token efficiency {results.token_efficiency:.2f} below target {target_token_efficiency:.2f}"
            )
        
        return ContractEvaluation(
            passed=len(failures) == 0,
            failures=failures,
            warnings=warnings,
            metrics={
                'success_rate_pct': results.success_rate * 100,
                'token_efficiency': results.token_efficiency,
                'min_success_rate_pct': min_success_rate,
                'target_success_rate_pct': target_success_rate
            }
        )
    
    def handle_breach(self, cost_eval: ContractEvaluation, outcome_eval: ContractEvaluation):
        """Handle contract breach according to contract specifications."""
        if 'on_breach' not in self.contract:
            return
        
        breach_config = self.contract['on_breach']
        action = breach_config.get('action', 'warn')
        
        all_failures = cost_eval.failures + outcome_eval.failures
        
        if all_failures:
            print(f"\n{'='*60}")
            print("CONTRACT BREACH DETECTED")
            print(f"{'='*60}")
            
            for failure in all_failures:
                print(f"✗ {failure}")
            
            if action == 'block':
                print(f"\n🚫 DEPLOYMENT BLOCKED: {breach_config.get('block_reason', 'Contract breach')}")
                
                # Notify if configured
                notify_addresses = breach_config.get('notify', [])
                if notify_addresses:
                    print(f"📧 Notifications sent to: {', '.join(notify_addresses)}")
                
                sys.exit(1)
            
            elif action == 'warn':
                print(f"\n⚠️ WARNING: Contract breach detected but deployment allowed")
            
            elif action == 'notify':
                notify_addresses = breach_config.get('notify', [])
                print(f"📧 Notifications sent to: {', '.join(notify_addresses)}")

def print_results(results: LoadTestResult, cost_eval: ContractEvaluation, 
                 outcome_eval: ContractEvaluation):
    """Print formatted test results."""
    overall_passed = cost_eval.passed and outcome_eval.passed
    status = "✅ PASS" if overall_passed else "❌ FAIL"
    
    print(f"\n{'='*60}")
    print(f"DEPLOYMENT GATE RESULTS — {status}")
    print(f"{'='*60}")
    
    # Load test results
    print("Load Test Results:")
    print(f"  Requests sent:        {results.requests_sent}")
    print(f"  Successful:           {results.requests_successful}")
    print(f"  Failed:              {results.requests_failed}")
    print(f"  Success rate:        {results.success_rate:.1%}")
    print(f"  Avg cost per task:   ${results.avg_cost_per_task:.4f}")
    print(f"  p95 cost per task:   ${results.p95_cost_per_task:.4f}")
    print(f"  Avg response time:   {results.avg_response_time:.2f}s")
    print(f"  Token efficiency:    {results.token_efficiency:.2f}")
    print(f"  Total test cost:     ${results.total_cost:.2f}")
    
    # Contract evaluation
    print(f"\nCost Contract: {'✅ PASS' if cost_eval.passed else '❌ FAIL'}")
    for failure in cost_eval.failures:
        print(f"  ✗ {failure}")
    for warning in cost_eval.warnings:
        print(f"  ⚠ {warning}")
    
    print(f"\nOutcome Contract: {'✅ PASS' if outcome_eval.passed else '❌ FAIL'}")
    for failure in outcome_eval.failures:
        print(f"  ✗ {failure}")
    for warning in outcome_eval.warnings:
        print(f"  ⚠ {warning}")
    
    if results.error_details:
        print(f"\nError Details (first 5):")
        for error in results.error_details[:5]:
            print(f"  • {error}")

async def run_deployment_gate(contract_path: str, dry_run: bool = False, 
                            load_test_only: bool = False) -> int:
    """
    Run the deployment gate evaluation.
    
    Returns:
        0 if all tests pass, 1 if any test fails
    """
    gate = DeploymentGate(contract_path)
    
    print(f"Running deployment gate for: {gate.contract.get('name', 'Unnamed')}")
    print(f"Version: {gate.contract.get('version', 'Unknown')}")
    
    if dry_run:
        print("🔍 DRY RUN MODE - No actual deployment decisions will be made")
    
    # Get load test configuration
    load_config = gate.contract.get('load_test', {})
    request_count = load_config.get('request_count', 100)
    concurrency = load_config.get('concurrency', 5)
    timeout = load_config.get('timeout_seconds', 120)
    queries_file = load_config.get('sample_queries', 'sample_queries.json')
    
    # Mock endpoint - replace with actual endpoint
    endpoint_url = gate.contract.get('endpoint_url', 'http://localhost:8000/api/query')
    
    # Run load test
    tester = LoadTester(endpoint_url)
    queries = tester.load_sample_queries(queries_file)
    
    print(f"\nRunning load test with {len(queries)} sample queries...")
    results = await tester.run_load_test(queries, request_count, concurrency, timeout)
    
    if load_test_only:
        print_results(results, 
                     ContractEvaluation(passed=True), 
                     ContractEvaluation(passed=True))
        return 0
    
    # Evaluate contracts
    cost_eval = gate.evaluate_cost_contract(results)
    outcome_eval = gate.evaluate_outcome_contract(results)
    
    # Print results
    print_results(results, cost_eval, outcome_eval)
    
    # Handle breaches
    if not dry_run:
        gate.handle_breach(cost_eval, outcome_eval)
    
    # Return exit code
    return 0 if (cost_eval.passed and outcome_eval.passed) else 1

def create_sample_contract():
    """Create a sample contract file for reference."""
    sample = {
        'name': 'research-agent',
        'version': '1.3.2',
        'endpoint_url': 'https://api.yourcompany.com/ai/research',
        
        'cost_contract': {
            'target_cost_per_task_usd': 0.45,
            'tolerance_pct': 15,
            'max_cost_per_task_usd': 0.55
        },
        
        'outcome_contract': {
            'target_success_rate_pct': 88,
            'min_success_rate_pct': 80,
            'target_token_efficiency': 4.5,
            'min_token_efficiency': 2.0
        },
        
        'load_test': {
            'request_count': 100,
            'concurrency': 5,
            'sample_queries': 'sample_queries.json',
            'timeout_seconds': 120
        },
        
        'on_breach': {
            'action': 'block',
            'notify': ['team-lead@company.com', '#ai-deployments'],
            'block_reason': 'Cost or outcome contract breach — manual override required'
        }
    }
    
    with open('sample_contract.yaml', 'w') as f:
        yaml.dump(sample, f, default_flow_style=False, indent=2)
    
    print("✓ Created sample_contract.yaml")

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="AI Deployment Gate Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run full deployment gate
  python deployment_gate.py contract.yaml
  
  # Dry run (no actual blocking)
  python deployment_gate.py contract.yaml --dry-run
  
  # Load test only
  python deployment_gate.py contract.yaml --load-test-only
  
  # Create sample contract
  python deployment_gate.py --create-sample
        """
    )
    
    parser.add_argument("contract_path", nargs='?',
                       help="Path to deployment contract YAML file")
    parser.add_argument("--dry-run", action="store_true",
                       help="Run evaluation without taking action")
    parser.add_argument("--load-test-only", action="store_true", 
                       help="Run load test only, skip contract evaluation")
    parser.add_argument("--create-sample", action="store_true",
                       help="Create sample contract file")
    
    args = parser.parse_args()
    
    if args.create_sample:
        create_sample_contract()
        return
    
    if not args.contract_path:
        print("Error: contract_path required (unless using --create-sample)")
        parser.print_help()
        sys.exit(1)
    
    if not Path(args.contract_path).exists():
        print(f"Error: Contract file {args.contract_path} not found")
        sys.exit(1)
    
    # Run async deployment gate
    try:
        exit_code = asyncio.run(run_deployment_gate(
            args.contract_path, 
            dry_run=args.dry_run,
            load_test_only=args.load_test_only
        ))
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n⚠️ Deployment gate interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Deployment gate failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()