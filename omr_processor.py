import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
import math
from PIL import Image
import tempfile
import os

class OMRProcessor:
    def __init__(self):
        self.questions_per_subject = 20
        self.total_questions = 100
        self.subjects = ["Math", "English", "Science", "Social", "General"]
        self.options = ['A', 'B', 'C', 'D']
        
        # Grid configuration (these values may need adjustment based on actual OMR sheets)
        self.grid_rows = 100  # Total questions
        self.grid_cols = 4    # Options A, B, C, D
        
    def process_omr_sheet(self, image_array: np.ndarray, filename: str, answer_key: Dict) -> Dict:
        """
        Main processing function for OMR sheet evaluation
        """
        try:
            # Convert to BGR if needed (OpenCV format)
            if len(image_array.shape) == 3 and image_array.shape[2] == 3:
                # Convert RGB to BGR for OpenCV
                image_bgr = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
            else:
                image_bgr = image_array
            
            # Step 1: Image preprocessing
            preprocessed_image = self.preprocess_image(image_bgr)
            
            # Step 2: Detect OMR grid
            grid_contour = self.detect_omr_grid(preprocessed_image)
            
            if grid_contour is None:
                return {
                    'success': False,
                    'error': 'Could not detect OMR grid in the image'
                }
            
            # Step 3: Extract and correct perspective
            corrected_image = self.correct_perspective(preprocessed_image, grid_contour)
            
            # Step 4: Extract bubble regions
            bubble_regions = self.extract_bubble_regions(corrected_image)
            
            if not bubble_regions:
                return {
                    'success': False,
                    'error': 'Could not extract bubble regions'
                }
            
            # Step 5: Detect marked bubbles
            detected_answers = self.detect_marked_bubbles(bubble_regions)
            
            # Step 6: Calculate scores
            scores = self.calculate_scores(detected_answers, answer_key)
            
            # Step 7: Create visualization overlay
            overlay_image = self.create_overlay_visualization(corrected_image, detected_answers, bubble_regions)
            
            # Save processed image
            processed_image_path = self.save_processed_image(overlay_image, filename)
            
            return {
                'success': True,
                'detected_answers': detected_answers,
                'scores': scores,
                'total_score': sum(scores.values()),
                'processed_image_path': processed_image_path,
                'confidence_scores': self.calculate_confidence_scores(bubble_regions, detected_answers)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Processing error: {str(e)}'
            }
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess the image: resize, convert to grayscale, apply filters
        """
        # Resize image if too large
        height, width = image.shape[:2]
        if width > 1500:
            scale = 1500 / width
            new_width = int(width * scale)
            new_height = int(height * scale)
            image = cv2.resize(image, (new_width, new_height))
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply adaptive threshold
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        return thresh
    
    def detect_omr_grid(self, image: np.ndarray) -> Optional[np.ndarray]:
        """
        Detect the main OMR grid/form boundary
        """
        # Find contours
        contours, _ = cv2.findContours(image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None
        
        # Find the largest rectangular contour
        largest_contour = None
        max_area = 0
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > max_area and area > 10000:  # Minimum area threshold
                # Approximate contour to check if it's roughly rectangular
                peri = cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
                
                if len(approx) >= 4:  # At least 4 corners
                    largest_contour = contour
                    max_area = area
        
        return largest_contour
    
    def correct_perspective(self, image: np.ndarray, contour: np.ndarray) -> np.ndarray:
        """
        Correct perspective distortion using the detected grid contour
        """
        # Get bounding rectangle
        rect = cv2.minAreaRect(contour)
        box = cv2.boxPoints(rect)
        box = box.astype(np.int32)
        
        # Order the points: top-left, top-right, bottom-right, bottom-left
        box = self.order_points(box)
        
        # Calculate the width and height of the new image
        width = max(
            float(np.linalg.norm(box[0] - box[1])),
            float(np.linalg.norm(box[2] - box[3]))
        )
        height = max(
            float(np.linalg.norm(box[0] - box[3])),
            float(np.linalg.norm(box[1] - box[2]))
        )
        
        # Define destination points
        dst = np.array([
            [0, 0],
            [width - 1, 0],
            [width - 1, height - 1],
            [0, height - 1]
        ], dtype="float32")
        
        # Compute perspective transform matrix
        matrix = cv2.getPerspectiveTransform(box.astype("float32"), dst)
        
        # Apply perspective correction
        corrected = cv2.warpPerspective(image, matrix, (int(width), int(height)))
        
        return corrected
    
    def order_points(self, pts: np.ndarray) -> np.ndarray:
        """
        Order points in the order: top-left, top-right, bottom-right, bottom-left
        """
        rect = np.zeros((4, 2), dtype="float32")
        
        # Sum and difference of coordinates
        s = pts.sum(axis=1)
        diff = np.diff(pts, axis=1)
        
        # Top-left point has smallest sum
        rect[0] = pts[np.argmin(s)]
        
        # Bottom-right point has largest sum
        rect[2] = pts[np.argmax(s)]
        
        # Top-right point has smallest difference
        rect[1] = pts[np.argmin(diff)]
        
        # Bottom-left point has largest difference
        rect[3] = pts[np.argmax(diff)]
        
        return rect
    
    def extract_bubble_regions(self, image: np.ndarray) -> List[List[np.ndarray]]:
        """
        Extract individual bubble regions from the corrected image
        """
        height, width = image.shape
        
        # Calculate approximate bubble positions based on grid layout
        # This is a simplified approach - in practice, you might need more sophisticated detection
        
        bubble_regions = []
        
        # Divide image into grid based on expected layout
        margin_top = int(height * 0.1)  # Top margin
        margin_bottom = int(height * 0.05)  # Bottom margin
        margin_left = int(width * 0.1)  # Left margin
        margin_right = int(width * 0.1)  # Right margin
        
        grid_height = height - margin_top - margin_bottom
        grid_width = width - margin_left - margin_right
        
        row_height = grid_height // self.grid_rows
        col_width = grid_width // self.grid_cols
        
        for row in range(self.grid_rows):
            row_bubbles = []
            for col in range(self.grid_cols):
                # Calculate bubble position
                y1 = margin_top + row * row_height
                y2 = y1 + row_height
                x1 = margin_left + col * col_width
                x2 = x1 + col_width
                
                # Extract bubble region
                bubble_region = image[y1:y2, x1:x2]
                row_bubbles.append(bubble_region)
            
            bubble_regions.append(row_bubbles)
        
        return bubble_regions
    
    def detect_marked_bubbles(self, bubble_regions: List[List[np.ndarray]]) -> Dict[str, List[str]]:
        """
        Detect which bubbles are marked for each question
        """
        detected_answers = {subject: [] for subject in self.subjects}
        
        for question_idx, row_bubbles in enumerate(bubble_regions):
            # Calculate subject and question number within subject
            subject_idx = question_idx // self.questions_per_subject
            
            if subject_idx >= len(self.subjects):
                break
                
            subject = self.subjects[subject_idx]
            
            # Analyze each bubble in the row
            bubble_scores = []
            
            for col_idx, bubble in enumerate(row_bubbles):
                if bubble.size == 0:
                    bubble_scores.append(0)
                    continue
                
                # Calculate the ratio of dark pixels (marked bubble has more dark pixels)
                total_pixels = bubble.shape[0] * bubble.shape[1]
                dark_pixels = np.sum(bubble < 128)  # Threshold for "dark"
                dark_ratio = dark_pixels / total_pixels if total_pixels > 0 else 0
                
                bubble_scores.append(dark_ratio)
            
            # Find the bubble with highest dark ratio (most likely to be marked)
            if bubble_scores:
                max_score_idx = np.argmax(bubble_scores)
                max_score = bubble_scores[max_score_idx]
                
                # Only consider it marked if it exceeds threshold
                if max_score > 0.3:  # Adjust threshold as needed
                    detected_answer = self.options[max_score_idx]
                else:
                    detected_answer = ''  # No clear answer detected
            else:
                detected_answer = ''
            
            detected_answers[subject].append(detected_answer)
        
        return detected_answers
    
    def calculate_scores(self, detected_answers: Dict[str, List[str]], answer_key: Dict[str, List[str]]) -> Dict[str, int]:
        """
        Calculate scores by comparing detected answers with answer key
        """
        scores = {}
        
        for subject in self.subjects:
            if subject not in detected_answers or subject not in answer_key:
                scores[subject] = 0
                continue
            
            correct_count = 0
            detected = detected_answers[subject]
            correct = answer_key[subject]
            
            # Compare answers
            for i in range(min(len(detected), len(correct))):
                if detected[i] and detected[i] == correct[i]:
                    correct_count += 1
            
            scores[subject] = correct_count
        
        return scores
    
    def calculate_confidence_scores(self, bubble_regions: List[List[np.ndarray]], detected_answers: Dict[str, List[str]]) -> Dict[str, List[float]]:
        """
        Calculate confidence scores for detected answers
        """
        confidence_scores = {subject: [] for subject in self.subjects}
        
        for question_idx, row_bubbles in enumerate(bubble_regions):
            subject_idx = question_idx // self.questions_per_subject
            
            if subject_idx >= len(self.subjects):
                break
                
            subject = self.subjects[subject_idx]
            
            # Calculate confidence based on the difference between top two choices
            bubble_scores = []
            
            for bubble in row_bubbles:
                if bubble.size == 0:
                    bubble_scores.append(0)
                    continue
                
                total_pixels = bubble.shape[0] * bubble.shape[1]
                dark_pixels = np.sum(bubble < 128)
                dark_ratio = dark_pixels / total_pixels if total_pixels > 0 else 0
                bubble_scores.append(dark_ratio)
            
            if len(bubble_scores) >= 2:
                sorted_scores = sorted(bubble_scores, reverse=True)
                confidence = sorted_scores[0] - sorted_scores[1] if len(sorted_scores) > 1 else sorted_scores[0]
                confidence = max(0, min(1, confidence))  # Clamp between 0 and 1
            else:
                confidence = 0
            
            confidence_scores[subject].append(confidence)
        
        return confidence_scores
    
    def create_overlay_visualization(self, image: np.ndarray, detected_answers: Dict[str, List[str]], bubble_regions: List[List[np.ndarray]]) -> np.ndarray:
        """
        Create an overlay visualization showing detected answers
        """
        # Convert to color image for visualization
        if len(image.shape) == 2:
            overlay = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            overlay = image.copy()
        
        height, width = image.shape[:2]
        
        # Calculate bubble positions (same logic as extraction)
        margin_top = int(height * 0.1)
        margin_bottom = int(height * 0.05)
        margin_left = int(width * 0.1)
        margin_right = int(width * 0.1)
        
        grid_height = height - margin_top - margin_bottom
        grid_width = width - margin_left - margin_right
        
        row_height = grid_height // self.grid_rows
        col_width = grid_width // self.grid_cols
        
        # Draw detected answers
        for question_idx in range(min(self.grid_rows, len(bubble_regions))):
            subject_idx = question_idx // self.questions_per_subject
            question_in_subject = question_idx % self.questions_per_subject
            
            if subject_idx >= len(self.subjects):
                break
            
            subject = self.subjects[subject_idx]
            
            if question_in_subject < len(detected_answers[subject]):
                detected_answer = detected_answers[subject][question_in_subject]
                
                if detected_answer in self.options:
                    answer_idx = self.options.index(detected_answer)
                    
                    # Calculate bubble center
                    y_center = margin_top + question_idx * row_height + row_height // 2
                    x_center = margin_left + answer_idx * col_width + col_width // 2
                    
                    # Draw circle around detected answer
                    cv2.circle(overlay, (x_center, y_center), min(row_height, col_width) // 4, (0, 255, 0), 2)
        
        return overlay
    
    def save_processed_image(self, image: np.ndarray, original_filename: str) -> str:
        """
        Save the processed image with overlay
        """
        try:
            # Create temp directory if it doesn't exist
            temp_dir = "temp_images"
            os.makedirs(temp_dir, exist_ok=True)
            
            # Generate filename
            base_name = os.path.splitext(original_filename)[0]
            processed_filename = f"{base_name}_processed.png"
            file_path = os.path.join(temp_dir, processed_filename)
            
            # Save image
            cv2.imwrite(file_path, image)
            
            return file_path
        except Exception as e:
            print(f"Error saving processed image: {e}")
            return ""
