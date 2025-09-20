"""
OMR Processing Pipeline using OpenCV and NumPy
Handles image preprocessing, bubble detection, and answer extraction
"""
import cv2
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional
import os
from PIL import Image
import json

logger = logging.getLogger(__name__)

class OMRProcessor:
    def __init__(self):
        # OMR sheet configuration
        self.questions_per_subject = 20
        self.subjects = ['math', 'english', 'science', 'social', 'general']
        self.options_per_question = 4  # A, B, C, D
        self.total_questions = 100
        
        # Image processing parameters
        self.min_contour_area = 100
        self.max_contour_area = 2000
        self.aspect_ratio_tolerance = 0.3
        self.fill_threshold = 0.65  # Threshold for considering a bubble filled
        
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocess OMR sheet image with rotation, skew, illumination, and perspective correction
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not read image from {image_path}")
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Enhance contrast using CLAHE
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(blurred)
            
            # Apply adaptive thresholding
            thresh = cv2.adaptiveThreshold(
                enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Detect and correct skew
            corrected = self._correct_skew(thresh)
            
            # Perspective correction (if needed)
            corrected = self._correct_perspective(corrected, image)
            
            # Final noise reduction
            kernel = np.ones((2, 2), np.uint8)
            corrected = cv2.morphologyEx(corrected, cv2.MORPH_CLOSE, kernel)
            
            logger.info(f"Successfully preprocessed image: {image_path}")
            return corrected
            
        except Exception as e:
            logger.error(f"Error preprocessing image {image_path}: {e}")
            raise
    
    def _correct_skew(self, image: np.ndarray) -> np.ndarray:
        """Detect and correct skew in the image"""
        try:
            # Find contours for skew detection
            contours, _ = cv2.findContours(image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter contours by area
            large_contours = [c for c in contours if cv2.contourArea(c) > 1000]
            
            if not large_contours:
                return image
            
            # Find the largest rectangular contour (likely the answer sheet)
            largest_contour = max(large_contours, key=cv2.contourArea)
            
            # Get minimum area rectangle
            rect = cv2.minAreaRect(largest_contour)
            angle = rect[2]
            
            # Correct angle
            if angle < -45:
                angle = 90 + angle
            elif angle > 45:
                angle = angle - 90
            
            # Apply rotation if significant skew detected
            if abs(angle) > 1:
                height, width = image.shape[:2]
                center = (width // 2, height // 2)
                rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
                corrected = cv2.warpAffine(image, rotation_matrix, (width, height), 
                                         flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                logger.info(f"Corrected skew by {angle:.2f} degrees")
                return corrected
            
            return image
            
        except Exception as e:
            logger.warning(f"Skew correction failed: {e}")
            return image
    
    def _correct_perspective(self, binary_image: np.ndarray, original_image: np.ndarray) -> np.ndarray:
        """Apply perspective correction if needed"""
        try:
            # Find contours in binary image
            contours, _ = cv2.findContours(binary_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Find the largest contour (likely the sheet boundary)
            if not contours:
                return binary_image
            
            largest_contour = max(contours, key=cv2.contourArea)
            
            # Approximate contour to polygon
            epsilon = 0.02 * cv2.arcLength(largest_contour, True)
            approx = cv2.approxPolyDP(largest_contour, epsilon, True)
            
            # If we have a quadrilateral, apply perspective correction
            if len(approx) == 4:
                # Order points: top-left, top-right, bottom-right, bottom-left
                points = self._order_points(approx.reshape(4, 2))
                
                # Calculate dimensions for the corrected image
                width = max(
                    float(np.linalg.norm(points[1] - points[0])),
                    float(np.linalg.norm(points[2] - points[3]))
                )
                height = max(
                    float(np.linalg.norm(points[3] - points[0])),
                    float(np.linalg.norm(points[2] - points[1]))
                )
                
                # Destination points for perspective transform
                dst_points = np.array([
                    [0, 0],
                    [width - 1, 0],
                    [width - 1, height - 1],
                    [0, height - 1]
                ], dtype=np.float32)
                
                # Calculate perspective transform matrix
                transform_matrix = cv2.getPerspectiveTransform(
                    points.astype(np.float32), dst_points
                )
                
                # Apply perspective correction
                corrected = cv2.warpPerspective(
                    binary_image, transform_matrix, (int(width), int(height))
                )
                
                logger.info("Applied perspective correction")
                return corrected
            
            return binary_image
            
        except Exception as e:
            logger.warning(f"Perspective correction failed: {e}")
            return binary_image
    
    def _order_points(self, points: np.ndarray) -> np.ndarray:
        """Order points in top-left, top-right, bottom-right, bottom-left order"""
        # Calculate sums and differences
        sums = points.sum(axis=1)
        diffs = np.diff(points, axis=1)
        
        ordered = np.zeros((4, 2), dtype=np.float32)
        ordered[0] = points[np.argmin(sums)]      # top-left (smallest sum)
        ordered[2] = points[np.argmax(sums)]      # bottom-right (largest sum)
        ordered[1] = points[np.argmin(diffs)]     # top-right (smallest diff)
        ordered[3] = points[np.argmax(diffs)]     # bottom-left (largest diff)
        
        return ordered
    
    def detect_bubbles(self, processed_image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect bubble regions using contour analysis
        Returns list of (x, y, width, height) for each detected bubble
        """
        try:
            # Invert image (bubbles should be dark)
            inverted = cv2.bitwise_not(processed_image)
            
            # Find contours
            contours, _ = cv2.findContours(inverted, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            bubbles = []
            
            for contour in contours:
                area = cv2.contourArea(contour)
                
                # Filter by area
                if self.min_contour_area <= area <= self.max_contour_area:
                    # Get bounding rectangle
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Check aspect ratio (bubbles should be roughly circular)
                    aspect_ratio = w / h
                    if 0.7 <= aspect_ratio <= 1.3:  # Allow some variation for circles
                        # Check if contour is roughly circular
                        perimeter = cv2.arcLength(contour, True)
                        if perimeter > 0:
                            circularity = 4 * np.pi * area / (perimeter * perimeter)
                            if circularity > 0.4:  # Reasonable circularity threshold
                                bubbles.append((x, y, w, h))
            
            # Sort bubbles by position (top to bottom, left to right)
            bubbles.sort(key=lambda b: (b[1], b[0]))
            
            logger.info(f"Detected {len(bubbles)} bubble candidates")
            return bubbles
            
        except Exception as e:
            logger.error(f"Error detecting bubbles: {e}")
            return []
    
    def extract_answers(self, processed_image: np.ndarray, bubbles: List[Tuple[int, int, int, int]]) -> Tuple[Dict[str, List[str]], Dict[str, List[float]]]:
        """
        Extract answers from detected bubbles with confidence scoring
        """
        try:
            answers = {subject: [] for subject in self.subjects}
            confidence_scores = {subject: [] for subject in self.subjects}
            
            # Group bubbles by questions (assuming 4 bubbles per question)
            questions = []
            for i in range(0, len(bubbles), 4):
                question_bubbles = bubbles[i:i+4]
                if len(question_bubbles) == 4:
                    questions.append(question_bubbles)
            
            if len(questions) != self.total_questions:
                logger.warning(f"Expected {self.total_questions} questions, found {len(questions)}")
            
            # Process each question
            for q_idx, question_bubbles in enumerate(questions):
                if q_idx >= self.total_questions:
                    break
                
                # Determine which subject this question belongs to
                subject_idx = q_idx // self.questions_per_subject
                if subject_idx >= len(self.subjects):
                    continue
                
                subject = self.subjects[subject_idx]
                
                # Analyze each bubble for this question
                bubble_fills = []
                for bubble in question_bubbles:
                    x, y, w, h = bubble
                    # Extract bubble region
                    bubble_region = processed_image[y:y+h, x:x+w]
                    
                    # Calculate fill ratio (black pixels / total pixels)
                    if bubble_region.size > 0:
                        black_pixels = np.sum(bubble_region == 0)
                        total_pixels = bubble_region.size
                        fill_ratio = black_pixels / total_pixels
                        bubble_fills.append(fill_ratio)
                    else:
                        bubble_fills.append(0.0)
                
                # Determine answer based on highest fill ratio
                if bubble_fills:
                    max_fill_idx = np.argmax(bubble_fills)
                    max_fill_ratio = bubble_fills[max_fill_idx]
                    
                    # Check if bubble is sufficiently filled
                    if max_fill_ratio >= self.fill_threshold:
                        answer_options = ['A', 'B', 'C', 'D']
                        detected_answer = answer_options[max_fill_idx]
                        confidence = min(max_fill_ratio, 1.0)
                    else:
                        detected_answer = 'X'  # No clear answer
                        confidence = 0.0
                    
                    answers[subject].append(detected_answer)
                    confidence_scores[subject].append(confidence)
                else:
                    answers[subject].append('X')
                    confidence_scores[subject].append(0.0)
            
            # Ensure all subjects have correct number of answers
            for subject in self.subjects:
                while len(answers[subject]) < self.questions_per_subject:
                    answers[subject].append('X')
                    confidence_scores[subject].append(0.0)
                
                # Truncate if too many
                answers[subject] = answers[subject][:self.questions_per_subject]
                confidence_scores[subject] = confidence_scores[subject][:self.questions_per_subject]
            
            logger.info("Successfully extracted answers from OMR sheet")
            return answers, confidence_scores
            
        except Exception as e:
            logger.error(f"Error extracting answers: {e}")
            # Return empty answers on error
            empty_answers = {subject: ['X'] * self.questions_per_subject for subject in self.subjects}
            empty_confidence = {subject: [0.0] * self.questions_per_subject for subject in self.subjects}
            return empty_answers, empty_confidence
    
    def evaluate_answers(self, detected_answers: Dict[str, List[str]], 
                        answer_key: Dict[str, List[str]]) -> Dict[str, float]:
        """
        Evaluate detected answers against answer key
        """
        try:
            scores = {}
            
            for subject in self.subjects:
                if subject not in answer_key or subject not in detected_answers:
                    scores[subject] = 0.0
                    continue
                
                correct_answers = 0
                subject_key = answer_key[subject]
                subject_detected = detected_answers[subject]
                
                # Compare each answer
                for i in range(min(len(subject_key), len(subject_detected))):
                    if subject_detected[i] == subject_key[i]:
                        correct_answers += 1
                
                # Calculate score (each correct answer = 1 point)
                scores[subject] = float(correct_answers)
            
            logger.info(f"Evaluation completed. Scores: {scores}")
            return scores
            
        except Exception as e:
            logger.error(f"Error evaluating answers: {e}")
            return {subject: 0.0 for subject in self.subjects}
    
    def save_rectified_image(self, processed_image: np.ndarray, 
                           detected_answers: Dict[str, List[str]],
                           bubbles: List[Tuple[int, int, int, int]],
                           output_path: str) -> bool:
        """
        Save rectified image with answer overlays for audit
        """
        try:
            # Convert binary image to BGR for colored overlays
            overlay_image = cv2.cvtColor(processed_image, cv2.COLOR_GRAY2BGR)
            
            # Draw detected bubbles and answers
            question_idx = 0
            for subject_idx, subject in enumerate(self.subjects):
                for q in range(self.questions_per_subject):
                    if question_idx * 4 + 3 < len(bubbles):
                        question_bubbles = bubbles[question_idx * 4:(question_idx + 1) * 4]
                        detected_answer = detected_answers[subject][q]
                        
                        # Draw all bubbles for this question
                        for bubble_idx, (x, y, w, h) in enumerate(question_bubbles):
                            color = (0, 255, 0) if detected_answer == ['A', 'B', 'C', 'D'][bubble_idx] else (0, 0, 255)
                            cv2.rectangle(overlay_image, (x, y), (x + w, y + h), color, 2)
                            
                            # Add answer text
                            if detected_answer == ['A', 'B', 'C', 'D'][bubble_idx]:
                                cv2.putText(overlay_image, detected_answer, (x - 10, y - 5),
                                          cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                        
                        question_idx += 1
            
            # Save the overlay image
            success = cv2.imwrite(output_path, overlay_image)
            
            if success:
                logger.info(f"Rectified image saved to: {output_path}")
            else:
                logger.error(f"Failed to save rectified image to: {output_path}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error saving rectified image: {e}")
            return False
    
    def process_omr_sheet(self, image_path: str, output_path: str) -> Tuple[Dict[str, List[str]], Dict[str, List[float]], bool]:
        """
        Complete OMR processing pipeline
        """
        try:
            # Preprocess image
            processed_image = self.preprocess_image(image_path)
            
            # Detect bubbles
            bubbles = self.detect_bubbles(processed_image)
            
            if not bubbles:
                logger.error("No bubbles detected in the image")
                return {}, {}, False
            
            # Extract answers
            detected_answers, confidence_scores = self.extract_answers(processed_image, bubbles)
            
            # Save rectified image with overlays
            self.save_rectified_image(processed_image, detected_answers, bubbles, output_path)
            
            logger.info(f"OMR processing completed successfully for {image_path}")
            return detected_answers, confidence_scores, True
            
        except Exception as e:
            logger.error(f"Error in OMR processing pipeline: {e}")
            return {}, {}, False