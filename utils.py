import pandas as pd
import io
import base64
from typing import Dict, List, Any, Optional
import tempfile
import os

def convert_df_to_excel(df: pd.DataFrame) -> bytes:
    """Convert DataFrame to Excel bytes for download"""
    output = io.BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:  # type: ignore
        df.to_excel(writer, index=False, sheet_name='OMR Results')
        
        # Get the workbook and worksheet
        workbook = writer.book
        worksheet = writer.sheets['OMR Results']
        
        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width
    
    output.seek(0)
    return output.getvalue()

def create_download_link(data: bytes, filename: str, mime_type: str) -> str:
    """Create a download link for binary data"""
    b64_data = base64.b64encode(data).decode()
    return f'<a href="data:{mime_type};base64,{b64_data}" download="{filename}">Download {filename}</a>'

def validate_image_file(file) -> Dict[str, Any]:
    """Validate uploaded image file"""
    result = {
        'valid': False,
        'error': '',
        'file_size': 0,
        'dimensions': None
    }
    
    try:
        # Check file size (max 10MB)
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        result['file_size'] = file_size
        
        if file_size > 10 * 1024 * 1024:  # 10MB
            result['error'] = 'File size exceeds 10MB limit'
            return result
        
        # Check if it's a valid image
        from PIL import Image
        try:
            image = Image.open(file)
            result['dimensions'] = image.size
            image.verify()  # Verify it's a valid image
            file.seek(0)  # Reset file pointer
            result['valid'] = True
        except Exception as e:
            result['error'] = f'Invalid image file: {str(e)}'
            return result
            
    except Exception as e:
        result['error'] = f'File validation error: {str(e)}'
    
    return result

def calculate_grade(score: int, total: int = 100) -> str:
    """Calculate letter grade based on score"""
    percentage = (score / total) * 100
    
    if percentage >= 90:
        return 'A+'
    elif percentage >= 85:
        return 'A'
    elif percentage >= 80:
        return 'A-'
    elif percentage >= 75:
        return 'B+'
    elif percentage >= 70:
        return 'B'
    elif percentage >= 65:
        return 'B-'
    elif percentage >= 60:
        return 'C+'
    elif percentage >= 55:
        return 'C'
    elif percentage >= 50:
        return 'C-'
    elif percentage >= 45:
        return 'D+'
    elif percentage >= 40:
        return 'D'
    else:
        return 'F'

def format_confidence_score(confidence: float) -> str:
    """Format confidence score as percentage with color coding"""
    percentage = confidence * 100
    
    if percentage >= 80:
        color = "green"
        status = "High"
    elif percentage >= 60:
        color = "orange"
        status = "Medium"
    else:
        color = "red"
        status = "Low"
    
    return f'<span style="color: {color}">{percentage:.1f}% ({status})</span>'

def generate_student_report(student_data: Dict, answer_key: Dict) -> str:
    """Generate detailed HTML report for a student"""
    html = f"""
    <div style="padding: 20px; font-family: Arial, sans-serif;">
        <h2>Student Performance Report</h2>
        
        <div style="margin-bottom: 20px;">
            <strong>Student ID:</strong> {student_data.get('student_id', 'N/A')}<br>
            <strong>Exam:</strong> {student_data.get('exam_name', 'N/A')}<br>
            <strong>Version:</strong> {student_data.get('exam_version', 'N/A')}<br>
            <strong>Date:</strong> {student_data.get('timestamp', 'N/A')}<br>
            <strong>Total Score:</strong> {student_data.get('total_score', 0)}/100<br>
            <strong>Grade:</strong> {calculate_grade(student_data.get('total_score', 0))}
        </div>
        
        <h3>Subject-wise Performance</h3>
        <table style="border-collapse: collapse; width: 100%;">
            <tr style="background-color: #f2f2f2;">
                <th style="border: 1px solid #ddd; padding: 8px;">Subject</th>
                <th style="border: 1px solid #ddd; padding: 8px;">Score</th>
                <th style="border: 1px solid #ddd; padding: 8px;">Percentage</th>
                <th style="border: 1px solid #ddd; padding: 8px;">Grade</th>
            </tr>
    """
    
    subjects = ['Math', 'English', 'Science', 'Social', 'General']
    score_fields = ['math_score', 'english_score', 'science_score', 'social_score', 'general_score']
    
    for subject, score_field in zip(subjects, score_fields):
        score = student_data.get(score_field, 0)
        percentage = (score / 20) * 100
        grade = calculate_grade(score, 20)
        
        html += f"""
            <tr>
                <td style="border: 1px solid #ddd; padding: 8px;">{subject}</td>
                <td style="border: 1px solid #ddd; padding: 8px;">{score}/20</td>
                <td style="border: 1px solid #ddd; padding: 8px;">{percentage:.1f}%</td>
                <td style="border: 1px solid #ddd; padding: 8px;">{grade}</td>
            </tr>
        """
    
    html += """
        </table>
    </div>
    """
    
    return html

