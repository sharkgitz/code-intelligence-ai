from difflib import SequenceMatcher
import hashlib
from typing import Dict, List, Tuple  # ← Make sure this line is here
from datetime import datetime
import re
import json
import os

class SimilarityChecker:
    def __init__(self):
        self.code_database = {}
    
    def calculate_similarity(self, code1: str, code2: str) -> float:
        """Calculate similarity percentage between two code samples."""
        # Normalize code (remove comments, whitespace)
        norm1 = self._normalize_code(code1)
        norm2 = self._normalize_code(code2)
        
        # Calculate similarity
        return SequenceMatcher(None, norm1, norm2).ratio() * 100
    
    def _normalize_code(self, code: str) -> str:
        """Normalize code for comparison."""
        lines = []
        for line in code.split('\n'):
            line = line.strip()
            if line and not line.startswith(('#', '//', '/*')):
                lines.append(line)
        return '\n'.join(lines)
    
    def find_duplicates(self, code: str) -> List[Dict]:
        """Find similar code in database."""
        code_hash = hashlib.md5(self._normalize_code(code).encode()).hexdigest()
        
        similar = []
        for stored_hash, stored_code in self.code_database.items():
            if stored_hash != code_hash:
                similarity = self.calculate_similarity(code, stored_code['code'])
                if similarity > 70:  # 70% threshold
                    similar.append({
                        'file': stored_code['filename'],
                        'similarity': similarity,
                        'timestamp': stored_code['timestamp']
                    })
        
        return sorted(similar, key=lambda x: x['similarity'], reverse=True)