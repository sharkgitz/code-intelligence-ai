import re
from typing import Dict, Any

class CodeMetrics:
    def calculate(self, code: str, language: str) -> Dict[str, Any]:
        """Calculate various code metrics."""
        lines = code.split('\n')
        
        return {
            'total_lines': len(lines),
            'code_lines': self._count_code_lines(lines),
            'comment_lines': self._count_comment_lines(lines, language),
            'blank_lines': self._count_blank_lines(lines),
            'average_line_length': self._average_line_length(lines),
            'max_line_length': max(len(line) for line in lines) if lines else 0,
            'functions': self._count_functions(code, language),
            'classes': self._count_classes(code, language),
            'imports': self._count_imports(code, language),
        }
    
    def _count_code_lines(self, lines: list) -> int:
        """Count non-empty, non-comment lines."""
        return sum(1 for line in lines if line.strip() and not line.strip().startswith(('#', '//')))
    
    def _count_comment_lines(self, lines: list, language: str) -> int:
        """Count comment lines based on language."""
        comment_chars = {
            'python': '#',
            'javascript': '//',
            'java': '//',
            'c': '//',
            'cpp': '//',
            'go': '//',
            'ruby': '#',
            'php': '//',
        }
        
        comment_char = comment_chars.get(language, '#')
        return sum(1 for line in lines if line.strip().startswith(comment_char))
    
    def _count_blank_lines(self, lines: list) -> int:
        """Count blank lines."""
        return sum(1 for line in lines if not line.strip())
    
    def _average_line_length(self, lines: list) -> float:
        """Calculate average line length."""
        non_empty_lines = [line for line in lines if line.strip()]
        if not non_empty_lines:
            return 0
        return sum(len(line) for line in non_empty_lines) / len(non_empty_lines)
    
    def _count_functions(self, code: str, language: str) -> int:
        """Count functions/methods based on language."""
        patterns = {
            'python': r'def\s+\w+\s*KATEX_INLINE_OPEN',
            'javascript': r'function\s+\w+\s*KATEX_INLINE_OPEN|const\s+\w+\s*=\s*KATEX_INLINE_OPEN.*KATEX_INLINE_CLOSE\s*=>',
            'java': r'(public|private|protected)?\s*(static)?\s*\w+\s+\w+\s*KATEX_INLINE_OPEN',
            'c': r'\w+\s+\w+\s*KATEX_INLINE_OPEN',
            'cpp': r'\w+\s+\w+\s*KATEX_INLINE_OPEN',
            'go': r'func\s+\w+\s*KATEX_INLINE_OPEN',
            'ruby': r'def\s+\w+',
            'php': r'function\s+\w+\s*KATEX_INLINE_OPEN',
        }
        
        pattern = patterns.get(language, r'function|def|func')
        return len(re.findall(pattern, code))
    
    def _count_classes(self, code: str, language: str) -> int:
        """Count classes based on language."""
        patterns = {
            'python': r'class\s+\w+',
            'javascript': r'class\s+\w+',
            'java': r'class\s+\w+',
            'cpp': r'class\s+\w+',
            'ruby': r'class\s+\w+',
            'php': r'class\s+\w+',
        }
        
        pattern = patterns.get(language, r'class\s+\w+')
        return len(re.findall(pattern, code))
    
    def _count_imports(self, code: str, language: str) -> int:
        """Count import statements based on language."""
        patterns = {
            'python': r'import\s+\w+|from\s+\w+\s+import',
            'javascript': r'import\s+.*from|requireKATEX_INLINE_OPEN',
            'java': r'import\s+[\w.]+;',
            'go': r'import\s+KATEX_INLINE_OPEN',
            'ruby': r'require\s+',
            'php': r'use\s+[\w\```+;|require|include',
        }
        
        pattern = patterns.get(language, r'import|require|include')
        return len(re.findall(pattern, code))
    
    # Add to code_metrics.py
    def calculate_advanced_metrics(self, code: str, language: str) -> Dict:
        """Calculate advanced code metrics."""
        return {
            'halstead_complexity': self._calculate_halstead(code),
            'maintainability_index': self._calculate_maintainability(code),
            'technical_debt_ratio': self._calculate_tech_debt(code),
            'test_coverage_estimate': self._estimate_test_coverage(code),
            'design_pattern_usage': self._detect_design_patterns(code),
            'code_smells': self._detect_code_smells(code),
            'refactoring_suggestions': self._suggest_refactoring(code)
        }