import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Dict, List

def create_score_distribution_chart(df: pd.DataFrame) -> go.Figure:
    """Create score distribution histogram"""
    fig = px.histogram(
        df,
        x='total_score',
        nbins=20,
        title='Score Distribution',
        labels={'total_score': 'Total Score', 'count': 'Number of Students'},
        color_discrete_sequence=['#3498db']
    )
    
    fig.update_layout(
        showlegend=False,
        plot_bgcolor='white',
        font_size=12
    )
    
    return fig

def create_subject_performance_chart(df: pd.DataFrame) -> go.Figure:
    """Create subject-wise performance bar chart"""
    subjects = ['Math', 'English', 'Science', 'Social', 'General']
    score_columns = ['math_score', 'english_score', 'science_score', 'social_score', 'general_score']
    
    avg_scores = [df[col].mean() for col in score_columns]
    
    fig = px.bar(
        x=subjects,
        y=avg_scores,
        title='Subject-wise Average Performance',
        labels={'x': 'Subject', 'y': 'Average Score (out of 20)'},
        color=avg_scores,
        color_continuous_scale='RdYlGn'
    )
    
    fig.update_layout(
        showlegend=False,
        plot_bgcolor='white',
        font_size=12
    )
    
    # Add value labels on bars
    fig.update_traces(
        texttemplate='%{y:.1f}',
        textposition='outside'
    )
    
    return fig

def create_grade_distribution_pie(df: pd.DataFrame) -> go.Figure:
    """Create grade distribution pie chart"""
    from utils import calculate_grade
    
    grades = [calculate_grade(score) for score in df['total_score']]
    grade_counts = pd.Series(grades).value_counts()
    
    colors = {
        'A+': '#2ecc71', 'A': '#27ae60', 'A-': '#58d68d',
        'B+': '#f39c12', 'B': '#e67e22', 'B-': '#f4d03f',
        'C+': '#e74c3c', 'C': '#c0392b', 'C-': '#ec7063',
        'D+': '#8e44ad', 'D': '#9b59b6',
        'F': '#34495e'
    }
    
    fig = px.pie(
        values=grade_counts.values,
        names=grade_counts.index,
        title='Grade Distribution',
        color=grade_counts.index,
        color_discrete_map=colors
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label'
    )
    
    return fig

def create_performance_trends_chart(df: pd.DataFrame) -> go.Figure:
    """Create performance trends over time"""
    if 'timestamp' not in df.columns:
        return go.Figure()
    
    # Group by date and calculate average scores
    df['date'] = pd.to_datetime(df['timestamp']).dt.date
    daily_avg = df.groupby('date')['total_score'].mean().reset_index()
    
    fig = px.line(
        daily_avg,
        x='date',
        y='total_score',
        title='Average Score Trends Over Time',
        labels={'date': 'Date', 'total_score': 'Average Score'}
    )
    
    fig.update_layout(
        plot_bgcolor='white',
        font_size=12
    )
    
    return fig

def create_exam_comparison_chart(df: pd.DataFrame) -> go.Figure:
    """Create exam comparison chart"""
    if 'exam_name' not in df.columns or df['exam_name'].nunique() < 2:
        return go.Figure()
    
    exam_stats = df.groupby('exam_name').agg({
        'total_score': ['mean', 'count'],
        'math_score': 'mean',
        'english_score': 'mean',
        'science_score': 'mean',
        'social_score': 'mean',
        'general_score': 'mean'
    }).round(2)
    
    # Flatten column names
    exam_stats.columns = ['_'.join(col).strip() for col in exam_stats.columns.values]
    exam_stats = exam_stats.reset_index()
    
    fig = px.bar(
        exam_stats,
        x='exam_name',
        y='total_score_mean',
        title='Average Scores by Exam',
        labels={'exam_name': 'Exam Name', 'total_score_mean': 'Average Score'},
        text='total_score_mean'
    )
    
    fig.update_traces(
        texttemplate='%{text:.1f}',
        textposition='outside'
    )
    
    fig.update_layout(
        plot_bgcolor='white',
        font_size=12
    )
    
    return fig

def create_detailed_subject_analysis(df: pd.DataFrame) -> go.Figure:
    """Create detailed subject analysis with box plots"""
    subjects = ['Math', 'English', 'Science', 'Social', 'General']
    score_columns = ['math_score', 'english_score', 'science_score', 'social_score', 'general_score']
    
    fig = go.Figure()
    
    for subject, col in zip(subjects, score_columns):
        fig.add_trace(go.Box(
            y=df[col],
            name=subject,
            boxpoints='outliers'
        ))
    
    fig.update_layout(
        title='Subject-wise Score Distribution (Box Plot)',
        yaxis_title='Score (out of 20)',
        xaxis_title='Subject',
        plot_bgcolor='white',
        font_size=12
    )
    
    return fig

