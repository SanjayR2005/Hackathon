import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import cv2
from PIL import Image
import io
import base64
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import zipfile
import tempfile
import os

from omr_processor import OMRProcessor
from database import DatabaseManager
from answer_keys import AnswerKeyManager
from visualizations import create_score_charts
from utils import convert_df_to_excel, create_download_link

# Initialize session state
if 'db_manager' not in st.session_state:
    st.session_state.db_manager = DatabaseManager()
if 'answer_key_manager' not in st.session_state:
    st.session_state.answer_key_manager = AnswerKeyManager()
if 'omr_processor' not in st.session_state:
    st.session_state.omr_processor = OMRProcessor()

def add_custom_css():
    """Professional CSS design system"""
    st.markdown("""
    <style>
    /* Import Inter font for professional look */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* CSS Design Tokens */
    :root {
        /* Colors - Professional neutral palette */
        --color-background: #F7F8FA;
        --color-surface: #FFFFFF;
        --color-surface-hover: #F9FAFB;
        --color-border: #E5E7EB;
        --color-border-focus: #3B82F6;
        
        /* Text colors */
        --color-text-primary: #111827;
        --color-text-secondary: #6B7280;
        --color-text-tertiary: #9CA3AF;
        
        /* Brand colors */
        --color-primary: #2563EB;
        --color-primary-hover: #1D4ED8;
        --color-success: #10B981;
        --color-warning: #F59E0B;
        --color-error: #EF4444;
        
        /* Spacing scale */
        --space-1: 0.25rem;
        --space-2: 0.5rem;
        --space-3: 0.75rem;
        --space-4: 1rem;
        --space-6: 1.5rem;
        --space-8: 2rem;
        --space-12: 3rem;
        --space-16: 4rem;
        
        /* Border radius */
        --radius-sm: 0.375rem;
        --radius-md: 0.5rem;
        --radius-lg: 0.75rem;
        --radius-xl: 1rem;
        
        /* Shadows */
        --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
        --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        
        /* Typography */
        --font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        --font-size-sm: 0.875rem;
        --font-size-base: 1rem;
        --font-size-lg: 1.125rem;
        --font-size-xl: 1.25rem;
        --font-size-2xl: 1.5rem;
        --font-size-3xl: 1.875rem;
        --font-size-4xl: 2.25rem;
        
        /* Line heights */
        --line-height-tight: 1.25;
        --line-height-normal: 1.5;
        --line-height-relaxed: 1.75;
    }
    
    /* Main app styling */
    .stApp {
        background-color: var(--color-background);
        font-family: var(--font-family);
        color: var(--color-text-primary);
    }
    
    /* Remove default Streamlit spacing */
    .main .block-container {
        padding-top: var(--space-8);
        padding-bottom: var(--space-8);
    }
    
    /* Professional card component */
    .professional-card {
        background-color: var(--color-surface);
        border: 1px solid var(--color-border);
        border-radius: var(--radius-lg);
        box-shadow: var(--shadow-sm);
        padding: var(--space-6);
        margin: var(--space-4) 0;
        transition: all 0.2s ease-in-out;
    }
    
    .professional-card:hover {
        box-shadow: var(--shadow-md);
        border-color: var(--color-border-focus);
        background-color: var(--color-surface-hover);
    }
    
    /* Professional header */
    .professional-header {
        text-align: center;
        margin-bottom: var(--space-8);
        padding: var(--space-6);
        background-color: var(--color-surface);
        border-radius: var(--radius-lg);
        box-shadow: var(--shadow-sm);
    }
    
    .professional-title {
        font-size: var(--font-size-4xl);
        font-weight: 700;
        color: var(--color-text-primary);
        margin-bottom: var(--space-2);
        line-height: var(--line-height-tight);
    }
    
    .professional-subtitle {
        font-size: var(--font-size-lg);
        color: var(--color-text-secondary);
        font-weight: 400;
        line-height: var(--line-height-normal);
    }
    
    /* Professional metrics */
    .metric-card {
        background-color: var(--color-surface);
        border: 1px solid var(--color-border);
        border-radius: var(--radius-lg);
        padding: var(--space-6);
        text-align: center;
        transition: all 0.2s ease-in-out;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    
    .metric-card:hover {
        box-shadow: var(--shadow-md);
        transform: translateY(-2px);
    }
    
    .metric-value {
        font-size: var(--font-size-3xl);
        font-weight: 700;
        margin-bottom: var(--space-2);
        line-height: var(--line-height-tight);
    }
    
    .metric-label {
        font-size: var(--font-size-sm);
        color: var(--color-text-secondary);
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .metric-primary { color: var(--color-primary); }
    .metric-success { color: var(--color-success); }
    .metric-warning { color: var(--color-warning); }
    .metric-error { color: var(--color-error); }
    
    /* Professional buttons */
    .stButton > button {
        background-color: var(--color-primary);
        color: white;
        border: none;
        border-radius: var(--radius-md);
        padding: var(--space-3) var(--space-6);
        font-weight: 600;
        font-size: var(--font-size-base);
        font-family: var(--font-family);
        transition: all 0.2s ease-in-out;
        box-shadow: var(--shadow-sm);
        cursor: pointer;
    }
    
    .stButton > button:hover {
        background-color: var(--color-primary-hover);
        box-shadow: var(--shadow-md);
        transform: translateY(-1px);
    }
    
    .stButton > button:focus {
        outline: none;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
    }
    
    /* Professional alerts */
    .alert {
        padding: var(--space-4);
        border-radius: var(--radius-md);
        margin: var(--space-4) 0;
        border-left: 4px solid;
        font-weight: 500;
    }
    
    .alert-success {
        background-color: rgba(16, 185, 129, 0.05);
        color: var(--color-success);
        border-left-color: var(--color-success);
    }
    
    .alert-error {
        background-color: rgba(239, 68, 68, 0.05);
        color: var(--color-error);
        border-left-color: var(--color-error);
    }
    
    .alert-info {
        background-color: rgba(37, 99, 235, 0.05);
        color: var(--color-primary);
        border-left-color: var(--color-primary);
    }
    
    /* Professional progress bar */
    .progress-container {
        background-color: var(--color-surface);
        border-radius: var(--radius-lg);
        padding: var(--space-6);
        margin: var(--space-4) 0;
        box-shadow: var(--shadow-sm);
        border: 1px solid var(--color-border);
    }
    
    .stProgress > div > div {
        background-color: var(--color-primary);
        border-radius: var(--radius-sm);
        height: 12px;
    }
    
    /* Professional status indicator */
    .status-indicator {
        background-color: var(--color-surface);
        border: 1px solid var(--color-border);
        border-radius: var(--radius-md);
        padding: var(--space-4);
        margin: var(--space-2) 0;
        display: flex;
        align-items: center;
        gap: var(--space-3);
    }
    
    .status-text {
        font-weight: 500;
        color: var(--color-text-primary);
    }
    
    .status-secondary {
        font-size: var(--font-size-sm);
        color: var(--color-text-secondary);
    }
    
    /* Professional section headers */
    .section-header {
        font-size: var(--font-size-2xl);
        font-weight: 600;
        color: var(--color-text-primary);
        margin: var(--space-8) 0 var(--space-6) 0;
        padding-bottom: var(--space-3);
        border-bottom: 2px solid var(--color-border);
    }
    
    /* Professional sidebar */
    .css-1d391kg {
        background-color: var(--color-surface);
        border-right: 1px solid var(--color-border);
    }
    
    /* Professional data tables */
    .dataframe {
        border-radius: var(--radius-lg);
        overflow: hidden;
        box-shadow: var(--shadow-sm);
        border: 1px solid var(--color-border);
    }
    
    /* Remove Streamlit default styling that conflicts */
    .stSelectbox > div > div {
        border-color: var(--color-border);
        border-radius: var(--radius-md);
    }
    
    .stTextInput > div > div > input {
        border-color: var(--color-border);
        border-radius: var(--radius-md);
    }
    
    /* Professional upload area */
    .uploadedFile {
        background-color: var(--color-surface);
        border: 1px solid var(--color-border);
        border-radius: var(--radius-md);
        padding: var(--space-4);
        margin: var(--space-2) 0;
        transition: all 0.2s ease-in-out;
    }
    
    .uploadedFile:hover {
        border-color: var(--color-border-focus);
        box-shadow: var(--shadow-sm);
    }
    </style>
    """, unsafe_allow_html=True)

