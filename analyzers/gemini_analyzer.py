import google.generativeai as genai
import json
import re
from typing import Dict, Any, List
import time

class GeminiAnalyzer:
    def __init__(self, api_key: str):
        """Initialize Gemini with API key."""
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        self.last_request_time = 0
        self.request_delay = 1.0  # Delay between requests to respect rate limits
    
    def test_connection(self) -> bool:
        """Test if Gemini API is accessible."""
        try:
            response = self.model.generate_content("Hello, respond with 'OK'")
            return 'OK' in response.text
        except:
            return False
    
    def analyze_code(self, code: str, language: str, filename: str) -> Dict[str, Any]:
        """Perform comprehensive code analysis using Gemini."""
        
        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.request_delay:
            time.sleep(self.request_delay - time_since_last)
        
        # Truncate code if too long (Gemini has token limits)
        max_code_length = 10000
        if len(code) > max_code_length:
            code = code[:max_code_length] + "\n... [truncated]"
        
        prompt = self._create_analysis_prompt(code, language, filename)
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=4000,
                )
            )
            
            self.last_request_time = time.time()
            
            # Parse response
            analysis = self._parse_response(response.text)
            
            # Ensure all required fields are present
            return self._ensure_complete_analysis(analysis)
            
        except Exception as e:
            print(f"Gemini API error: {str(e)}")
            return self._get_fallback_analysis(code, language)
    
    def generate_fixed_code(self, code: str, issues: List[Dict], language: str) -> str:
        """Generate an automatically fixed version of the code."""
        
        # If no issues, return original code
        if not issues:
            return code
        
        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.request_delay:
            time.sleep(self.request_delay - time_since_last)
        
        # Prepare issues description for the prompt
        issues_description = "\n".join([
            f"- Line {issue.get('line', '?')}: {issue.get('issue', '')} - {issue.get('suggestion', '')}"
            for issue in issues[:10]  # Limit to top 10 issues for prompt brevity
        ])
        
        # Truncate code if too long
        max_code_length = 5000
        if len(code) > max_code_length:
            code_to_fix = code[:max_code_length] + "\n... [truncated]"
        else:
            code_to_fix = code
        
        prompt = f"""
You are a code fixing expert. Given the following {language} code with these identified issues:

Issues to fix:
{issues_description}

Original Code:
```{language}
{code_to_fix}
```

Generate a FIXED version of this code that:

1. Addresses all the issues mentioned
2. Maintains the original functionality
3. Follows best practices
4. Includes brief comments explaining major fixes

Return ONLY the fixed code, no explanations outside the code.
"""
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.2,  # Lower temperature for more consistent fixes
                    max_output_tokens=4000,
                )
            )
            
            self.last_request_time = time.time()
            
            # Extract code from response
            fixed_code = response.text
            
            # Remove markdown formatting if present
            if '```' in fixed_code:
                # Extract code between backticks
                parts = fixed_code.split('```')
                if len(parts) >= 3:
                    fixed_code = parts[1]
                    # Remove language identifier if present
                    if fixed_code.lower().startswith(language.lower()):
                        fixed_code = fixed_code[len(language):].lstrip()
            
            return fixed_code.strip()
            
        except Exception as e:
            print(f"Error generating fixed code: {e}")
            return code  # Return original if fixing fails

    def _create_analysis_prompt(self, code: str, language: str, filename: str) -> str:
        """Create a detailed prompt for Gemini."""
        return f"""
You are an expert code reviewer. Analyze the following {language} code from file '{filename}'.

Provide a comprehensive review in the following JSON format:
{{
    "overall_score": <float between 0-10>,
    "summary": "<brief summary of the code quality>",
    "readability": {{
        "score": <float between 0-10>,
        "issues": [
            {{
                "line": <line number or range>,
                "severity": "low|medium|high",
                "issue": "<description>",
                "suggestion": "<how to fix>"
            }}
        ]
    }},
    "bugs": [
        {{
            "line": <line number>,
            "severity": "low|medium|high|critical",
            "description": "<bug description>",
            "fix": "<suggested fix>"
        }}
    ],
    "performance": {{
        "score": <float between 0-10>,
        "bottlenecks": [
            {{
                "line": <line number>,
                "issue": "<performance issue>",
                "optimization": "<suggested optimization>"
            }}
        ]
    }},
    "security": {{
        "vulnerabilities": [
            {{
                "line": <line number>,
                "severity": "low|medium|high|critical",
                "type": "<vulnerability type>",
                "description": "<detailed description>",
                "remediation": "<how to fix>"
            }}
        ]
    }},
    "best_practices": {{
        "score": <float between 0-10>,
        "violations": [
            {{
                "line": <line number>,
                "practice": "<best practice violated>",
                "recommendation": "<recommendation>"
            }}
        ]
    }},
    "complexity": {{
        "cyclomatic_complexity": "<low|medium|high>",
        "cognitive_complexity": "<low|medium|high>",
        "suggestions": ["<suggestion1>", "<suggestion2>"]
    }},
    "documentation": {{
        "score": <float between 0-10>,
        "missing": ["<what documentation is missing>"],
        "suggestions": ["<documentation suggestions>"]
    }},
    "suggestions": [
        "<general improvement suggestion 1>",
        "<general improvement suggestion 2>",
        "<general improvement suggestion 3>"
    ],
    "positive_aspects": [
        "<what the code does well 1>",
        "<what the code does well 2>"
    ]
}}

Important:

1. Provide specific line numbers when possible
2. Be constructive and helpful
3. Prioritize critical issues
4. Acknowledge good practices
5. Provide actionable suggestions

Return ONLY valid JSON, no additional text.

Code to analyze:
{code}

Analyze thoroughly and return ONLY the JSON response.
"""

    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Gemini response to extract JSON."""
        try:
            # Try to extract JSON from the response
            json_text = response_text
            
            # Remove markdown code blocks if present
            if '```json' in json_text:
                json_text = json_text.split('```json')[1].split('```')[0]
            elif '```' in json_text:
                # Fallback for plain code blocks
                json_text = json_text.split('```')[1].split('```')[0]
            
            # Clean up the text
            json_text = json_text.strip()
            
            # Parse JSON
            return json.loads(json_text)
            
        except json.JSONDecodeError as e:
            print(f"Failed to parse Gemini response as JSON: {e}")
            print(f"Response text: {response_text[:500]}...")
            
            # Try to extract useful information even if JSON parsing fails
            return self._extract_insights_from_text(response_text)

    def _extract_insights_from_text(self, text: str) -> Dict[str, Any]:
        """Extract insights from plain text response if JSON parsing fails."""
        analysis = {
            "overall_score": 5.0,
            "summary": "Analysis completed with limited parsing.",
            "readability": {"score": 5.0, "issues": []},
            "bugs": [],
            "performance": {"score": 5.0, "bottlenecks": []},
            "security": {"vulnerabilities": []},
            "best_practices": {"score": 5.0, "violations": []},
            "complexity": {
                "cyclomatic_complexity": "medium",
                "cognitive_complexity": "medium",
                "suggestions": []
            },
            "documentation": {"score": 5.0, "missing": [], "suggestions": []},
            "suggestions": [],
            "positive_aspects": []
        }
        
        # Try to extract suggestions from text
        if "suggest" in text.lower():
            suggestions = re.findall(r'suggest[^.]*\.', text, re.IGNORECASE)
            analysis["suggestions"] = [s.strip() for s in suggestions[:5]]
        
        # Try to extract issues
        if "issue" in text.lower() or "problem" in text.lower():
            issues = re.findall(r'(?:issue|problem)[^.]*\.', text, re.IGNORECASE)
            for issue in issues[:5]:
                analysis["readability"]["issues"].append({
                    "line": 0,
                    "severity": "medium",
                    "issue": issue.strip(),
                    "suggestion": "Review this area"
                })
        
        # Extract any score mentioned
        scores = re.findall(r'(\d+(?:\.\d+)?)\s*(?:out of|\/)\s*10', text)
        if scores:
            analysis["overall_score"] = float(scores[0])
        
        return analysis

    def _ensure_complete_analysis(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Ensure all required fields are present and flatten issues for display."""
        
        # Default structure
        default = {
            "overall_score": 5.0,
            "summary": "Code analysis completed.",
            "readability": {"score": 5.0, "issues": []},
            "bugs": [],
            "performance": {"score": 5.0, "bottlenecks": []},
            "security": {"vulnerabilities": []},
            "best_practices": {"score": 5.0, "violations": []},
            "complexity": {
                "cyclomatic_complexity": "medium",
                "cognitive_complexity": "medium",
                "suggestions": []
            },
            "documentation": {"score": 5.0, "missing": [], "suggestions": []},
            "suggestions": [],
            "positive_aspects": [],
            "issues": [],  # Flattened list of all issues for easy display
        }
        
        # Merge with defaults
        for key, value in default.items():
            if key not in analysis:
                analysis[key] = value
            elif isinstance(value, dict) and isinstance(analysis[key], dict):
                for subkey, subvalue in value.items():
                    if subkey not in analysis[key]:
                        analysis[key][subkey] = subvalue
        
        # Create flattened issues list
        all_issues = []
        
        if 'readability' in analysis and 'issues' in analysis['readability']:
            for issue in analysis['readability']['issues']:
                all_issues.append({**issue, 'category': 'Readability'})
        
        if 'bugs' in analysis:
            for bug in analysis['bugs']:
                all_issues.append({
                    'category': 'Bug',
                    'line': bug.get('line', 0),
                    'severity': bug.get('severity', 'medium'),
                    'issue': bug.get('description', ''),
                    'suggestion': bug.get('fix', '')
                })
        
        if 'security' in analysis and 'vulnerabilities' in analysis['security']:
            for vuln in analysis['security']['vulnerabilities']:
                all_issues.append({
                    'category': 'Security',
                    'line': vuln.get('line', 0),
                    'severity': vuln.get('severity', 'high'),
                    'issue': vuln.get('description', ''),
                    'suggestion': vuln.get('remediation', '')
                })
        
        analysis['issues'] = all_issues
        
        return analysis

    def _get_fallback_analysis(self, code: str, language: str) -> Dict[str, Any]:
        """Provide basic analysis when Gemini is unavailable."""
        lines = code.split('\n')
        
        return {
            "overall_score": 6.0,
            "summary": "Basic analysis completed (Gemini unavailable).",
            "readability": {
                "score": 6.0,
                "issues": [
                    {
                        "line": i + 1,
                        "severity": "low",
                        "issue": "Line too long",
                        "suggestion": "Consider breaking into multiple lines"
                    }
                    for i, line in enumerate(lines) if len(line) > 100
                ]
            },
            "bugs": [],
            "performance": {"score": 6.0, "bottlenecks": []},
            "security": {"vulnerabilities": []},
            "best_practices": {"score": 6.0, "violations": []},
            "complexity": {
                "cyclomatic_complexity": "medium",
                "cognitive_complexity": "medium",
                "suggestions": ["Consider refactoring complex functions"]
            },
            "documentation": {
                "score": 5.0,
                "missing": ["Consider adding more comments"],
                "suggestions": ["Add docstrings to functions"]
            },
            "suggestions": [
                "Add more comments for clarity",
                "Consider breaking long functions into smaller ones",
                "Review variable naming conventions"
            ],
            "positive_aspects": ["Code is properly formatted"],
            "issues": []
        }