def create_score_correlation_heatmap(df: pd.DataFrame) -> go.Figure:
    """Create correlation heatmap between subjects"""
    score_columns = ['math_score', 'english_score', 'science_score', 'social_score', 'general_score']
    subject_names = ['Math', 'English', 'Science', 'Social', 'General']
    
    # Calculate correlation matrix
    corr_matrix = df[score_columns].corr(method='pearson')
    
    fig = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=subject_names,
        y=subject_names,
        colorscale='RdBu',
        zmid=0,
        text=corr_matrix.round(2).values,
        texttemplate='%{text}',
        textfont={"size": 12},
        colorbar=dict(title="Correlation")
    ))
    
    fig.update_layout(
        title='Subject Score Correlations',
        font_size=12
    )
    
    return fig

def create_pass_fail_analysis(df: pd.DataFrame) -> go.Figure:
    """Create pass/fail analysis chart"""
    # Define pass threshold (50% of total score)
    pass_threshold = 50
    
    # Create pass/fail categories for total and subjects
    df_copy = df.copy()
    df_copy['Overall'] = df_copy['total_score'] >= pass_threshold
    df_copy['Math_Pass'] = df_copy['math_score'] >= 10  # 50% of 20
    df_copy['English_Pass'] = df_copy['english_score'] >= 10
    df_copy['Science_Pass'] = df_copy['science_score'] >= 10
    df_copy['Social_Pass'] = df_copy['social_score'] >= 10
    df_copy['General_Pass'] = df_copy['general_score'] >= 10
    
    # Calculate pass rates
    pass_rates = {
        'Overall': df_copy['Overall'].mean() * 100,
        'Math': df_copy['Math_Pass'].mean() * 100,
        'English': df_copy['English_Pass'].mean() * 100,
        'Science': df_copy['Science_Pass'].mean() * 100,
        'Social': df_copy['Social_Pass'].mean() * 100,
        'General': df_copy['General_Pass'].mean() * 100
    }
    
    categories = list(pass_rates.keys())
    rates = list(pass_rates.values())
    
    fig = px.bar(
        x=categories,
        y=rates,
        title='Pass Rates by Subject (≥50%)',
        labels={'x': 'Subject', 'y': 'Pass Rate (%)'},
        color=rates,
        color_continuous_scale='RdYlGn'
    )
    
    fig.update_traces(
        texttemplate='%{y:.1f}%',
        textposition='outside'
    )
    
    fig.update_layout(
        showlegend=False,
        plot_bgcolor='white',
        font_size=12
    )
    
    return fig

def create_student_performance_radar(student_scores: Dict[str, int]) -> go.Figure:
    """Create radar chart for individual student performance"""
    subjects = ['Math', 'English', 'Science', 'Social', 'General']
    scores = [student_scores.get(subject, 0) for subject in subjects]
    
    # Add first point at the end to close the radar chart
    subjects_circle = subjects + [subjects[0]]
    scores_circle = scores + [scores[0]]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=scores_circle,
        theta=subjects_circle,
        fill='toself',
        name='Student Performance',
        line_color='#3498db'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 20]
            )),
        title='Individual Student Performance (Radar Chart)',
        font_size=12
    )
    
    return fig

def create_score_charts(df: pd.DataFrame) -> Dict[str, go.Figure]:
    """Create all visualization charts"""
    charts = {}
    
    if not df.empty:
        charts['distribution'] = create_score_distribution_chart(df)
        charts['subject_performance'] = create_subject_performance_chart(df)
        charts['grade_distribution'] = create_grade_distribution_pie(df)
        charts['subject_analysis'] = create_detailed_subject_analysis(df)
        charts['pass_fail'] = create_pass_fail_analysis(df)
        
        # Only create these if we have enough data
        if len(df) > 1:
            charts['correlation'] = create_score_correlation_heatmap(df)
        
        if 'timestamp' in df.columns and len(df) > 5:
            charts['trends'] = create_performance_trends_chart(df)
        
        if 'exam_name' in df.columns and df['exam_name'].nunique() > 1:
            charts['exam_comparison'] = create_exam_comparison_chart(df)
    
    return charts

def create_dashboard_summary(df: pd.DataFrame) -> Dict:
    """Create summary statistics for dashboard"""
    if df.empty:
        return {}
    
    summary = {
        'total_students': len(df),
        'average_score': df['total_score'].mean(),
        'median_score': df['total_score'].median(),
        'pass_rate': (df['total_score'] >= 50).mean() * 100,
        'highest_score': df['total_score'].max(),
        'lowest_score': df['total_score'].min(),
        'std_deviation': df['total_score'].std()
    }
    
    # Subject averages
    subjects = ['math_score', 'english_score', 'science_score', 'social_score', 'general_score']
    subject_names = ['Math', 'English', 'Science', 'Social', 'General']
    
    for subject, name in zip(subjects, subject_names):
        if subject in df.columns:
            summary[f'{name.lower()}_avg'] = df[subject].mean()
    
    return summary
