"""
Database models and operations for OMR system
"""
import sqlite3
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from models import StudentResult, SubjectScore, StatsResponse

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path: str = "omr_results.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database with required tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create results table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS results (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        student_id TEXT NOT NULL,
                        math_score REAL NOT NULL,
                        english_score REAL NOT NULL,
                        science_score REAL NOT NULL,
                        social_score REAL NOT NULL,
                        general_score REAL NOT NULL,
                        total_score REAL NOT NULL,
                        exam_version INTEGER NOT NULL,
                        evaluation_timestamp TEXT NOT NULL,
                        processed_image_path TEXT NOT NULL,
                        detected_answers TEXT,  -- JSON string
                        confidence_scores TEXT  -- JSON string
                    )
                """)
                
                # Create answer_keys table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS answer_keys (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        exam_version INTEGER UNIQUE NOT NULL,
                        math_answers TEXT NOT NULL,     -- JSON array
                        english_answers TEXT NOT NULL,  -- JSON array
                        science_answers TEXT NOT NULL,  -- JSON array
                        social_answers TEXT NOT NULL,   -- JSON array
                        general_answers TEXT NOT NULL,  -- JSON array
                        created_timestamp TEXT NOT NULL
                    )
                """)
                
                # Create indexes for better performance
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_student_id ON results(student_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_exam_version ON results(exam_version)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON results(evaluation_timestamp)")
                
                conn.commit()
                logger.info("Database initialized successfully")
                
        except Exception as e:
            logger.error(f"Database initialization error: {e}")
            raise
    
    def save_result(self, student_id: str, subject_scores: SubjectScore, total_score: float,
                   exam_version: int, processed_image_path: str, 
                   detected_answers: Dict, confidence_scores: Dict) -> bool:
        """Save student result to database"""
        try:
            timestamp = datetime.now().isoformat()
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO results (
                        student_id, math_score, english_score, science_score, 
                        social_score, general_score, total_score, exam_version,
                        evaluation_timestamp, processed_image_path, 
                        detected_answers, confidence_scores
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    student_id, subject_scores.math, subject_scores.english,
                    subject_scores.science, subject_scores.social, subject_scores.general,
                    total_score, exam_version, timestamp, processed_image_path,
                    json.dumps(detected_answers), json.dumps(confidence_scores)
                ))
                conn.commit()
                logger.info(f"Result saved for student {student_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error saving result: {e}")
            return False
    
    def get_student_result(self, student_id: str) -> Optional[StudentResult]:
        """Get latest result for a specific student"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT student_id, math_score, english_score, science_score,
                           social_score, general_score, total_score, exam_version,
                           evaluation_timestamp, processed_image_path
                    FROM results 
                    WHERE student_id = ? 
                    ORDER BY evaluation_timestamp DESC 
                    LIMIT 1
                """, (student_id,))
                
                row = cursor.fetchone()
                if row:
                    return StudentResult(
                        student_id=row[0],
                        subject_scores=SubjectScore(
                            math=row[1], english=row[2], science=row[3],
                            social=row[4], general=row[5]
                        ),
                        total_score=row[6],
                        exam_version=row[7],
                        evaluation_timestamp=datetime.fromisoformat(row[8]),
                        processed_image_path=row[9],
                        status="success"
                    )
                return None
                
        except Exception as e:
            logger.error(f"Error getting student result: {e}")
            return None
    
    def get_all_results(self, exam_version: Optional[int] = None, 
                       subject: Optional[str] = None, 
                       min_subject_score: Optional[float] = None) -> List[StudentResult]:
        """Get all results with optional filters"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                query = """
                    SELECT student_id, math_score, english_score, science_score,
                           social_score, general_score, total_score, exam_version,
                           evaluation_timestamp, processed_image_path
                    FROM results
                """
                params = []
                where_conditions = []
                
                if exam_version:
                    where_conditions.append("exam_version = ?")
                    params.append(exam_version)
                
                # Add subject filtering with minimum score threshold
                if subject:
                    valid_subjects = ['math', 'english', 'science', 'social', 'general']
                    if subject in valid_subjects:
                        if min_subject_score is not None:
                            where_conditions.append(f"{subject}_score >= ?")
                            params.append(min_subject_score)
                        else:
                            # Default: filter to show results where subject score > 0 (meaningful results)
                            where_conditions.append(f"{subject}_score > 0")
                    else:
                        raise ValueError(f"Invalid subject: {subject}. Must be one of: {', '.join(valid_subjects)}")
                
                if where_conditions:
                    query += " WHERE " + " AND ".join(where_conditions)
                
                # Add ordering - if subject specified, order by that subject's score
                if subject and subject in ['math', 'english', 'science', 'social', 'general']:
                    query += f" ORDER BY {subject}_score DESC, evaluation_timestamp DESC"
                else:
                    query += " ORDER BY evaluation_timestamp DESC"
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                results = []
                for row in rows:
                    result = StudentResult(
                        student_id=row[0],
                        subject_scores=SubjectScore(
                            math=row[1], english=row[2], science=row[3],
                            social=row[4], general=row[5]
                        ),
                        total_score=row[6],
                        exam_version=row[7],
                        evaluation_timestamp=datetime.fromisoformat(row[8]),
                        processed_image_path=row[9],
                        status="success"
                    )
                    # If filtering by subject, we could further filter results here if needed
                    results.append(result)
                
                return results
                
        except Exception as e:
            logger.error(f"Error getting all results: {e}")
            return []
    
    def save_answer_key(self, exam_version: int, answers: Dict[str, List[str]]) -> bool:
        """Save answer key for specific exam version"""
        try:
            timestamp = datetime.now().isoformat()
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Delete existing answer key for this version
                cursor.execute("DELETE FROM answer_keys WHERE exam_version = ?", (exam_version,))
                
                # Insert new answer key
                cursor.execute("""
                    INSERT INTO answer_keys (
                        exam_version, math_answers, english_answers, science_answers,
                        social_answers, general_answers, created_timestamp
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    exam_version,
                    json.dumps(answers.get('math', [])),
                    json.dumps(answers.get('english', [])),
                    json.dumps(answers.get('science', [])),
                    json.dumps(answers.get('social', [])),
                    json.dumps(answers.get('general', [])),
                    timestamp
                ))
                
                conn.commit()
                logger.info(f"Answer key saved for exam version {exam_version}")
                return True
                
        except Exception as e:
            logger.error(f"Error saving answer key: {e}")
            return False
    
    def get_answer_key(self, exam_version: int) -> Optional[Dict[str, List[str]]]:
        """Get answer key for specific exam version"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT math_answers, english_answers, science_answers,
                           social_answers, general_answers
                    FROM answer_keys 
                    WHERE exam_version = ?
                """, (exam_version,))
                
                row = cursor.fetchone()
                if row:
                    return {
                        'math': json.loads(row[0]),
                        'english': json.loads(row[1]),
                        'science': json.loads(row[2]),
                        'social': json.loads(row[3]),
                        'general': json.loads(row[4])
                    }
                return None
                
        except Exception as e:
            logger.error(f"Error getting answer key: {e}")
            return None
    
    def get_statistics(self) -> StatsResponse:
        """Get aggregate statistics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Total students
                cursor.execute("SELECT COUNT(DISTINCT student_id) FROM results")
                total_students = cursor.fetchone()[0]
                
                if total_students == 0:
                    return StatsResponse(
                        total_students=0,
                        average_scores=SubjectScore(math=0, english=0, science=0, social=0, general=0),
                        average_total=0,
                        highest_score=0,
                        lowest_score=0,
                        topper_student_id=None,
                        exam_versions_processed=[],
                        subject_toppers={}
                    )
                
                # Average scores
                cursor.execute("""
                    SELECT AVG(math_score), AVG(english_score), AVG(science_score),
                           AVG(social_score), AVG(general_score), AVG(total_score)
                    FROM results
                """)
                avg_row = cursor.fetchone()
                
                # Highest and lowest scores
                cursor.execute("SELECT MAX(total_score), MIN(total_score) FROM results")
                max_score, min_score = cursor.fetchone()
                
                # Topper
                cursor.execute("""
                    SELECT student_id FROM results 
                    WHERE total_score = ? 
                    ORDER BY evaluation_timestamp DESC 
                    LIMIT 1
                """, (max_score,))
                topper_row = cursor.fetchone()
                topper = topper_row[0] if topper_row else None
                
                # Exam versions
                cursor.execute("SELECT DISTINCT exam_version FROM results ORDER BY exam_version")
                exam_versions = [row[0] for row in cursor.fetchall()]
                
                # Subject toppers
                subjects = ['math', 'english', 'science', 'social', 'general']
                subject_toppers = {}
                
                for subject in subjects:
                    cursor.execute(f"""
                        SELECT student_id, {subject}_score 
                        FROM results 
                        WHERE {subject}_score = (SELECT MAX({subject}_score) FROM results)
                        LIMIT 1
                    """)
                    top_row = cursor.fetchone()
                    if top_row:
                        subject_toppers[subject] = {
                            "student_id": top_row[0],
                            "score": str(top_row[1])
                        }
                
                return StatsResponse(
                    total_students=total_students,
                    average_scores=SubjectScore(
                        math=round(avg_row[0], 2),
                        english=round(avg_row[1], 2),
                        science=round(avg_row[2], 2),
                        social=round(avg_row[3], 2),
                        general=round(avg_row[4], 2)
                    ),
                    average_total=round(avg_row[5], 2),
                    highest_score=max_score,
                    lowest_score=min_score,
                    topper_student_id=topper,
                    exam_versions_processed=exam_versions,
                    subject_toppers=subject_toppers
                )
                
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            # Return empty stats on error
            return StatsResponse(
                total_students=0,
                average_scores=SubjectScore(math=0, english=0, science=0, social=0, general=0),
                average_total=0,
                highest_score=0,
                lowest_score=0,
                topper_student_id=None,
                exam_versions_processed=[],
                subject_toppers={}
            )
    
    def export_to_csv(self) -> str:
        """Export all results to CSV format"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT student_id, math_score, english_score, science_score,
                           social_score, general_score, total_score, exam_version,
                           evaluation_timestamp
                    FROM results
                    ORDER BY student_id, evaluation_timestamp DESC
                """)
                
                rows = cursor.fetchall()
                
                # Create CSV content
                csv_content = "Student ID,Math Score,English Score,Science Score,Social Score,General Score,Total Score,Exam Version,Evaluation Timestamp\n"
                
                for row in rows:
                    csv_content += f"{row[0]},{row[1]},{row[2]},{row[3]},{row[4]},{row[5]},{row[6]},{row[7]},{row[8]}\n"
                
                return csv_content
                
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            return ""