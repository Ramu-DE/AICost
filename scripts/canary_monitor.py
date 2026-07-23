#!/usr/bin/env python3
"""
Canary Monitoring for AI Cost and Quality
========================================

Monitors canary deployments for cost and quality regressions with automatic rollback.
Tracks cost-per-task and success rate for new AI feature versions before full rollout.

Usage:
    python canary_monitor.py --config canary_config.yaml --duration 24h
    python canary_monitor.py --baseline-cost 0.45 --canary-percent 5 --rollback-threshold 25
"""

import asyncio
import json
import time
import yaml
import argparse
import statistics
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
import random

@dataclass
class CanaryMetrics:
    """Metrics for canary deployment monitoring."""
    version: str
    costs: List[float] = field(default_factory=list)
    outcomes: List[bool] = field(default_factory=list)  # True=success, False=failure
    response_times: List[float] = field(default_factory=list)
    timestamps: List[datetime] = field(default_factory=list)
    
    @property
    def avg_cost(self) -> float:
        return statistics.mean(self.costs) if self.costs else 0.0
    
    @property
    def success_rate(self) -> float:
        return sum(self.outcomes) / len(self.outcomes) if self.outcomes else 0.0
    
    @property
    def avg_response_time(self) -> float:
        return statistics.mean(self.response_times) if self.response_times else 0.0
    
    @property
    def sample_count(self) -> int:
        return len(self.costs)

@dataclass
class RollbackDecision:
    """Decision about whether to rollback canary."""
    should_rollback: bool
    reason: str
    confidence: float  # 0.0-1.0
    supporting_data: Dict = field(default_factory=dict)

