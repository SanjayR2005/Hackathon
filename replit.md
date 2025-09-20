# OMR Answer Sheet Processing System

## Overview

This is a comprehensive Optical Mark Recognition (OMR) system built with Streamlit that processes and evaluates answer sheets for educational assessments. The system can automatically detect filled bubbles on answer sheets, compare them against answer keys, calculate scores across multiple subjects (Math, English, Science, Social, General), and provide detailed analytics and visualizations of student performance. The application supports batch processing of multiple answer sheets and provides exportable results in Excel format.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application providing an interactive user interface
- **UI Components**: Custom CSS design system using Inter font and professional neutral color palette
- **Visualization**: Plotly for interactive charts and graphs (score distributions, subject performance)
- **File Handling**: Support for image uploads with validation and batch processing capabilities

### Backend Architecture
- **Core Processing**: OpenCV-based image processing pipeline for OMR sheet analysis
- **Image Processing Pipeline**:
  - Image preprocessing and perspective correction
  - OMR grid detection using contour analysis
  - Bubble region extraction and filled bubble detection
  - Answer extraction with confidence scoring
- **Scoring System**: Subject-wise scoring (20 questions per subject, 100 total questions)
- **Data Models**: 
  - OMRProcessor for image analysis
  - AnswerKeyManager for exam version management
  - DatabaseManager for result persistence

### Data Storage Solutions
- **Database**: SQLite database with two main tables:
  - `results` table: Stores student results, scores, detected answers, and confidence scores
  - `answer_keys` table: Stores exam versions and corresponding answer keys
- **File Storage**: Processed images stored locally with path references in database
- **Data Format**: JSON serialization for complex data structures (answers, confidence scores)

### Authentication and Authorization
- No authentication system implemented - designed for internal/controlled use

## External Dependencies

### Core Libraries
- **Computer Vision**: OpenCV (cv2) for image processing and OMR detection
- **Image Processing**: PIL (Pillow) for image format handling and manipulation
- **Data Processing**: Pandas and NumPy for data manipulation and numerical operations
- **Web Framework**: Streamlit for web application interface and components

### Visualization and Export
- **Charts**: Plotly Express and Plotly Graph Objects for interactive data visualizations
- **Excel Export**: openpyxl for Excel file generation and formatting
- **File Handling**: Base64 encoding for download link generation

### Database and Storage
- **Database**: SQLite3 (built-in Python) for local data persistence
- **File Management**: tempfile and os modules for temporary file handling during processing

### Development and Utility
- **Type Hints**: Python typing module for better code documentation and IDE support
- **Date/Time**: datetime module for timestamp management
- **Data Encoding**: JSON for structured data serialization

The system is designed as a self-contained application with minimal external service dependencies, making it suitable for offline or controlled network environments typical in educational institutions.