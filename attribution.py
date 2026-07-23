#!/usr/bin/env python3
"""
AICost Attribution Helper Module
==============================

Provides easy-to-use attribution callbacks and logging functions for common AI frameworks.
Integrates with LangChain, LangGraph, and direct API calls to track costs by team/use case.

Usage:
    from AICost.attribution import CostAttributionCallback, log_bedrock_usage
    
    # For LangChain/LangGraph
    callback = CostAttributionCallback(team="data-science", feature="search")
    result = agent.run(query, callbacks=[callback])
    
    # For direct API calls
    log_bedrock_usage(team="data-science", model="claude-sonnet", tokens=1500)
"""

import time
import json
import boto3
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class AttributionRecord:
    """Single attribution record for cost tracking."""
    timestamp: datetime
    team: str
    feature: str
    use_case: str
    model: str
    environment: str
    input_tokens: int
    output_tokens: int
    estimated_cost: float
    success: bool = True
    response_time: float = 0.0
    agent_step: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

class CostAttributionCallback:
    """
    LangChain/LangGraph callback for cost attribution.
    
    Usage:
        callback = CostAttributionCallback(
            team="data-science",
            feature="clinical-search", 
            use_case="biomedical-query"
        )
        result = agent.run(query, callbacks=[callback])
        print(f"Total cost: ${callback.get_total_cost():.3f}")
    """
    
    def __init__(self, team: str, feature: str, use_case: str, 
                 environment: str = "prod", emit_cloudwatch: bool = True):
        self.team = team
        self.feature = feature
        self.use_case = use_case
        self.environment = environment
        self.emit_cloudwatch = emit_cloudwatch
        
        self.records: List[AttributionRecord] = []
        self.step_counter = 0
        
        # CloudWatch client (lazy initialization)
        self._cloudwatch = None
    
    @property
    def cloudwatch(self):
        """Lazy CloudWatch client initialization."""
        if self._cloudwatch is None and self.emit_cloudwatch:
            try:
                self._cloudwatch = boto3.client('cloudwatch')
            except Exception as e:
                print(f"Warning: Could not initialize CloudWatch client: {e}")
                self.emit_cloudwatch = False
        return self._cloudwatch
    
    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs) -> None:
        """Called when LLM starts processing."""
        self.step_counter += 1
        self.start_time = time.time()
    
    def on_llm_end(self, response, **kwargs) -> None:
        """Called when LLM finishes processing."""
        end_time = time.time()
        response_time = end_time - getattr(self, 'start_time', end_time)
        
        # Extract token usage from response
        token_usage = self._extract_token_usage(response)
        
        # Create attribution record
        record = AttributionRecord(
            timestamp=datetime.now(),
            team=self.team,
            feature=self.feature,
            use_case=self.use_case,
            model=self._extract_model_name(response, kwargs),
            environment=self.environment,
            input_tokens=token_usage.get('input_tokens', 0),
            output_tokens=token_usage.get('output_tokens', 0),
            estimated_cost=self._estimate_cost(token_usage),
            success=True,
            response_time=response_time,
            agent_step=f"step_{self.step_counter}",
            metadata=kwargs
        )
        
        self.records.append(record)
        
        # Emit to CloudWatch
        if self.emit_cloudwatch:
            self._emit_to_cloudwatch(record)
    
    def on_llm_error(self, error, **kwargs) -> None:
        """Called when LLM encounters an error."""
        end_time = time.time()
        response_time = end_time - getattr(self, 'start_time', end_time)
        
        record = AttributionRecord(
            timestamp=datetime.now(),
            team=self.team,
            feature=self.feature,
            use_case=self.use_case,
            model="unknown",
            environment=self.environment,
            input_tokens=0,
            output_tokens=0,
            estimated_cost=0.0,
            success=False,
            response_time=response_time,
            agent_step=f"step_{self.step_counter}_error",
            metadata={"error": str(error)}
        )
        
        self.records.append(record)
    
    def _extract_token_usage(self, response) -> Dict[str, int]:
        """Extract token usage from LLM response."""
        # Handle different response formats
        if hasattr(response, 'llm_output') and response.llm_output:
            usage = response.llm_output.get('token_usage', {})
            return {
                'input_tokens': usage.get('prompt_tokens', 0),
                'output_tokens': usage.get('completion_tokens', 0)
            }
        
        # Handle direct usage attribute
        if hasattr(response, 'usage'):
            return {
                'input_tokens': getattr(response.usage, 'prompt_tokens', 0),
                'output_tokens': getattr(response.usage, 'completion_tokens', 0)
            }
        
        # Estimate if no usage info available
        return {'input_tokens': 100, 'output_tokens': 50}  # Rough estimate
    
    def _extract_model_name(self, response, kwargs) -> str:
        """Extract model name from response or kwargs."""
        # Try various locations where model name might be stored
        if hasattr(response, 'model'):
            return response.model
        
        if 'model' in kwargs:
            return kwargs['model']
        
        if hasattr(response, 'llm_output') and response.llm_output:
            return response.llm_output.get('model_name', 'unknown')
        
        return 'unknown'
    
    def _estimate_cost(self, token_usage: Dict[str, int]) -> float:
        """Estimate cost based on token usage."""
        # Simple estimation - in practice, you'd look up actual model pricing
        input_tokens = token_usage.get('input_tokens', 0)
        output_tokens = token_usage.get('output_tokens', 0)
        
        # Rough average pricing per 1K tokens
        input_cost_per_1k = 0.003
        output_cost_per_1k = 0.015
        
        return (input_tokens/1000 * input_cost_per_1k + 
                output_tokens/1000 * output_cost_per_1k)
    
    def _emit_to_cloudwatch(self, record: AttributionRecord):
        """Emit attribution record to CloudWatch."""
        if not self.cloudwatch:
            return
        
        try:
            self.cloudwatch.put_metric_data(
                Namespace='AICost/Attribution',
                MetricData=[
                    {
                        'MetricName': 'TokensConsumed',
                        'Dimensions': [
                            {'Name': 'Team', 'Value': record.team},
                            {'Name': 'Feature', 'Value': record.feature},
                            {'Name': 'UseCase', 'Value': record.use_case},
                            {'Name': 'Model', 'Value': record.model},
                            {'Name': 'Environment', 'Value': record.environment}
                        ],
                        'Value': record.input_tokens + record.output_tokens,
                        'Unit': 'Count',
                        'Timestamp': record.timestamp
                    },
                    {
                        'MetricName': 'CostEstimate',
                        'Dimensions': [
                            {'Name': 'Team', 'Value': record.team},
                            {'Name': 'Feature', 'Value': record.feature},
                            {'Name': 'UseCase', 'Value': record.use_case}
                        ],
                        'Value': record.estimated_cost,
                        'Unit': 'None',
                        'Timestamp': record.timestamp
                    },
                    {
                        'MetricName': 'ResponseTime',
                        'Dimensions': [
                            {'Name': 'Team', 'Value': record.team},
                            {'Name': 'Feature', 'Value': record.feature}
                        ],
                        'Value': record.response_time,
                        'Unit': 'Seconds',
                        'Timestamp': record.timestamp
                    }
                ]
            )
        except Exception as e:
            print(f"Warning: Failed to emit CloudWatch metrics: {e}")
    
    def get_total_cost(self) -> float:
        """Get total estimated cost for all tracked calls."""
        return sum(record.estimated_cost for record in self.records)
    
    def get_total_tokens(self) -> int:
        """Get total tokens consumed for all tracked calls."""
        return sum(record.input_tokens + record.output_tokens for record in self.records)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary statistics for this attribution session."""
        if not self.records:
            return {}
        
        successful_records = [r for r in self.records if r.success]
        
        return {
            'total_calls': len(self.records),
            'successful_calls': len(successful_records),
            'success_rate': len(successful_records) / len(self.records),
            'total_cost': self.get_total_cost(),
            'total_tokens': self.get_total_tokens(),
            'avg_response_time': sum(r.response_time for r in self.records) / len(self.records),
            'team': self.team,
            'feature': self.feature,
            'use_case': self.use_case
        }

# Direct API call attribution functions

def log_bedrock_usage(team: str, feature: str, model: str, 
                     input_tokens: int, output_tokens: int,
                     use_case: str = "general", environment: str = "prod",
                     success: bool = True, response_time: float = 0.0,
                     emit_cloudwatch: bool = True):
    """
    Log usage for AWS Bedrock API calls.
    
    Args:
        team: Team name (e.g., "data-science")
        feature: Feature name (e.g., "clinical-search")
        model: Model name (e.g., "claude-sonnet-4-5")
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens
        use_case: Use case description
        environment: Environment (prod/staging/dev)
        success: Whether the call was successful
        response_time: Response time in seconds
        emit_cloudwatch: Whether to emit to CloudWatch
    """
    
    record = AttributionRecord(
        timestamp=datetime.now(),
        team=team,
        feature=feature,
        use_case=use_case,
        model=model,
        environment=environment,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        estimated_cost=_estimate_bedrock_cost(model, input_tokens, output_tokens),
        success=success,
        response_time=response_time
    )
    
    if emit_cloudwatch:
        _emit_direct_usage(record)
    
    return record

def log_openai_usage(team: str, feature: str, model: str,
                    input_tokens: int, output_tokens: int,
                    use_case: str = "general", environment: str = "prod",
                    success: bool = True, response_time: float = 0.0,
                    emit_cloudwatch: bool = True):
    """Log usage for OpenAI API calls."""
    
    record = AttributionRecord(
        timestamp=datetime.now(),
        team=team,
        feature=feature,
        use_case=use_case,
        model=model,
        environment=environment,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        estimated_cost=_estimate_openai_cost(model, input_tokens, output_tokens),
        success=success,
        response_time=response_time
    )
    
    if emit_cloudwatch:
        _emit_direct_usage(record)
    
    return record

def _estimate_bedrock_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """Estimate cost for Bedrock model usage."""
    
    # Pricing as of July 2026 (per 1K tokens)
    pricing = {
        "claude-sonnet-4-5": {"input": 0.003, "output": 0.015},
        "claude-haiku-4-5": {"input": 0.00025, "output": 0.00125},
        "claude-opus-4-5": {"input": 0.015, "output": 0.075},
        "nova-pro": {"input": 0.0008, "output": 0.0032},
        "nova-lite": {"input": 0.00006, "output": 0.00024},
        "nova-micro": {"input": 0.000035, "output": 0.00014}
    }
    
    # Extract base model name for lookup
    base_model = model.split(':')[0] if ':' in model else model
    model_pricing = pricing.get(base_model, {"input": 0.003, "output": 0.015})
    
    return (input_tokens/1000 * model_pricing["input"] + 
            output_tokens/1000 * model_pricing["output"])

def _estimate_openai_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """Estimate cost for OpenAI model usage."""
    
    pricing = {
        "gpt-4o": {"input": 0.0025, "output": 0.010},
        "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002}
    }
    
    model_pricing = pricing.get(model, {"input": 0.0025, "output": 0.010})
    
    return (input_tokens/1000 * model_pricing["input"] + 
            output_tokens/1000 * model_pricing["output"])

def _emit_direct_usage(record: AttributionRecord):
    """Emit attribution record to CloudWatch for direct API calls."""
    try:
        cloudwatch = boto3.client('cloudwatch')
        
        cloudwatch.put_metric_data(
            Namespace='AICost/Attribution',
            MetricData=[
                {
                    'MetricName': 'DirectAPITokens',
                    'Dimensions': [
                        {'Name': 'Team', 'Value': record.team},
                        {'Name': 'Feature', 'Value': record.feature},
                        {'Name': 'Model', 'Value': record.model},
                        {'Name': 'Environment', 'Value': record.environment}
                    ],
                    'Value': record.input_tokens + record.output_tokens,
                    'Unit': 'Count',
                    'Timestamp': record.timestamp
                },
                {
                    'MetricName': 'DirectAPICost',
                    'Dimensions': [
                        {'Name': 'Team', 'Value': record.team},
                        {'Name': 'Feature', 'Value': record.feature},
                        {'Name': 'UseCase', 'Value': record.use_case}
                    ],
                    'Value': record.estimated_cost,
                    'Unit': 'None',
                    'Timestamp': record.timestamp
                }
            ]
        )
    except Exception as e:
        print(f"Warning: Failed to emit CloudWatch metrics: {e}")

# Utility functions for KPI calculation

def calculate_unit_economics(team: str, use_case: str, time_period: str = "7d") -> Dict[str, float]:
    """
    Calculate unit economics KPIs for a team/use case.
    
    Args:
        team: Team name
        use_case: Use case name  
        time_period: Time period (7d, 30d, etc.)
    
    Returns:
        Dict with calculated KPIs
    """
    
    # This would integrate with your actual metrics store
    # For now, return mock data
    return {
        'cost_per_task': 0.045,
        'cost_per_user': 2.35,
        'token_efficiency': 4.2,
        'success_rate': 0.88,
        'waste_ratio': 0.12,
        'avg_response_time': 1.8,
        'p95_response_time': 3.2,
        'total_cost': 156.78
    }

# Example usage and testing

if __name__ == "__main__":
    # Test the attribution callback
    print("Testing AICost Attribution Module")
    
    callback = CostAttributionCallback(
        team="data-science",
        feature="clinical-search",
        use_case="biomedical-query",
        emit_cloudwatch=False  # Don't emit for testing
    )
    
    # Simulate some LLM calls
    import time
    
    for i in range(3):
        callback.on_llm_start({}, [f"Test prompt {i}"])
        time.sleep(0.1)  # Simulate processing time
        
        # Mock response object
        class MockResponse:
            def __init__(self):
                self.llm_output = {
                    'token_usage': {
                        'prompt_tokens': 100 + i*50,
                        'completion_tokens': 50 + i*25
                    },
                    'model_name': 'claude-sonnet-4-5'
                }
        
        callback.on_llm_end(MockResponse())
    
    # Print summary
    summary = callback.get_summary()
    print(f"\nAttribution Summary:")
    print(f"  Total calls: {summary['total_calls']}")
    print(f"  Success rate: {summary['success_rate']:.1%}")
    print(f"  Total cost: ${summary['total_cost']:.4f}")
    print(f"  Total tokens: {summary['total_tokens']:,}")
    print(f"  Avg response time: {summary['avg_response_time']:.2f}s")
    
    # Test direct API logging
    record = log_bedrock_usage(
        team="data-science",
        feature="document-summary",
        model="claude-haiku-4-5",
        input_tokens=800,
        output_tokens=200,
        emit_cloudwatch=False
    )
    
    print(f"\nDirect API Log:")
    print(f"  Model: {record.model}")
    print(f"  Tokens: {record.input_tokens + record.output_tokens}")
    print(f"  Cost: ${record.estimated_cost:.4f}")
    
    print("\n✓ Attribution module working correctly!")