def anime_hero(title, subtitle=""):
    """Professional hero section with Anime.js"""
    components.html(f"""
    <script src="https://cdn.jsdelivr.net/npm/animejs@3.2.1/lib/anime.min.js"></script>
    <div id="hero-container" class="professional-header" style="opacity: 0;">
        <h1 class="professional-title" style="transform: translateY(30px); opacity: 0;">{title}</h1>
        {f'<p class="professional-subtitle" style="transform: translateY(30px); opacity: 0;">{subtitle}</p>' if subtitle else ''}
    </div>
    
    <script>
    (function() {{
        if (window.__hero_animated) return;
        window.__hero_animated = true;
        
        // Container fade in
        anime({{
            targets: '#hero-container',
            opacity: [0, 1],
            duration: 800,
            easing: 'easeOutQuad'
        }});
        
        // Title animation
        anime({{
            targets: '.professional-title',
            translateY: [30, 0],
            opacity: [0, 1],
            duration: 1000,
            delay: 300,
            easing: 'easeOutQuad'
        }});
        
        // Subtitle animation
        anime({{
            targets: '.professional-subtitle',
            translateY: [30, 0],
            opacity: [0, 1],
            duration: 1000,
            delay: 600,
            easing: 'easeOutQuad'
        }});
    }})();
    </script>
    """, height=200)

