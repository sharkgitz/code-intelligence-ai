import os
from typing import Optional

class FileHandler:
    def detect_language(self, filename: str) -> str:
        """Detect programming language from file extension."""
        ext_to_lang = {
            '.py': 'python',
            '.js': 'javascript',
            '.jsx': 'javascript',
            '.ts': 'typescript',
            '.tsx': 'typescript',
            '.java': 'java',
            '.c': 'c',
            '.cpp': 'cpp',
            '.cc': 'cpp',
            '.h': 'c',
            '.hpp': 'cpp',
            '.go': 'go',
            '.rb': 'ruby',
            '.php': 'php',
            '.swift': 'swift',
            '.kt': 'kotlin',
            '.rs': 'rust',
            '.scala': 'scala',
            '.r': 'r',
            '.m': 'matlab',
            '.lua': 'lua',
            '.pl': 'perl',
            '.sh': 'bash',
            '.ps1': 'powershell',
        }
        
        ext = os.path.splitext(filename)[1].lower()
        return ext_to_lang.get(ext, 'unknown')
    
    def validate_file(self, filepath: str, max_size: int) -> tuple[bool, Optional[str]]:
        """Validate file for processing."""
        if not os.path.exists(filepath):
            return False, "File not found"
        
        file_size = os.path.getsize(filepath)
        if file_size > max_size:
            return False, f"File too large ({file_size} bytes > {max_size} bytes)"
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                f.read(100)  # Try to read first 100 chars
            return True, None
        except UnicodeDecodeError:
            return False, "File is not text or has encoding issues"
        except Exception as e:
            return False, str(e)