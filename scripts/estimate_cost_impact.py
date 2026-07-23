#!/usr/bin/env python3
"""
AI Cost Impact Estimator for CI/CD Pipeline
==========================================

Estimates the cost impact of code changes that affect AI prompts, model calls, or agent logic.
Used in GitHub Actions / CI pipelines to flag cost regressions before deployment.

Usage:
    python estimate_cost_impact.py --base-commit abc123 --head-commit def456
    python estimate_cost_impact.py --diff-file changes.patch --threshold 0.25
    python estimate_cost_impact.py --file src/prompts.py --baseline-cost 150.0
"""

import ast
import re
import sys
import json
import argparse
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

# Current model pricing (per 1K tokens) as of July 2026
PRICE_PER_1K = {
    "claude-sonnet-4-5":  {"input": 0.003,  "output": 0.015},
    "claude-haiku-4-5":   {"input": 0.00025,"output": 0.00125},
    "claude-opus-4-5":    {"input": 0.015,  "output": 0.075},
    "nova-pro":           {"input": 0.0008, "output": 0.0032},
    "nova-lite":          {"input": 0.00006,"output": 0.00024},
    "nova-micro":         {"input": 0.000035,"output": 0.00014},
    "gpt-4o":             {"input": 0.0025, "output": 0.010},
    "gpt-4o-mini":        {"input": 0.00015,"output": 0.0006},
    "llama3-70b":         {"input": 0.00099,"output": 0.00099},
    "llama3-8b":          {"input": 0.00020,"output": 0.00020},
}

@dataclass
class PromptChange:
    """Represents a detected prompt or AI-related code change."""
    file_path: str
    line_number: int
    change_type: str  # "added", "removed", "modified"
    content: str
    estimated_tokens: int
    confidence: float  # 0.0-1.0, how confident we are this affects cost
    
@dataclass 
class CostImpact:
    """Represents the estimated cost impact of all changes."""
    baseline_monthly_cost: float
    estimated_new_cost: float
    delta_percent: float
    delta_dollars: float
    changes: List[PromptChange]
    risk_level: str  # "low", "medium", "high"