def anime_metric(label, value, color_class="metric-primary", metric_id=""):
    """Professional animated metric card"""
    unique_id = f"metric-{metric_id}-{hash(label) % 10000}"
    components.html(f"""
    <script src="https://cdn.jsdelivr.net/npm/animejs@3.2.1/lib/anime.min.js"></script>
    <div id="{unique_id}" class="metric-card" style="opacity: 0; transform: translateY(20px);">
        <div class="metric-value {color_class}" id="{unique_id}-value">0</div>
        <div class="metric-label">{label}</div>
    </div>
    
    <script>
    (function() {{
        const containerId = '{unique_id}';
        const targetValue = {value if isinstance(value, (int, float)) else 0};
        
        if (window[containerId + '_animated']) return;
        window[containerId + '_animated'] = true;
        
        // Card entrance animation
        anime({{
            targets: '#' + containerId,
            opacity: [0, 1],
            translateY: [20, 0],
            duration: 600,
            delay: Math.random() * 200,
            easing: 'easeOutQuad'
        }});
        
        // Counter animation
        anime({{
            targets: {{ value: 0 }},
            value: targetValue,
            duration: 1500,
            delay: 400,
            round: 1,
            easing: 'easeOutQuad',
            update: function(anim) {{
                const valueElement = document.getElementById(containerId + '-value');
                if (valueElement) {{
                    valueElement.innerHTML = Math.round(anim.animatables[0].target.value);
                }}
            }}
        }});
    }})();
    </script>
    """, height=120)

