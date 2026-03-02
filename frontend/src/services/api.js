import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const analyzeTexts = async (texts, threshold = 0.8, options = {}) => {
    try {
        const response = await api.post('/analyze/', {
            texts,
            threshold,
            check_grammar: options.checkGrammar ?? true,
            check_ai: options.checkAI ?? true,
        });
        return response.data;
    } catch (error) {
        console.error('Analysis failed:', error);
        throw error;
    }
};

export const getModels = async () => {
    try {
        const response = await api.get('/models/');
        return response.data;
    } catch (error) {
        console.error('Failed to fetch models:', error);
        throw error;
    }
};

export const analyzeFile = async (file) => {
    try {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await axios.post(`${API_BASE_URL}/analyze-file/`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    } catch (error) {
        console.error('File analysis failed:', error);
        throw error;
    }
};

export const generateReport = async (file) => {
    try {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await axios.post(`${API_BASE_URL}/generate-report/`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
            responseType: 'blob',
        });
        return response.data;
    } catch (error) {
        console.error('Report generation failed:', error);
        throw error;
    }
};

export const analyzeFileDetailed = async (file) => {
    try {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await axios.post(`${API_BASE_URL}/analyze-file-detailed/`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    } catch (error) {
        console.error('Detailed file analysis failed:', error);
        throw error;
    }
};

export const generateDetailedReport = async (file) => {
    try {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await axios.post(`${API_BASE_URL}/generate-detailed-report/`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
            responseType: 'blob',
        });
        return response.data;
    } catch (error) {
        console.error('Detailed report generation failed:', error);
        throw error;
    }
};