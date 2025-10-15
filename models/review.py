import json
import sqlite3
from datetime import datetime
from typing import Dict, Any, List, Optional

class ReviewDatabase:
    def __init__(self, db_path: str = 'reviews.db'):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize database tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reviews (
                review_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                language TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                overall_score REAL,
                summary TEXT,
                data TEXT NOT NULL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_review(self, review_data: Dict[str, Any]):
        """Save review to database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO reviews (review_id, filename, language, timestamp, 
                               overall_score, summary, data)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            review_data['review_id'],
            review_data['filename'],
            review_data['language'],
            review_data['timestamp'],
            review_data.get('overall_score', 0),
            review_data.get('summary', ''),
            json.dumps(review_data)
        ))
        
        conn.commit()
        conn.close()
    
    def get_review(self, review_id: str) -> Optional[Dict[str, Any]]:
        """Get review by ID."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT data FROM reviews WHERE review_id = ?', (review_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return json.loads(row[0])
        return None
    
    def list_reviews(self, page: int = 1, per_page: int = 10) -> Dict[str, Any]:
        """List reviews with pagination."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get total count
        cursor.execute('SELECT COUNT(*) FROM reviews')
        total = cursor.fetchone()[0]
        
        # Get paginated results
        offset = (page - 1) * per_page
        cursor.execute('''
            SELECT review_id, filename, language, timestamp, overall_score, summary
            FROM reviews
            ORDER BY timestamp DESC
            LIMIT ? OFFSET ?
        ''', (per_page, offset))
        
        rows = cursor.fetchall()
        conn.close()
        
        reviews = []
        for row in rows:
            reviews.append({
                'review_id': row[0],
                'filename': row[1],
                'language': row[2],
                'timestamp': row[3],
                'overall_score': row[4],
                'summary': row[5]
            })
        
        return {
            'reviews': reviews,
            'total': total,
            'page': page,
            'per_page': per_page,
            'total_pages': (total + per_page - 1) // per_page
        }