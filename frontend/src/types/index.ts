export interface SubjectScore {
  math: number;
  english: number;
  science: number;
  social: number;
  general: number;
}

export interface StudentResult {
  student_id: string;
  subject_scores: SubjectScore;
  total_score: number;
  exam_version: number;
  processed_at: string;
  processed_image_path?: string;
  detected_answers?: { [key: string]: string[] };
  confidence_scores?: { [key: string]: number[] };
}

export interface UploadSheetResponse {
  student_id: string;
  subject_scores: SubjectScore;
  total_score: number;
  exam_version: number;
  status: string;
  message: string;
  processed_image_path: string;
}

export interface AnswerKeyUpload {
  exam_version: number;
  answers: {
    math: string[];
    english: string[];
    science: string[];
    social: string[];
    general: string[];
  };
}

export interface StatsResponse {
  total_students: number;
  average_score: number;
  highest_score: number;
  lowest_score: number;
  topper: {
    student_id: string;
    total_score: number;
  };
  subject_averages: SubjectScore;
  score_distribution: { [key: string]: number };
  exam_version_distribution: { [key: string]: number };
}

export interface ApiError {
  error: string;
  details: string;
  status_code: number;
}