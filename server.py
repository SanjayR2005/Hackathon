#!/usr/bin/env python3
"""
Modern OMR Evaluator Server
Serves both the modern frontend and integrates with Streamlit backend
"""

import os
import sys
import subprocess
import threading
import time
from flask import Flask, render_template, send_from_directory, jsonify, request
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.static_folder = '.'

# Global variable to store Streamlit process
streamlit_process = None

def start_streamlit():
    """Start Streamlit app in background"""
    global streamlit_process
    try:
        streamlit_process = subprocess.Popen([
            sys.executable, '-m', 'streamlit', 'run', 'app.py',
            '--server.port=5001',
            '--server.address=0.0.0.0',
            '--server.headless=true',
            '--server.enableXsrfProtection=false'
        ])
        logger.info("Streamlit started on port 5001")
    except Exception as e:
        logger.error(f"Failed to start Streamlit: {e}")

@app.route('/')
def index():
    """Serve the modern frontend"""
    return send_from_directory('.', 'index.html')

@app.route('/styles.css')
def styles():
    """Serve CSS file"""
    return send_from_directory('.', 'styles.css')

@app.route('/script.js')
def script():
    """Serve JavaScript file"""
    return send_from_directory('.', 'script.js')

@app.route('/streamlit')
def streamlit_redirect():
    """Redirect to Streamlit app"""
    return '''
    <html>
        <head>
            <title>OMR Evaluator - Processing Interface</title>
            <style>
                body { 
                    margin: 0; 
                    font-family: 'Inter', sans-serif; 
                    background: #0a0a0a; 
                    color: white;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    height: 100vh;
                }
                .redirect-message {
                    text-align: center;
                    padding: 2rem;
                    border: 1px solid rgba(102, 126, 234, 0.3);
                    border-radius: 16px;
                    background: rgba(255, 255, 255, 0.05);
                    backdrop-filter: blur(10px);
                }
                .btn {
                    display: inline-block;
                    padding: 1rem 2rem;
                    background: linear-gradient(135deg, #667eea, #764ba2);
                    color: white;
                    text-decoration: none;
                    border-radius: 8px;
                    margin-top: 1rem;
                    transition: all 0.3s ease;
                }
                .btn:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
                }
            </style>
        </head>
        <body>
            <div class="redirect-message">
                <h2>Processing Interface</h2>
                <p>Click below to access the OMR processing interface</p>
                <a href="http://localhost:5001" target="_blank" class="btn">Open Processing Interface</a>
                <br><br>
                <small>The processing interface will open in a new tab</small>
            </div>
            <script>
                setTimeout(() => {
                    window.open('http://localhost:5001', '_blank');
                }, 1000);
            </script>
        </body>
    </html>
    '''

@app.route('/api/upload', methods=['POST'])
def upload_files():
    """Handle file uploads from modern frontend"""
    try:
        files = request.files.getlist('files[]')
        if not files:
            return jsonify({'error': 'No files uploaded'}), 400
        
        # Here you would process the files or redirect to Streamlit
        # For now, we'll just return success and redirect to Streamlit
        return jsonify({
            'success': True,
            'message': f'{len(files)} files received',
            'redirect_url': '/streamlit'
        })
    except Exception as e:
        logger.error(f"Upload error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'streamlit_running': streamlit_process is not None and streamlit_process.poll() is None
    })

@app.errorhandler(404)
def not_found(error):
    """Custom 404 page"""
    return '''
    <html>
        <head>
            <title>Page Not Found - OMR Evaluator</title>
            <style>
                body { 
                    margin: 0; 
                    font-family: 'Inter', sans-serif; 
                    background: #0a0a0a; 
                    color: white;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    height: 100vh;
                    text-align: center;
                }
                .error-content {
                    padding: 2rem;
                }
                .btn {
                    display: inline-block;
                    padding: 1rem 2rem;
                    background: linear-gradient(135deg, #667eea, #764ba2);
                    color: white;
                    text-decoration: none;
                    border-radius: 8px;
                    margin-top: 1rem;
                }
            </style>
        </head>
        <body>
            <div class="error-content">
                <h1>404 - Page Not Found</h1>
                <p>The page you're looking for doesn't exist.</p>
                <a href="/" class="btn">Return Home</a>
            </div>
        </body>
    </html>
    ''', 404

def cleanup():
    """Cleanup function to terminate Streamlit process"""
    global streamlit_process
    if streamlit_process:
        streamlit_process.terminate()
        streamlit_process.wait()
        logger.info("Streamlit process terminated")

if __name__ == '__main__':
    try:
        # Start Streamlit in background
        logger.info("Starting OMR Evaluator Server...")
        streamlit_thread = threading.Thread(target=start_streamlit, daemon=True)
        streamlit_thread.start()
        
        # Give Streamlit time to start
        time.sleep(3)
        
        # Start Flask server
        logger.info("Starting Flask server on port 5000...")
        app.run(host='0.0.0.0', port=5000, debug=False)
        
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        cleanup()
    except Exception as e:
        logger.error(f"Server error: {e}")
        cleanup()