class AICodeAnalyzer:
    """Analyzes code changes for AI cost impact."""
    
    # Patterns that indicate AI-related code changes
    AI_PATTERNS = [
        # Prompt templates and strings
        r'system_prompt\s*[=:]',
        r'user_prompt\s*[=:]', 
        r'prompt_template\s*[=:]',
        r'messages\s*[=:].*role.*content',
        r'template\s*[=:].*\{.*\}',
        
        # Model configuration
        r'model\s*[=:]\s*["\']([^"\']+)["\']',
        r'model_name\s*[=:]',
        r'max_tokens\s*[=:]',
        r'temperature\s*[=:]',
        
        # Agent loop patterns
        r'for.*in.*range.*:.*llm',
        r'while.*:.*llm',
        r'retry.*llm',
        r'agent\.(run|invoke|call)',
        
        # Context window changes
        r'context_length\s*[=:]',
        r'chunk_size\s*[=:]',
        r'window_size\s*[=:]',
        
        # Tool calls
        r'tool\.(call|invoke)',
        r'function_calls?\s*[=:]',
    ]
    
    def __init__(self):
        self.prompt_patterns = [re.compile(p, re.IGNORECASE) for p in self.AI_PATTERNS]
    
    def estimate_tokens(self, text: str) -> int:
        """Rough token estimate: ~4 characters per token for English text."""
        if not text:
            return 0
        # More sophisticated estimation could use tiktoken library
        return max(1, len(text.strip()) // 4)
    
    def analyze_line(self, line: str, line_num: int, file_path: str) -> Optional[PromptChange]:
        """Analyze a single line of code for AI-related changes."""
        line_clean = line.strip()
        if not line_clean or line_clean.startswith('#'):
            return None
        
        # Check if line matches AI patterns
        confidence = 0.0
        for pattern in self.prompt_patterns:
            if pattern.search(line):
                confidence = max(confidence, 0.8)
        
        # Higher confidence for obvious prompt content
        if any(keyword in line.lower() for keyword in 
               ['prompt', 'message', 'system', 'assistant', 'user']):
            confidence = max(confidence, 0.9)
        
        # Lower confidence for imports and assignments
        if line.strip().startswith(('import', 'from')) or '=' not in line:
            confidence *= 0.3
            
        if confidence < 0.3:
            return None
        
        # Extract string literals that might be prompts
        string_matches = re.findall(r'["\']([^"\']{20,})["\']', line)
        total_chars = sum(len(s) for s in string_matches)
        
        if total_chars == 0:
            # Look for variable names that suggest prompts
            if any(word in line.lower() for word in ['prompt', 'template', 'message']):
                total_chars = 100  # Rough estimate for prompt variables
        
        estimated_tokens = self.estimate_tokens(line) + (total_chars // 4)
        
        change_type = "modified"  # Default, could be refined with more context
        
        return PromptChange(
            file_path=file_path,
            line_number=line_num,
            change_type=change_type,
            content=line_clean[:200] + "..." if len(line_clean) > 200 else line_clean,
            estimated_tokens=estimated_tokens,
            confidence=confidence
        )
    
    def analyze_diff(self, diff_text: str) -> List[PromptChange]:
        """Analyze a git diff for AI-related changes."""
        changes = []
        current_file = None
        line_num = 0
        
        for line in diff_text.split('\n'):
            if line.startswith('+++ b/'):
                current_file = line[6:]  # Remove '+++ b/' prefix
                line_num = 0
            elif line.startswith('@@'):
                # Parse line numbers from hunk header: @@ -old_start,old_count +new_start,new_count @@
                match = re.search(r'\+(\d+)', line)
                if match:
                    line_num = int(match.group(1))
            elif line.startswith('+') and not line.startswith('+++'):
                # This is an added line
                if current_file:
                    change = self.analyze_line(line[1:], line_num, current_file)
                    if change:
                        change.change_type = "added"
                        changes.append(change)
                line_num += 1
            elif line.startswith('-') and not line.startswith('---'):
                # This is a removed line
                if current_file:
                    change = self.analyze_line(line[1:], line_num, current_file)
                    if change:
                        change.change_type = "removed"
                        # Removed lines reduce cost (negative impact)
                        change.estimated_tokens *= -1
                        changes.append(change)
                # Don't increment line_num for removed lines
            elif not line.startswith(('-', '+', '@')):
                # Context line
                line_num += 1
        
        return changes
    
    def estimate_cost_impact(self, changes: List[PromptChange], 
                           baseline_cost: float,
                           monthly_volume: int = 1000) -> CostImpact:
        """Estimate the cost impact of the detected changes."""
        
        # Calculate token delta weighted by confidence
        total_token_delta = 0
        for change in changes:
            weighted_tokens = change.estimated_tokens * change.confidence
            total_token_delta += weighted_tokens
        
        # Estimate cost change
        # This is a rough heuristic - in practice you'd want more sophisticated modeling
        avg_price_per_1k = 0.005  # Rough average across models
        monthly_token_delta = total_token_delta * monthly_volume
        monthly_cost_delta = (monthly_token_delta / 1000) * avg_price_per_1k
        
        new_monthly_cost = baseline_cost + monthly_cost_delta
        delta_percent = (monthly_cost_delta / max(baseline_cost, 1)) * 100
        
        # Determine risk level
        if abs(delta_percent) < 10:
            risk_level = "low"
        elif abs(delta_percent) < 25:
            risk_level = "medium" 
        else:
            risk_level = "high"
        
        return CostImpact(
            baseline_monthly_cost=baseline_cost,
            estimated_new_cost=new_monthly_cost,
            delta_percent=delta_percent,
            delta_dollars=monthly_cost_delta,
            changes=changes,
            risk_level=risk_level
        )

def get_git_diff(base_commit: str, head_commit: str) -> str:
    """Get git diff between two commits."""
    try:
        result = subprocess.run(
            ["git", "diff", base_commit, head_commit],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error getting git diff: {e}")
        return ""

def load_baseline_cost(file_path: str = ".aicost_baseline.json") -> float:
    """Load baseline cost from file, or return default."""
    try:
        if Path(file_path).exists():
            with open(file_path, 'r') as f:
                data = json.load(f)
                return data.get("monthly_cost", 100.0)
    except Exception as e:
        print(f"Warning: Could not load baseline cost from {file_path}: {e}")
    
    # Default baseline if file doesn't exist
    return 100.0

def save_baseline_cost(cost: float, file_path: str = ".aicost_baseline.json"):
    """Save baseline cost to file."""
    try:
        data = {"monthly_cost": cost, "updated": str(Path(__file__).stat().st_mtime)}
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Warning: Could not save baseline cost to {file_path}: {e}")

def generate_comment(impact: CostImpact, threshold: float) -> str:
    """Generate GitHub comment or CI output."""
    delta_pct = impact.delta_percent
    
    # Determine status
    if impact.risk_level == "low":
        status = "✅ PASS"
        emoji = "✅"
    elif impact.risk_level == "medium":
        status = "⚠️ REVIEW REQUIRED"  
        emoji = "⚠️"
    else:
        status = "❌ HIGH RISK"
        emoji = "❌"
    
    lines = [
        f"## AI Cost Impact Analysis — {status}",
        f"",
        f"| Metric | Baseline | Estimated New | Delta |",
        f"|--------|----------|---------------|-------|",
        f"| Monthly cost | ${impact.baseline_monthly_cost:.2f} | ${impact.estimated_new_cost:.2f} | {delta_pct:+.1f}% |",
        f"| Dollar impact | — | — | ${impact.delta_dollars:+.2f}/month |",
        f"",
    ]
    
    if abs(delta_pct) > threshold * 100:
        lines.extend([
            f"{emoji} **Cost regression detected: {delta_pct:+.1f}% change exceeds {threshold*100:.0f}% threshold.**",
            "",
        ])
        
        if impact.risk_level == "high":
            lines.append("🚨 **HIGH RISK**: Tech lead approval required before merge.")
        else:
            lines.append("⚠️ **MEDIUM RISK**: Consider review before merge.")
        lines.append("")
    
    if impact.changes:
        lines.extend(["**AI-related changes detected:**", ""])
        
        # Show top 5 changes by estimated impact
        sorted_changes = sorted(impact.changes, 
                              key=lambda x: abs(x.estimated_tokens * x.confidence), 
                              reverse=True)
        
        for change in sorted_changes[:5]:
            impact_tokens = int(change.estimated_tokens * change.confidence)
            sign = "+" if impact_tokens > 0 else ""
            confidence_pct = int(change.confidence * 100)
            
            lines.append(
                f"- `{change.file_path}:{change.line_number}`: "
                f"{sign}{impact_tokens} tokens ({confidence_pct}% confidence)"
            )
            lines.append(f"  ```{change.content[:100]}{'...' if len(change.content) > 100 else ''}```")
        
        if len(sorted_changes) > 5:
            lines.append(f"- ... and {len(sorted_changes) - 5} more changes")
    
    lines.extend([
        "",
        "---",
        f"*Generated by AICost Framework • Threshold: {threshold*100:.0f}% • Risk: {impact.risk_level.upper()}*"
    ])
    
    return '\n'.join(lines)

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Estimate AI cost impact of code changes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze commits in CI
  python estimate_cost_impact.py --base-commit $CI_BASE_SHA --head-commit $CI_HEAD_SHA
  
  # Analyze local changes  
  python estimate_cost_impact.py --base-commit HEAD~1 --head-commit HEAD
  
  # Analyze diff file
  git diff > changes.patch
  python estimate_cost_impact.py --diff-file changes.patch
  
  # Set custom baseline and threshold
  python estimate_cost_impact.py --baseline-cost 500 --threshold 0.15 --base-commit abc123 --head-commit def456
        """
    )
    
    parser.add_argument("--base-commit", type=str,
                       help="Base commit to compare against")
    parser.add_argument("--head-commit", type=str, 
                       help="Head commit with changes")
    parser.add_argument("--diff-file", type=str,
                       help="Path to diff file instead of git commits")
    parser.add_argument("--baseline-cost", type=float,
                       help="Baseline monthly cost (default: load from .aicost_baseline.json)")
    parser.add_argument("--threshold", type=float, default=0.20,
                       help="Cost change threshold to trigger alert (default: 0.20 = 20%%)")
    parser.add_argument("--monthly-volume", type=int, default=1000,
                       help="Estimated monthly request volume (default: 1000)")
    parser.add_argument("--output", choices=["stdout", "github-comment", "json"], 
                       default="stdout",
                       help="Output format")
    parser.add_argument("--save-baseline", action="store_true",
                       help="Save the baseline cost for future runs")
    
    args = parser.parse_args()
    
    # Get baseline cost
    if args.baseline_cost:
        baseline_cost = args.baseline_cost
    else:
        baseline_cost = load_baseline_cost()
    
    # Get diff text
    diff_text = ""
    if args.diff_file:
        try:
            with open(args.diff_file, 'r') as f:
                diff_text = f.read()
        except Exception as e:
            print(f"Error reading diff file {args.diff_file}: {e}")
            sys.exit(1)
    elif args.base_commit and args.head_commit:
        diff_text = get_git_diff(args.base_commit, args.head_commit)
    else:
        print("Error: Must provide either --diff-file or both --base-commit and --head-commit")
        parser.print_help()
        sys.exit(1)
    
    if not diff_text.strip():
        print("No changes detected or empty diff.")
        if args.output == "json":
            print(json.dumps({"status": "no_changes", "impact": None}))
        sys.exit(0)
    
    # Analyze changes
    analyzer = AICodeAnalyzer()
    changes = analyzer.analyze_diff(diff_text)
    impact = analyzer.estimate_cost_impact(changes, baseline_cost, args.monthly_volume)
    
    # Save baseline if requested
    if args.save_baseline:
        save_baseline_cost(baseline_cost)
    
    # Generate output
    if args.output == "json":
        output = {
            "status": "analyzed",
            "impact": {
                "baseline_cost": impact.baseline_monthly_cost,
                "estimated_cost": impact.estimated_new_cost, 
                "delta_percent": impact.delta_percent,
                "delta_dollars": impact.delta_dollars,
                "risk_level": impact.risk_level,
                "changes_count": len(impact.changes)
            },
            "threshold_breached": abs(impact.delta_percent) > args.threshold * 100
        }
        print(json.dumps(output, indent=2))
    
    elif args.output == "github-comment":
        comment = generate_comment(impact, args.threshold)
        with open("cost-impact-comment.md", "w") as f:
            f.write(comment)
        print("✓ GitHub comment written to cost-impact-comment.md")
    
    else:  # stdout
        comment = generate_comment(impact, args.threshold)
        print(comment)
    
    # Exit with error code if threshold breached (for CI)
    delta = abs(impact.delta_percent) / 100
    exit_code = 1 if delta > args.threshold else 0
    
    if exit_code == 1 and args.output == "stdout":
        print(f"\n❌ Cost threshold breached: {delta*100:.1f}% > {args.threshold*100:.0f}%")
    
    sys.exit(exit_code)

if __name__ == "__main__":
    main()