def batch_process_files(files: List, processor_func, progress_callback=None) -> List[Dict]:
    """Process multiple files with progress tracking"""
    results = []
    total_files = len(files)
    
    for idx, file in enumerate(files):
        try:
            result = processor_func(file)
            results.append(result)
            
            if progress_callback:
                progress = (idx + 1) / total_files
                progress_callback(progress, f"Processed {idx + 1}/{total_files} files")
                
        except Exception as e:
            results.append({
                'success': False,
                'filename': getattr(file, 'name', f'file_{idx}'),
                'error': str(e)
            })
    
    return results

def create_summary_statistics(results_df: pd.DataFrame) -> Dict:
    """Create comprehensive summary statistics"""
    if results_df.empty:
        return {}
    
    summary = {
        'total_students': len(results_df),
        'average_score': results_df['total_score'].mean(),
        'median_score': results_df['total_score'].median(),
        'std_deviation': results_df['total_score'].std(),
        'min_score': results_df['total_score'].min(),
        'max_score': results_df['total_score'].max(),
        'pass_rate': (results_df['total_score'] >= 50).mean() * 100,
        'grade_distribution': {}
    }
    
    # Calculate grade distribution
    grades = [calculate_grade(score) for score in results_df['total_score']]
    grade_counts = pd.Series(grades).value_counts()
    summary['grade_distribution'] = grade_counts.to_dict()
    
    # Subject-wise statistics
    subjects = ['math_score', 'english_score', 'science_score', 'social_score', 'general_score']
    subject_names = ['Math', 'English', 'Science', 'Social', 'General']
    
    summary['subject_stats'] = {}
    for subject, name in zip(subjects, subject_names):
        if subject in results_df.columns:
            summary['subject_stats'][name] = {
                'average': results_df[subject].mean(),
                'min': results_df[subject].min(),
                'max': results_df[subject].max(),
                'pass_rate': (results_df[subject] >= 10).mean() * 100  # 50% of 20
            }
    
    return summary

def export_detailed_report(results_df: pd.DataFrame, filename: Optional[str] = None) -> bytes:
    """Export detailed report with multiple sheets"""
    if filename is None:
        from datetime import datetime
        filename = f"detailed_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    output = io.BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:  # type: ignore
        # Main results sheet
        results_df.to_excel(writer, sheet_name='Results', index=False)
        
        # Summary statistics sheet
        summary_stats = create_summary_statistics(results_df)
        
        if summary_stats:
            summary_data = [
                ['Total Students', summary_stats['total_students']],
                ['Average Score', f"{summary_stats['average_score']:.2f}"],
                ['Median Score', f"{summary_stats['median_score']:.2f}"],
                ['Standard Deviation', f"{summary_stats['std_deviation']:.2f}"],
                ['Minimum Score', summary_stats['min_score']],
                ['Maximum Score', summary_stats['max_score']],
                ['Pass Rate (%)', f"{summary_stats['pass_rate']:.2f}%"]
            ]
            summary_df = pd.DataFrame(data=summary_data, columns=['Metric', 'Value'])
            
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Grade distribution sheet
            if 'grade_distribution' in summary_stats:
                grade_data = list(summary_stats['grade_distribution'].items())
                grade_df = pd.DataFrame(data=grade_data, columns=['Grade', 'Count'])
                grade_df.to_excel(writer, sheet_name='Grade Distribution', index=False)
    
    output.seek(0)
    return output.getvalue()
