from typing import Dict, Any

class ReportGenerator:
    def to_markdown(self, review: Dict[str, Any]) -> str:
        """Convert review to Markdown format."""
        md = f"""# Code Review Report

## File Information
- **Filename**: {review.get('filename', 'Unknown')}
- **Language**: {review.get('language', 'Unknown')}
- **Timestamp**: {review.get('timestamp', 'Unknown')}
- **Overall Score**: {review.get('overall_score', 0):.1f}/10

## Summary
{review.get('summary', 'No summary available.')}

## Code Metrics
"""
        
        if 'metrics' in review:
            metrics = review['metrics']
            md += f"""- Total Lines: {metrics.get('total_lines', 0)}
- Code Lines: {metrics.get('code_lines', 0)}
- Comment Lines: {metrics.get('comment_lines', 0)}
- Functions: {metrics.get('functions', 0)}
- Classes: {metrics.get('classes', 0)}
"""
        
        if 'analysis' in review:
            analysis = review['analysis']
            
            # Readability
            if 'readability' in analysis:
                md += f"\n## Readability (Score: {analysis['readability'].get('score', 0):.1f}/10)\n"
                for issue in analysis['readability'].get('issues', []):
                    md += f"- **Line {issue.get('line', '?')}** [{issue.get('severity', 'info')}]: {issue.get('issue', '')}\n"
                    md += f"  - Suggestion: {issue.get('suggestion', '')}\n"
            
            # Bugs
            if 'bugs' in analysis and analysis['bugs']:
                md += f"\n## Potential Bugs\n"
                for bug in analysis['bugs']:
                    md += f"- **Line {bug.get('line', '?')}** [{bug.get('severity', 'medium')}]: {bug.get('description', '')}\n"
                    md += f"  - Fix: {bug.get('fix', '')}\n"
            
            # Security
            if 'security' in analysis and analysis['security'].get('vulnerabilities'):
                md += f"\n## Security Vulnerabilities\n"
                for vuln in analysis['security']['vulnerabilities']:
                    md += f"- **Line {vuln.get('line', '?')}** [{vuln.get('severity', 'high')}]: {vuln.get('type', '')}\n"
                    md += f"  - {vuln.get('description', '')}\n"
                    md += f"  - Remediation: {vuln.get('remediation', '')}\n"
            
            # Performance
            if 'performance' in analysis:
                md += f"\n## Performance (Score: {analysis['performance'].get('score', 0):.1f}/10)\n"
                for bottleneck in analysis['performance'].get('bottlenecks', []):
                    md += f"- **Line {bottleneck.get('line', '?')}**: {bottleneck.get('issue', '')}\n"
                    md += f"  - Optimization: {bottleneck.get('optimization', '')}\n"
            
            # Best Practices
            if 'best_practices' in analysis:
                md += f"\n## Best Practices (Score: {analysis['best_practices'].get('score', 0):.1f}/10)\n"
                for violation in analysis['best_practices'].get('violations', []):
                    md += f"- **Line {violation.get('line', '?')}**: {violation.get('practice', '')}\n"
                    md += f"  - Recommendation: {violation.get('recommendation', '')}\n"
            
            # Suggestions
            if 'suggestions' in analysis and analysis['suggestions']:
                md += f"\n## Improvement Suggestions\n"
                for suggestion in analysis['suggestions']:
                    md += f"- {suggestion}\n"
            
            # Positive Aspects
            if 'positive_aspects' in analysis and analysis['positive_aspects']:
                md += f"\n## Positive Aspects\n"
                for aspect in analysis['positive_aspects']:
                    md += f"- ✅ {aspect}\n"
        
        return md