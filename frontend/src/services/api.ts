import axios from 'axios';
import { StudentResult, UploadSheetResponse, AnswerKeyUpload, StatsResponse, ApiError } from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';
const API_KEY = process.env.REACT_APP_API_KEY || 'demo-api-key';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
    'X-API-Key': API_KEY,
  },
});

// Helper function to handle API errors
const handleApiError = (error: any): ApiError => {
  if (error.response?.data) {
    return error.response.data;
  }
  return {
    error: 'Network Error',
    details: error.message || 'Failed to connect to server',
    status_code: 500,
  };
};

export const apiService = {
  // Upload OMR sheet
  async uploadSheet(file: File, studentId: string, examVersion: number): Promise<UploadSheetResponse> {
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('student_id', studentId);
      formData.append('exam_version', examVersion.toString());

      const response = await api.post('/upload-sheet', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  },

  // Upload answer key
  async uploadAnswerKey(answerKey: AnswerKeyUpload): Promise<any> {
    try {
      const response = await api.post('/upload-answer-key', answerKey);
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  },

  // Get all results
  async getAllResults(filters?: {
    exam_version?: number;
    subject?: string;
    min_subject_score?: number;
  }): Promise<StudentResult[]> {
    try {
      const response = await api.get('/results', { params: filters });
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  },

  // Get student result
  async getStudentResult(studentId: string): Promise<StudentResult> {
    try {
      const response = await api.get(`/results/${studentId}`);
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  },

  // Get statistics
  async getStatistics(): Promise<StatsResponse> {
    try {
      const response = await api.get('/stats');
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  },

  // Export CSV
  async exportCSV(): Promise<Blob> {
    try {
      const response = await api.get('/export-csv', {
        responseType: 'blob',
      });
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  },

  // Get processed image
  async getProcessedImage(filename: string): Promise<string> {
    try {
      const response = await api.get(`/processed-image/${filename}`, {
        responseType: 'blob',
      });
      return URL.createObjectURL(response.data);
    } catch (error) {
      throw handleApiError(error);
    }
  },

  // Health check
  async healthCheck(): Promise<any> {
    try {
      const response = await api.get('/health');
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  },
};