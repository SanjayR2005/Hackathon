import sqlite3
import json
from typing import Dict, List, Optional

class AnswerKeyManager:
    def __init__(self, db_path: str = "omr_results.db"):
        self.db_path = db_path
        self.subjects = ["Math", "English", "Science", "Social", "General"]
        self.questions_per_subject = 20
    
    def save_answer_key(self, version: str, answer_key: Dict[str, List[str]]) -> bool:
        """Save an answer key for a specific exam version"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Insert or update answer key
                cursor.execute("""
                    INSERT OR REPLACE INTO answer_keys (exam_version, answer_key, updated_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                """, (version, json.dumps(answer_key)))
                
                conn.commit()
                return True
                
        except Exception as e:
            print(f"Error saving answer key: {e}")
            return False
    
    def get_answer_key(self, version: str) -> Optional[Dict[str, List[str]]]:
        """Get answer key for a specific exam version"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT answer_key FROM answer_keys 
                    WHERE exam_version = ?
                """, (version,))
                
                result = cursor.fetchone()
                
                if result:
                    return json.loads(result[0])
                
                return None
                
        except Exception as e:
            print(f"Error getting answer key: {e}")
            return None
    
    def get_all_answer_keys(self) -> Dict[str, Dict[str, List[str]]]:
        """Get all answer keys"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT exam_version, answer_key FROM answer_keys
                    ORDER BY exam_version
                """)
                
                results = cursor.fetchall()
                answer_keys = {}
                
                for version, key_json in results:
                    answer_keys[version] = json.loads(key_json)
                
                return answer_keys
                
        except Exception as e:
            print(f"Error getting all answer keys: {e}")
            return {}
    
    def delete_answer_key(self, version: str) -> bool:
        """Delete an answer key for a specific version"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    DELETE FROM answer_keys 
                    WHERE exam_version = ?
                """, (version,))
                
                conn.commit()
                return cursor.rowcount > 0
                
        except Exception as e:
            print(f"Error deleting answer key: {e}")
            return False
    
    def validate_answer_key(self, answer_key: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """Validate and return errors in answer key format"""
        errors = {}
        
        # Check if all subjects are present
        for subject in self.subjects:
            if subject not in answer_key:
                errors[subject] = [f"Subject {subject} is missing"]
                continue
            
            subject_errors = []
            answers = answer_key[subject]
            
            # Check if correct number of answers
            if len(answers) != self.questions_per_subject:
                subject_errors.append(f"Expected {self.questions_per_subject} answers, got {len(answers)}")
            
            # Check if all answers are valid options
            valid_options = ['A', 'B', 'C', 'D']
            for i, answer in enumerate(answers):
                if answer not in valid_options:
                    subject_errors.append(f"Question {i+1}: Invalid answer '{answer}'. Must be A, B, C, or D")
            
            if subject_errors:
                errors[subject] = subject_errors
        
        return errors
    
    def generate_sample_answer_key(self, version: str) -> Dict[str, List[str]]:
        """Generate a sample answer key for testing purposes"""
        import random
        
        answer_key = {}
        options = ['A', 'B', 'C', 'D']
        
        for subject in self.subjects:
            # Generate random answers for demonstration
            # In practice, this would be replaced with actual correct answers
            answers = [random.choice(options) for _ in range(self.questions_per_subject)]
            answer_key[subject] = answers
        
        return answer_key
    
    def import_answer_key_from_csv(self, csv_content: str, version: str) -> bool:
        """Import answer key from CSV format"""
        try:
            lines = csv_content.strip().split('\n')
            answer_key = {subject: [] for subject in self.subjects}
            
            # Skip header if present
            start_idx = 1 if lines[0].lower().startswith('question') else 0
            
            for i in range(start_idx, min(len(lines), self.questions_per_subject * len(self.subjects) + start_idx)):
                parts = lines[i].split(',')
                if len(parts) >= 2:
                    question_num = int(parts[0]) - 1  # Convert to 0-based index
                    answer = parts[1].strip().upper()
                    
                    # Determine subject based on question number
                    subject_idx = question_num // self.questions_per_subject
                    if subject_idx < len(self.subjects):
                        subject = self.subjects[subject_idx]
                        answer_key[subject].append(answer)
            
            # Validate and save
            errors = self.validate_answer_key(answer_key)
            if not errors:
                return self.save_answer_key(version, answer_key)
            else:
                print(f"Validation errors: {errors}")
                return False
                
        except Exception as e:
            print(f"Error importing from CSV: {e}")
            return False
    
    def export_answer_key_to_csv(self, version: str) -> Optional[str]:
        """Export answer key to CSV format"""
        try:
            answer_key = self.get_answer_key(version)
            if not answer_key:
                return None
            
            csv_lines = ["Question,Answer,Subject"]
            question_num = 1
            
            for subject in self.subjects:
                if subject in answer_key:
                    for answer in answer_key[subject]:
                        csv_lines.append(f"{question_num},{answer},{subject}")
                        question_num += 1
            
            return '\n'.join(csv_lines)
            
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return None
    
    def compare_answer_keys(self, version1: str, version2: str) -> Dict:
        """Compare two answer keys and return differences"""
        key1 = self.get_answer_key(version1)
        key2 = self.get_answer_key(version2)
        
        if not key1 or not key2:
            return {"error": "One or both answer keys not found"}
        
        differences = {}
        
        for subject in self.subjects:
            subject_diffs = []
            
            if subject in key1 and subject in key2:
                answers1 = key1[subject]
                answers2 = key2[subject]
                
                for i in range(min(len(answers1), len(answers2))):
                    if answers1[i] != answers2[i]:
                        subject_diffs.append({
                            'question': i + 1,
                            f'version_{version1}': answers1[i],
                            f'version_{version2}': answers2[i]
                        })
            
            if subject_diffs:
                differences[subject] = subject_diffs
        
        return differences