class CanaryMonitor:
    """Monitors canary deployments and makes rollback decisions."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.baseline_metrics = CanaryMetrics("baseline")
        self.canary_metrics = CanaryMetrics("canary")
        
        # Configuration
        self.canary_percent = config.get('canary_percent', 5.0)
        self.rollback_threshold_cost = config.get('rollback_threshold_cost_pct', 25.0) / 100
        self.rollback_threshold_quality = config.get('rollback_threshold_quality_pct', 10.0) / 100
        self.min_sample_size = config.get('min_sample_size', 50)
        self.monitoring_duration_hours = config.get('monitoring_duration_hours', 24)
        
        # Baseline expectations
        self.baseline_cost = config.get('baseline_cost_per_task', 0.45)
        self.baseline_success_rate = config.get('baseline_success_rate', 0.88)
        
        print(f"Canary Monitor initialized:")
        print(f"  Canary traffic: {self.canary_percent}%")
        print(f"  Cost rollback threshold: {self.rollback_threshold_cost*100}%")
        print(f"  Quality rollback threshold: {self.rollback_threshold_quality*100}%")
        print(f"  Monitoring duration: {self.monitoring_duration_hours}h")
    
    def route_request(self) -> str:
        """Route request to canary or baseline based on percentage."""
        return "canary" if random.random() < (self.canary_percent / 100) else "baseline"
    
    def record_result(self, version: str, cost: float, success: bool, 
                     response_time: float = 0.0):
        """Record a result for the specified version."""
        timestamp = datetime.now()
        
        if version == "canary":
            self.canary_metrics.costs.append(cost)
            self.canary_metrics.outcomes.append(success)
            self.canary_metrics.response_times.append(response_time)
            self.canary_metrics.timestamps.append(timestamp)
        else:
            self.baseline_metrics.costs.append(cost)
            self.baseline_metrics.outcomes.append(success)
            self.baseline_metrics.response_times.append(response_time)
            self.baseline_metrics.timestamps.append(timestamp)
    
    def evaluate_rollback_needed(self) -> RollbackDecision:
        """Evaluate whether canary should be rolled back."""
        
        # Need minimum sample size
        if self.canary_metrics.sample_count < self.min_sample_size:
            return RollbackDecision(
                should_rollback=False,
                reason=f"Insufficient canary samples ({self.canary_metrics.sample_count} < {self.min_sample_size})",
                confidence=0.0,
                supporting_data={"canary_samples": self.canary_metrics.sample_count}
            )
        
        # Cost regression check
        canary_cost = self.canary_metrics.avg_cost
        if self.baseline_metrics.costs:
            baseline_cost = self.baseline_metrics.avg_cost
        else:
            baseline_cost = self.baseline_cost
        
        cost_regression = (canary_cost - baseline_cost) / baseline_cost
        
        if cost_regression > self.rollback_threshold_cost:
            return RollbackDecision(
                should_rollback=True,
                reason=f"Cost regression {cost_regression*100:.1f}% exceeds {self.rollback_threshold_cost*100:.0f}% threshold",
                confidence=min(1.0, cost_regression / self.rollback_threshold_cost),
                supporting_data={
                    "canary_cost": canary_cost,
                    "baseline_cost": baseline_cost,
                    "regression_pct": cost_regression * 100
                }
            )
        
        # Quality regression check  
        canary_success_rate = self.canary_metrics.success_rate
        if self.baseline_metrics.outcomes:
            baseline_success_rate = self.baseline_metrics.success_rate
        else:
            baseline_success_rate = self.baseline_success_rate
        
        quality_regression = baseline_success_rate - canary_success_rate
        
        if quality_regression > self.rollback_threshold_quality:
            return RollbackDecision(
                should_rollback=True,
                reason=f"Quality regression {quality_regression*100:.1f}% exceeds {self.rollback_threshold_quality*100:.0f}% threshold",
                confidence=min(1.0, quality_regression / self.rollback_threshold_quality),
                supporting_data={
                    "canary_success_rate": canary_success_rate,
                    "baseline_success_rate": baseline_success_rate,
                    "regression_pct": quality_regression * 100
                }
            )
        
        # Check for hard ceiling breaches
        max_cost_ceiling = self.config.get('max_cost_ceiling', baseline_cost * 1.5)
        if canary_cost > max_cost_ceiling:
            return RollbackDecision(
                should_rollback=True,
                reason=f"Cost ${canary_cost:.3f} exceeds hard ceiling ${max_cost_ceiling:.3f}",
                confidence=1.0,
                supporting_data={
                    "canary_cost": canary_cost,
                    "max_ceiling": max_cost_ceiling
                }
            )
        
        min_success_floor = self.config.get('min_success_floor', 0.70)
        if canary_success_rate < min_success_floor:
            return RollbackDecision(
                should_rollback=True,
                reason=f"Success rate {canary_success_rate:.1%} below hard floor {min_success_floor:.1%}",
                confidence=1.0,
                supporting_data={
                    "canary_success_rate": canary_success_rate,
                    "min_floor": min_success_floor
                }
            )
        
        # All checks pass
        return RollbackDecision(
            should_rollback=False,
            reason=f"Canary healthy: cost regression {cost_regression*100:+.1f}%, quality regression {quality_regression*100:+.1f}%",
            confidence=1.0 - max(cost_regression / self.rollback_threshold_cost, 
                               quality_regression / self.rollback_threshold_quality),
            supporting_data={
                "canary_cost": canary_cost,
                "baseline_cost": baseline_cost,
                "canary_success_rate": canary_success_rate,
                "baseline_success_rate": baseline_success_rate
            }
        )
    
    def print_status(self):
        """Print current monitoring status."""
        print(f"\n{'='*60}")
        print(f"CANARY MONITORING STATUS — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        print(f"Baseline Metrics (n={self.baseline_metrics.sample_count}):")
        if self.baseline_metrics.costs:
            print(f"  Avg cost per task:  ${self.baseline_metrics.avg_cost:.4f}")
            print(f"  Success rate:       {self.baseline_metrics.success_rate:.1%}")
            print(f"  Avg response time:  {self.baseline_metrics.avg_response_time:.2f}s")
        else:
            print(f"  Using configured baseline: ${self.baseline_cost:.4f} cost, {self.baseline_success_rate:.1%} success")
        
        print(f"\nCanary Metrics (n={self.canary_metrics.sample_count}):")
        if self.canary_metrics.costs:
            print(f"  Avg cost per task:  ${self.canary_metrics.avg_cost:.4f}")
            print(f"  Success rate:       {self.canary_metrics.success_rate:.1%}")
            print(f"  Avg response time:  {self.canary_metrics.avg_response_time:.2f}s")
            
            # Calculate deltas
            baseline_cost = self.baseline_metrics.avg_cost if self.baseline_metrics.costs else self.baseline_cost
            baseline_success = self.baseline_metrics.success_rate if self.baseline_metrics.outcomes else self.baseline_success_rate
            
            cost_delta = (self.canary_metrics.avg_cost - baseline_cost) / baseline_cost * 100
            success_delta = (self.canary_metrics.success_rate - baseline_success) * 100
            
            print(f"  Cost delta:         {cost_delta:+.1f}%")
            print(f"  Success delta:      {success_delta:+.1f}%")
        else:
            print("  No canary data yet")
        
        # Rollback evaluation
        decision = self.evaluate_rollback_needed()
        status_emoji = "🚨" if decision.should_rollback else "✅"
        print(f"\n{status_emoji} Rollback Decision: {decision.reason}")
        if decision.should_rollback:
            print(f"   Confidence: {decision.confidence:.1%}")
            if decision.supporting_data:
                print("   Supporting data:")
                for key, value in decision.supporting_data.items():
                    if isinstance(value, float):
                        if 'rate' in key or 'pct' in key:
                            print(f"     {key}: {value:.1f}%")
                        else:
                            print(f"     {key}: {value:.4f}")
                    else:
                        print(f"     {key}: {value}")

class MockAIService:
    """Mock AI service to simulate canary vs baseline performance."""
    
    def __init__(self, baseline_cost: float = 0.45, baseline_success_rate: float = 0.88):
        self.baseline_cost = baseline_cost
        self.baseline_success_rate = baseline_success_rate
        
        # Simulate canary with slight regression
        self.canary_cost_multiplier = 1.15  # 15% cost increase
        self.canary_success_multiplier = 0.95  # 5% success rate decrease
    
    async def handle_request(self, version: str, query: str) -> Tuple[float, bool, float]:
        """
        Simulate handling a request and return (cost, success, response_time).
        
        Args:
            version: "baseline" or "canary"
            query: The query string (not used in simulation)
            
        Returns:
            Tuple of (cost, success, response_time)
        """
        # Simulate network delay
        await asyncio.sleep(random.uniform(0.05, 0.20))
        
        if version == "canary":
            # Canary version has slight regression
            base_cost = self.baseline_cost * self.canary_cost_multiplier
            base_success_prob = self.baseline_success_rate * self.canary_success_multiplier
        else:
            # Baseline version
            base_cost = self.baseline_cost
            base_success_prob = self.baseline_success_rate
        
        # Add some variance
        cost = base_cost * random.uniform(0.7, 1.3)
        success = random.random() < base_success_prob
        response_time = random.uniform(0.8, 2.5)
        
        return cost, success, response_time

async def simulate_traffic(monitor: CanaryMonitor, ai_service: MockAIService, 
                         duration_minutes: float, requests_per_minute: int = 10):
    """Simulate traffic for canary monitoring."""
    
    print(f"Simulating traffic for {duration_minutes:.1f} minutes at {requests_per_minute} req/min")
    
    start_time = time.time()
    end_time = start_time + (duration_minutes * 60)
    request_interval = 60.0 / requests_per_minute
    
    request_count = 0
    
    while time.time() < end_time:
        # Route request
        version = monitor.route_request()
        
        # Simulate request
        try:
            cost, success, response_time = await ai_service.handle_request(version, f"query_{request_count}")
            monitor.record_result(version, cost, success, response_time)
            
            request_count += 1
            
            # Check for rollback every 50 requests
            if request_count % 50 == 0:
                decision = monitor.evaluate_rollback_needed()
                if decision.should_rollback:
                    print(f"\n🚨 AUTOMATIC ROLLBACK TRIGGERED: {decision.reason}")
                    print(f"   After {request_count} requests ({time.time() - start_time:.1f}s)")
                    return False  # Rollback occurred
            
        except Exception as e:
            print(f"Request {request_count} failed: {e}")
        
        # Wait for next request
        await asyncio.sleep(request_interval)
    
    print(f"\nTraffic simulation complete: {request_count} requests processed")
    return True  # Completed without rollback

async def run_canary_monitoring(config_path: str, duration_hours: float = 24.0,
                              traffic_rate: int = 10, simulate: bool = False):
    """
    Run canary monitoring for specified duration.
    
    Args:
        config_path: Path to canary configuration YAML
        duration_hours: How long to monitor
        traffic_rate: Requests per minute for simulation
        simulate: Whether to use mock AI service
    """
    
    # Load configuration
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
    except Exception as e:
        print(f"Error loading config from {config_path}: {e}")
        return 1
    
    monitor = CanaryMonitor(config)
    
    if simulate:
        # Use mock service for demonstration
        ai_service = MockAIService(
            baseline_cost=config.get('baseline_cost_per_task', 0.45),
            baseline_success_rate=config.get('baseline_success_rate', 0.88)
        )
        
        # Run shorter simulation
        duration_minutes = min(duration_hours * 60, 5.0)  # Max 5 minutes for demo
        print(f"Running simulation for {duration_minutes:.1f} minutes...")
        
        # Start monitoring
        success = await simulate_traffic(monitor, ai_service, duration_minutes, traffic_rate)
        
        # Final status
        monitor.print_status()
        
        return 0 if success else 1
    
    else:
        # Production monitoring - would integrate with actual metrics collection
        print("Production monitoring mode not implemented - use --simulate for demo")
        print("In production, this would:")
        print("1. Connect to metrics collection system (CloudWatch, Prometheus, etc.)")
        print("2. Monitor actual canary vs baseline traffic")  
        print("3. Make rollback decisions based on real data")
        print("4. Trigger actual rollback via deployment system")
        return 0

def create_sample_config():
    """Create a sample canary configuration file."""
    sample_config = {
        'canary_percent': 5.0,
        'rollback_threshold_cost_pct': 25.0,
        'rollback_threshold_quality_pct': 10.0,
        'min_sample_size': 50,
        'monitoring_duration_hours': 24,
        
        'baseline_cost_per_task': 0.45,
        'baseline_success_rate': 0.88,
        'max_cost_ceiling': 0.65,
        'min_success_floor': 0.70,
        
        'metrics_collection': {
            'cloudwatch_namespace': 'AICost/Canary',
            'prometheus_endpoint': 'http://localhost:9090'
        },
        
        'rollback_actions': {
            'method': 'kubernetes_deployment',  # or 'lambda_alias', 'api_gateway'
            'namespace': 'ai-services',
            'deployment_name': 'research-agent'
        },
        
        'notifications': {
            'slack_webhook': 'https://hooks.slack.com/services/...',
            'email_addresses': ['team-lead@company.com'],
            'pagerduty_key': 'your-pagerduty-key'
        }
    }
    
    with open('canary_config.yaml', 'w') as f:
        yaml.dump(sample_config, f, default_flow_style=False, indent=2)
    
    print("✓ Created canary_config.yaml")

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="AI Canary Monitoring with Automatic Rollback",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run canary monitoring
  python canary_monitor.py --config canary_config.yaml --duration 24
  
  # Simulate canary monitoring (demo mode)
  python canary_monitor.py --config canary_config.yaml --simulate --duration 0.1
  
  # Create sample configuration
  python canary_monitor.py --create-sample
        """
    )
    
    parser.add_argument("--config", type=str,
                       help="Path to canary configuration YAML file")
    parser.add_argument("--duration", type=float, default=24.0,
                       help="Monitoring duration in hours (default: 24)")
    parser.add_argument("--traffic-rate", type=int, default=10,
                       help="Requests per minute for simulation (default: 10)")
    parser.add_argument("--simulate", action="store_true",
                       help="Use mock AI service for demonstration")
    parser.add_argument("--create-sample", action="store_true",
                       help="Create sample configuration file")
    
    args = parser.parse_args()
    
    if args.create_sample:
        create_sample_config()
        return
    
    if not args.config:
        print("Error: --config required (unless using --create-sample)")
        parser.print_help()
        sys.exit(1)
    
    if not Path(args.config).exists():
        print(f"Error: Config file {args.config} not found")
        sys.exit(1)
    
    # Run canary monitoring
    try:
        exit_code = asyncio.run(run_canary_monitoring(
            args.config, 
            args.duration, 
            args.traffic_rate,
            args.simulate
        ))
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n⚠️ Canary monitoring interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Canary monitoring failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()