def anime_card(content, card_id=""):
    """Professional animated card"""
    unique_id = f"card-{card_id}-{hash(content[:50]) % 10000}"
    components.html(f"""
    <script src="https://cdn.jsdelivr.net/npm/animejs@3.2.1/lib/anime.min.js"></script>
    <div id="{unique_id}" class="professional-card" style="opacity: 0; transform: translateY(20px);">
        {content}
    </div>
    
    <script>
    (function() {{
        const containerId = '{unique_id}';
        
        if (window[containerId + '_animated']) return;
        window[containerId + '_animated'] = true;
        
        anime({{
            targets: '#' + containerId,
            opacity: [0, 1],
            translateY: [20, 0],
            duration: 600,
            delay: Math.random() * 300,
            easing: 'easeOutQuad'
        }});
    }})();
    </script>
    """, height=None)

def anime_loader(message="Processing..."):
    """Professional animated loader"""
    components.html(f"""
    <script src="https://cdn.jsdelivr.net/npm/animejs@3.2.1/lib/anime.min.js"></script>
    <div class="progress-container">
        <div style="text-align: center; margin-bottom: 20px;">
            <h3 style="color: var(--color-text-primary); margin-bottom: 10px;">{message}</h3>
            <div id="loader-dots" style="display: flex; justify-content: center; gap: 8px;">
                <div class="loader-dot" style="width: 12px; height: 12px; border-radius: 50%; background-color: var(--color-primary);"></div>
                <div class="loader-dot" style="width: 12px; height: 12px; border-radius: 50%; background-color: var(--color-primary);"></div>
                <div class="loader-dot" style="width: 12px; height: 12px; border-radius: 50%; background-color: var(--color-primary);"></div>
            </div>
        </div>
    </div>
    
    <script>
    (function() {{
        if (window.__loader_animated) return;
        window.__loader_animated = true;
        
        anime({{
            targets: '.loader-dot',
            scale: [1, 1.3, 1],
            opacity: [0.5, 1, 0.5],
            duration: 800,
            delay: anime.stagger(150),
            loop: true,
            easing: 'easeInOutQuad'
        }});
    }})();
    </script>
    """, height=120)

def anime_progress_bar(progress_percent, status_text=""):
    """Professional animated progress bar"""
    components.html(f"""
    <script src="https://cdn.jsdelivr.net/npm/animejs@3.2.1/lib/anime.min.js"></script>
    <div class="progress-container">
        <div class="status-indicator">
            <div class="status-text">{status_text}</div>
        </div>
        <div style="background-color: #E5E7EB; height: 8px; border-radius: 4px; overflow: hidden; margin-top: 12px;">
            <div id="progress-fill" style="height: 100%; background-color: var(--color-primary); width: 0%; transition: width 0.3s ease;"></div>
        </div>
    </div>
    
    <script>
    (function() {{
        const targetProgress = {progress_percent};
        
        anime({{
            targets: '#progress-fill',
            width: targetProgress + '%',
            duration: 800,
            easing: 'easeOutQuad'
        }});
    }})();
    </script>
    """, height=100)

def main():
    st.set_page_config(
        page_title="OMR Evaluation System",
        page_icon="📋",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Add professional CSS
    add_custom_css()
    
    # Professional hero section with animation
    anime_hero(
        "OMR Evaluation System",
        "Automated optical mark recognition with advanced scoring capabilities"
    )
    
    # Professional sidebar navigation
    st.sidebar.markdown('<h2 class="section-header" style="border-bottom: none; margin: 0 0 24px 0; font-size: 1.25rem;">Navigation</h2>', unsafe_allow_html=True)
    page = st.sidebar.selectbox(
        "Select Module",
        ["Upload & Process", "Answer Key Management", "Results Dashboard", "Export Results"],
        label_visibility="collapsed"
    )
    
    if page == "Upload & Process":
        upload_and_process_page()
    elif page == "Answer Key Management":
        answer_key_management_page()
    elif page == "Results Dashboard":
        results_dashboard_page()
    elif page == "Export Results":
        export_results_page()

def upload_and_process_page():
    st.markdown('<h2 class="section-header">Upload & Process OMR Sheets</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Professional upload section
        anime_card("""
        <h3 style="color: var(--color-text-primary); margin-bottom: 1.5rem; font-weight: 600;">Document Upload</h3>
        <p style="color: var(--color-text-secondary); margin-bottom: 1.5rem;">Select OMR sheet images for automated processing and evaluation.</p>
        """, "upload-header")
        
        uploaded_files = st.file_uploader(
            "Choose OMR sheet images",
            type=['png', 'jpg', 'jpeg', 'bmp'],
            accept_multiple_files=True,
            help="Upload mobile-captured OMR sheet images for processing",
            label_visibility="collapsed"
        )
        
        if uploaded_files:
            # Success notification
            st.markdown(f"""
            <div class="alert alert-success">
                <strong>Upload Complete:</strong> {len(uploaded_files)} files ready for processing
            </div>
            """, unsafe_allow_html=True)
            
            # Configuration section
            anime_card("""
            <h3 style="color: var(--color-text-primary); margin-bottom: 1.5rem; font-weight: 600;">Exam Configuration</h3>
            """, "config-header")
            
            exam_name = st.text_input("Exam Name", value=f"Exam_{datetime.now().strftime('%Y%m%d_%H%M')}")
            exam_version = st.selectbox("Exam Version", ["A", "B", "C", "D"])
            
            # Get answer key for selected version
            answer_key = st.session_state.answer_key_manager.get_answer_key(exam_version)
            
            if answer_key is None:
                st.markdown(f"""
                <div class="alert alert-error">
                    <strong>Missing Answer Key:</strong> No answer key found for version {exam_version}. 
                    Please configure it in the Answer Key Management section.
                </div>
                """, unsafe_allow_html=True)
                return
            
            # Process button
            st.markdown('<div style="text-align: center; margin-top: 2rem;">', unsafe_allow_html=True)
            if st.button("Process All Images", type="primary"):
                process_images(uploaded_files, exam_name, exam_version, answer_key)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        # Professional guidelines
        anime_card("""
        <h3 style="color: var(--color-text-primary); margin-bottom: 1.5rem; font-weight: 600;">Processing Guidelines</h3>
        
        <div style="margin-bottom: 1.5rem;">
            <h4 style="color: var(--color-text-secondary); font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;">Image Requirements</h4>
            <ul style="color: var(--color-text-secondary); margin: 0; padding-left: 1.25rem;">
                <li>Clear, well-lit images</li>
                <li>Full OMR sheet visible</li>
                <li>Minimal skew or rotation</li>
                <li>Mobile camera quality sufficient</li>
            </ul>
        </div>
        
        <div>
            <h4 style="color: var(--color-text-secondary); font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;">Exam Structure</h4>
            <ul style="color: var(--color-text-secondary); margin: 0; padding-left: 1.25rem;">
                <li>100 questions total</li>
                <li>5 subjects, 20 questions each</li>
                <li>Multiple choice (A, B, C, D)</li>
                <li>Subject order: Math, English, Science, Social, General</li>
            </ul>
        </div>
        """, "guidelines")

def process_images(uploaded_files, exam_name, exam_version, answer_key):
    # Professional processing interface
    anime_loader("Processing OMR Sheets...")
    
    progress_bar = st.progress(0)
    status_container = st.empty()
    results_container = st.container()
    
    total_files = len(uploaded_files)
    processed_results = []
    
    for idx, uploaded_file in enumerate(uploaded_files):
        try:
            # Update progress
            progress = (idx + 1) / total_files
            progress_bar.progress(progress)
            
            # Professional status update
            with status_container.container():
                anime_progress_bar(progress * 100, f"Processing: {uploaded_file.name} ({idx + 1}/{total_files})")
            
            # Convert uploaded file to image
            image = Image.open(uploaded_file)
            image_array = np.array(image)
            
            # Process OMR sheet
            result = st.session_state.omr_processor.process_omr_sheet(
                image_array, 
                uploaded_file.name,
                answer_key
            )
            
            if result['success']:
                # Save to database
                student_id = f"STU_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{idx:03d}"
                st.session_state.db_manager.save_result(
                    student_id=student_id,
                    exam_name=exam_name,
                    exam_version=exam_version,
                    answers=result['detected_answers'],
                    scores=result['scores'],
                    total_score=result['total_score'],
                    processed_image_path=result.get('processed_image_path', ''),
                    confidence_scores=result.get('confidence_scores', {})
                )
                
                result['student_id'] = student_id
                result['exam_name'] = exam_name
                result['exam_version'] = exam_version
                processed_results.append(result)
            else:
                st.error(f"❌ Failed to process {uploaded_file.name}: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"❌ Error processing {uploaded_file.name}: {str(e)}")
    
    # Display results
    if processed_results:
        # Success notification
        st.markdown("""
        <div class="alert alert-success">
            <strong>Processing Complete:</strong> All OMR sheets have been successfully processed and scored
        </div>
        """, unsafe_allow_html=True)
        
        with results_container:
            st.markdown('<h3 class="section-header">Processing Results</h3>', unsafe_allow_html=True)
            
            # Professional animated metrics
            col1, col2, col3, col4 = st.columns(4)
            
            total_processed = len(processed_results)
            avg_score = np.mean([r['total_score'] for r in processed_results])
            max_score = max([r['total_score'] for r in processed_results])
            min_score = min([r['total_score'] for r in processed_results])
            
            with col1:
                anime_metric("Total Processed", total_processed, "metric-primary", "total")
            
            with col2:
                anime_metric("Average Score", f"{avg_score:.1f}/100", "metric-success", "avg")
            
            with col3:
                anime_metric("Highest Score", f"{max_score}/100", "metric-warning", "max")
                
            with col4:
                anime_metric("Lowest Score", f"{min_score}/100", "metric-error", "min")
            
            # Professional results table
            df_results = pd.DataFrame([
                {
                    'Student ID': r['student_id'],
                    'Math': r['scores']['Math'],
                    'English': r['scores']['English'],
                    'Science': r['scores']['Science'],
                    'Social': r['scores']['Social'],
                    'General': r['scores']['General'],
                    'Total Score': r['total_score']
                }
                for r in processed_results
            ])
            
            anime_card("""
            <h3 style="color: var(--color-text-primary); margin-bottom: 1.5rem; font-weight: 600;">Detailed Results</h3>
            """, "results-table")
            
            st.dataframe(df_results, use_container_width=True)
            
            # Professional download section
            st.markdown('<div style="text-align: center; margin-top: 2rem;">', unsafe_allow_html=True)
            csv_data = df_results.to_csv(index=False)
            st.download_button(
                label="Download Results (CSV)",
                data=csv_data,
                file_name=f"{exam_name}_results.csv",
                mime="text/csv"
            )
            st.markdown('</div>', unsafe_allow_html=True)

def answer_key_management_page():
    # Animated header
    st.markdown("""
    <div class="card">
        <h2 style="text-align: center; color: #2C3E50; margin-bottom: 2rem;">
            🔑 Answer Key Management
        </h2>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Add/Edit Answer Key")
        exam_version = st.selectbox("Exam Version", ["A", "B", "C", "D"], key="ak_version")
        
        # Load existing answer key if available
        existing_key = st.session_state.answer_key_manager.get_answer_key(exam_version)
        
        st.markdown("**Enter correct answers (A, B, C, D) for each subject:**")
        
        subjects = ["Math", "English", "Science", "Social", "General"]
        answer_key = {}
        
        for subject in subjects:
            st.markdown(f"**{subject} (Questions 1-20):**")
            
            # Get existing answers for this subject
            existing_answers = existing_key.get(subject, [''] * 20) if existing_key else [''] * 20
            
            # Create input fields for each question
            cols = st.columns(10)
            subject_answers = []
            
            for i in range(20):
                col_idx = i % 10
                with cols[col_idx]:
                    answer = st.selectbox(
                        f"Q{i+1}",
                        options=['', 'A', 'B', 'C', 'D'],
                        index=['', 'A', 'B', 'C', 'D'].index(existing_answers[i]) if existing_answers[i] in ['A', 'B', 'C', 'D'] else 0,
                        key=f"{subject}_{i}_{exam_version}"
                    )
                    subject_answers.append(answer)
            
            answer_key[subject] = subject_answers
        
        if st.button("💾 Save Answer Key", type="primary"):
            # Validate answer key
            all_filled = all(
                all(answer in ['A', 'B', 'C', 'D'] for answer in answers)
                for answers in answer_key.values()
            )
            
            if all_filled:
                st.session_state.answer_key_manager.save_answer_key(exam_version, answer_key)
                st.success(f"✅ Answer key for version {exam_version} saved successfully!")
                st.rerun()
            else:
                st.error("❌ Please fill all answer fields with valid options (A, B, C, D)")
    
    with col2:
        st.subheader("Existing Answer Keys")
        
        for version in ["A", "B", "C", "D"]:
            key = st.session_state.answer_key_manager.get_answer_key(version)
            
            if key:
                with st.expander(f"Version {version} ✅"):
                    for subject, answers in key.items():
                        st.write(f"**{subject}:** {' '.join(answers)}")
                    
                    if st.button(f"🗑️ Delete Version {version}", key=f"delete_{version}"):
                        st.session_state.answer_key_manager.delete_answer_key(version)
                        st.success(f"Answer key for version {version} deleted!")
                        st.rerun()
            else:
                st.write(f"**Version {version}:** ❌ Not configured")

def results_dashboard_page():
    # Animated header
    st.markdown("""
    <div class="card">
        <h2 style="text-align: center; color: #2C3E50; margin-bottom: 2rem;">
            📊 Results Dashboard
        </h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Get all results from database
    results_df = st.session_state.db_manager.get_all_results()
    
    if results_df.empty:
        st.markdown("""
        <div class="card" style="background: linear-gradient(135deg, #74b9ff, #0984e3); color: white; text-align: center;">
            <h3>📝 No Results Available</h3>
            <p>Please process some OMR sheets first to view the dashboard</p>
            <div class="loading-dots" style="margin: 1rem auto;">
                <div></div><div></div><div></div><div></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        exam_filter = st.selectbox(
            "Filter by Exam",
            options=["All"] + list(results_df['exam_name'].unique())
        )
    
    with col2:
        version_filter = st.selectbox(
            "Filter by Version",
            options=["All"] + list(results_df['exam_version'].unique())
        )
    
    with col3:
        date_filter = st.date_input("Filter by Date")
    
    # Apply filters
    filtered_df = results_df.copy()
    if exam_filter != "All":
        filtered_df = filtered_df[filtered_df['exam_name'] == exam_filter]
    if version_filter != "All":
        filtered_df = filtered_df[filtered_df['exam_version'] == version_filter]
    
    if filtered_df.empty:
        st.warning("⚠️ No results match the selected filters.")
        return
    
    # Summary metrics
    st.subheader("📈 Summary Statistics")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    total_students = len(filtered_df)
    avg_total = filtered_df['total_score'].mean()
    pass_rate = (filtered_df['total_score'] >= 50).mean() * 100
    highest_score = filtered_df['total_score'].max()
    lowest_score = filtered_df['total_score'].min()
    
    col1.metric("Total Students", total_students)
    col2.metric("Average Score", f"{avg_total:.1f}/100")
    col3.metric("Pass Rate (≥50%)", f"{pass_rate:.1f}%")
    col4.metric("Highest Score", f"{highest_score}/100")
    col5.metric("Lowest Score", f"{lowest_score}/100")
    
    # Charts
    st.subheader("📊 Performance Analysis")
    
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        # Score distribution
        fig_hist = px.histogram(
            filtered_df,
            x='total_score',
            nbins=20,
            title="Score Distribution",
            labels={'total_score': 'Total Score', 'count': 'Number of Students'}
        )
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with chart_col2:
        # Subject-wise performance
        subject_cols = ['math_score', 'english_score', 'science_score', 'social_score', 'general_score']
        subject_means = [filtered_df[col].mean() for col in subject_cols]
        subjects = ['Math', 'English', 'Science', 'Social', 'General']
        
        fig_bar = px.bar(
            x=subjects,
            y=subject_means,
            title="Subject-wise Average Scores",
            labels={'x': 'Subject', 'y': 'Average Score'}
        )
        fig_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)
    
    # Detailed results table
    st.subheader("📋 Detailed Results")
    
    display_df = filtered_df[[
        'student_id', 'exam_name', 'exam_version', 'timestamp',
        'math_score', 'english_score', 'science_score', 'social_score', 'general_score',
        'total_score'
    ]].copy()
    
    display_df.columns = [
        'Student ID', 'Exam', 'Version', 'Timestamp',
        'Math', 'English', 'Science', 'Social', 'General', 'Total'
    ]
    
    st.dataframe(display_df, use_container_width=True)

def export_results_page():
    st.header("📤 Export Results")
    
    results_df = st.session_state.db_manager.get_all_results()
    
    if results_df.empty:
        st.info("📝 No results available for export.")
        return
    
    # Export options
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Export Filters")
        
        exam_filter = st.multiselect(
            "Select Exams",
            options=results_df['exam_name'].unique(),
            default=results_df['exam_name'].unique()
        )
        
        version_filter = st.multiselect(
            "Select Versions",
            options=results_df['exam_version'].unique(),
            default=results_df['exam_version'].unique()
        )
        
        date_range = st.date_input(
            "Date Range",
            value=[results_df['timestamp'].min().date(), results_df['timestamp'].max().date()],
            help="Select the date range for export"
        )
    
    with col2:
        st.subheader("Export Options")
        
        export_format = st.radio(
            "Export Format",
            ["CSV", "Excel", "JSON"]
        )
        
        include_answers = st.checkbox("Include Detected Answers", value=False)
        include_confidence = st.checkbox("Include Confidence Scores", value=False)
    
    # Apply filters
    filtered_df = results_df[
        (results_df['exam_name'].isin(exam_filter)) &
        (results_df['exam_version'].isin(version_filter))
    ]
    
    if len(date_range) == 2:
        start_date, end_date = date_range
        filtered_df = filtered_df[
            (filtered_df['timestamp'].dt.date >= start_date) &
            (filtered_df['timestamp'].dt.date <= end_date)
        ]
    
    if filtered_df.empty:
        st.warning("⚠️ No results match the selected filters.")
        return
    
    # Prepare export data
    export_df = filtered_df[[
        'student_id', 'exam_name', 'exam_version', 'timestamp',
        'math_score', 'english_score', 'science_score', 'social_score', 'general_score',
        'total_score'
    ]].copy()
    
    if include_answers:
        export_df['detected_answers'] = filtered_df['detected_answers']
    
    if include_confidence:
        export_df['confidence_scores'] = filtered_df['confidence_scores']
    
    # Preview
    st.subheader("📋 Export Preview")
    st.dataframe(export_df.head(10), use_container_width=True)
    st.write(f"Total records to export: {len(export_df)}")
    
    # Export buttons
    if export_format == "CSV":
        csv_data = export_df.to_csv(index=False)
        st.download_button(
            label="📥 Download CSV",
            data=csv_data,
            file_name=f"omr_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    elif export_format == "Excel":
        excel_data = convert_df_to_excel(export_df)
        st.download_button(
            label="📥 Download Excel",
            data=excel_data,
            file_name=f"omr_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    
    elif export_format == "JSON":
        json_data = export_df.to_json(orient='records', date_format='iso')
        st.download_button(
            label="📥 Download JSON",
            data=json_data,
            file_name=f"omr_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )

if __name__ == "__main__":
    main()
