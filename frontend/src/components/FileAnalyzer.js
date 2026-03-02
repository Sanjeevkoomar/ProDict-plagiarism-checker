import React, { useState, useRef } from 'react';
import {
    Container,
    Paper,
    Typography,
    Button,
    Grid,
    Alert,
    CircularProgress,
    Card,
    CardContent,
    Box,
    LinearProgress,
    Divider,
    List,
    ListItem,
    ListItemText,
    Chip,
    Tooltip,
} from '@mui/material';
import {
    CloudUpload as UploadIcon,
    Description as FileIcon,
    Download as DownloadIcon,
    CheckCircle as CheckIcon,
    Warning as WarningIcon,
    Error as ErrorIcon,
    Psychology as AIIcon,
    Spellcheck as GrammarIcon,
    Assessment as ScoreIcon,
    FindInPage as DetailedIcon,
} from '@mui/icons-material';
import { analyzeFile, generateReport, generateDetailedReport } from '../services/api';

const FileAnalyzer = () => {
    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [downloadingPdf, setDownloadingPdf] = useState(false);
    const [downloadingDetailed, setDownloadingDetailed] = useState(false);
    const [results, setResults] = useState(null);
    const [error, setError] = useState(null);
    const fileInputRef = useRef(null);

    const supportedTypes = ['.pdf', '.docx', '.doc', '.txt'];

    const handleFileSelect = (event) => {
        const selectedFile = event.target.files[0];
        if (selectedFile) {
            const ext = '.' + selectedFile.name.split('.').pop().toLowerCase();
            if (supportedTypes.includes(ext)) {
                setFile(selectedFile);
                setError(null);
                setResults(null);
            } else {
                setError(`Unsupported file type. Please upload: ${supportedTypes.join(', ')}`);
                setFile(null);
            }
        }
    };

    const handleDrop = (event) => {
        event.preventDefault();
        const droppedFile = event.dataTransfer.files[0];
        if (droppedFile) {
            const ext = '.' + droppedFile.name.split('.').pop().toLowerCase();
            if (supportedTypes.includes(ext)) {
                setFile(droppedFile);
                setError(null);
                setResults(null);
            } else {
                setError(`Unsupported file type. Please upload: ${supportedTypes.join(', ')}`);
            }
        }
    };

    const handleDragOver = (event) => {
        event.preventDefault();
    };

    const handleAnalyze = async () => {
        if (!file) {
            setError('Please select a file first');
            return;
        }

        setLoading(true);
        setError(null);

        try {
            const data = await analyzeFile(file);
            setResults(data);
        } catch (err) {
            setError(err.response?.data?.error || 'Analysis failed. Please try again.');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const handleDownloadReport = async () => {
        if (!file) return;

        setDownloadingPdf(true);
        try {
            const blob = await generateReport(file);
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `analysis_report_${file.name.split('.')[0]}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        } catch (err) {
            setError('Failed to generate PDF report. Please try again.');
            console.error(err);
        } finally {
            setDownloadingPdf(false);
        }
    };

    const handleDownloadDetailedReport = async () => {
        if (!file) return;

        setDownloadingDetailed(true);
        try {
            const blob = await generateDetailedReport(file);
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `detailed_report_${file.name.split('.')[0]}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        } catch (err) {
            setError('Failed to generate detailed report. Please try again.');
            console.error(err);
        } finally {
            setDownloadingDetailed(false);
        }
    };

    const getScoreColor = (score) => {
        if (score >= 70) return 'success';
        if (score >= 40) return 'warning';
        return 'error';
    };

    const getScoreIcon = (score) => {
        if (score >= 70) return <CheckIcon color="success" />;
        if (score >= 40) return <WarningIcon color="warning" />;
        return <ErrorIcon color="error" />;
    };

    const ScoreDisplay = ({ score, label }) => (
        <Box sx={{ mb: 2 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                <Typography variant="body2">{label}</Typography>
                <Typography variant="body2" fontWeight="bold">{score}%</Typography>
            </Box>
            <LinearProgress
                variant="determinate"
                value={score}
                color={getScoreColor(score)}
                sx={{ height: 10, borderRadius: 5 }}
            />
        </Box>
    );

    return (
        <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
            <Typography variant="h4" gutterBottom>
                Document Analysis
            </Typography>
            <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
                Upload your project report to check for AI-generated content, grammar issues, and get an overall quality score.
            </Typography>

            <Grid container spacing={3}>
                {/* Upload Section */}
                <Grid item xs={12} md={6}>
                    <Paper
                        sx={{
                            p: 3,
                            border: '2px dashed',
                            borderColor: file ? 'primary.main' : 'grey.300',
                            backgroundColor: file ? 'primary.50' : 'background.paper',
                            cursor: 'pointer',
                            transition: 'all 0.3s ease',
                            '&:hover': {
                                borderColor: 'primary.main',
                                backgroundColor: 'action.hover',
                            },
                        }}
                        onDrop={handleDrop}
                        onDragOver={handleDragOver}
                        onClick={() => fileInputRef.current?.click()}
                    >
                        <input
                            type="file"
                            ref={fileInputRef}
                            onChange={handleFileSelect}
                            accept=".pdf,.docx,.doc,.txt"
                            style={{ display: 'none' }}
                        />
                        <Box sx={{ textAlign: 'center', py: 4 }}>
                            <UploadIcon sx={{ fontSize: 60, color: 'primary.main', mb: 2 }} />
                            <Typography variant="h6" gutterBottom>
                                {file ? file.name : 'Drop your file here'}
                            </Typography>
                            <Typography variant="body2" color="text.secondary">
                                or click to browse
                            </Typography>
                            <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
                                Supported: PDF, DOCX, DOC, TXT
                            </Typography>
                        </Box>
                    </Paper>

                    {file && (
                        <Card sx={{ mt: 2 }}>
                            <CardContent>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                                    <FileIcon color="primary" />
                                    <Box sx={{ flexGrow: 1 }}>
                                        <Typography variant="body1">{file.name}</Typography>
                                        <Typography variant="caption" color="text.secondary">
                                            {(file.size / 1024).toFixed(2)} KB
                                        </Typography>
                                    </Box>
                                    <Button
                                        variant="text"
                                        color="error"
                                        size="small"
                                        onClick={(e) => {
                                            e.stopPropagation();
                                            setFile(null);
                                            setResults(null);
                                        }}
                                    >
                                        Remove
                                    </Button>
                                </Box>
                            </CardContent>
                        </Card>
                    )}

                    <Box sx={{ mt: 2, display: 'flex', gap: 2 }}>
                        <Button
                            fullWidth
                            variant="contained"
                            onClick={handleAnalyze}
                            disabled={!file || loading}
                            startIcon={loading ? <CircularProgress size={20} /> : <ScoreIcon />}
                        >
                            {loading ? 'Analyzing...' : 'Analyze Document'}
                        </Button>
                    </Box>

                    {error && (
                        <Alert severity="error" sx={{ mt: 2 }}>
                            {error}
                        </Alert>
                    )}
                </Grid>

                {/* Results Section */}
                <Grid item xs={12} md={6}>
                    {results ? (
                        <Paper sx={{ p: 3 }}>
                            {/* Overall Score */}
                            <Box sx={{ textAlign: 'center', mb: 3 }}>
                                <Typography variant="h6" gutterBottom>
                                    Overall Quality Score
                                </Typography>
                                <Box
                                    sx={{
                                        width: 150,
                                        height: 150,
                                        borderRadius: '50%',
                                        border: 4,
                                        borderColor: `${getScoreColor(results.overall_score)}.main`,
                                        display: 'flex',
                                        alignItems: 'center',
                                        justifyContent: 'center',
                                        mx: 'auto',
                                        mb: 2,
                                    }}
                                >
                                    <Typography variant="h2" color={`${getScoreColor(results.overall_score)}.main`}>
                                        {results.overall_score}%
                                    </Typography>
                                </Box>
                                <Chip
                                    icon={getScoreIcon(results.overall_score)}
                                    label={results.overall_score >= 70 ? 'Good Quality' : results.overall_score >= 40 ? 'Needs Review' : 'Poor Quality'}
                                    color={getScoreColor(results.overall_score)}
                                    variant="outlined"
                                />
                            </Box>

                            <Divider sx={{ my: 2 }} />

                            {/* Score Breakdown */}
                            <Typography variant="subtitle1" gutterBottom>
                                Score Breakdown
                            </Typography>
                            {results.analysis_breakdown && (
                                <>
                                    <ScoreDisplay
                                        score={results.analysis_breakdown.originality_score}
                                        label="Originality (Human-written)"
                                    />
                                    <ScoreDisplay
                                        score={results.analysis_breakdown.grammar_score}
                                        label="Grammar Quality"
                                    />
                                    <ScoreDisplay
                                        score={results.analysis_breakdown.writing_quality}
                                        label="Writing Quality"
                                    />
                                </>
                            )}

                            <Divider sx={{ my: 2 }} />

                            {/* File Info */}
                            <Typography variant="subtitle1" gutterBottom>
                                Document Info
                            </Typography>
                            <List dense>
                                <ListItem>
                                    <ListItemText
                                        primary="Word Count"
                                        secondary={results.file_info?.word_count?.toLocaleString()}
                                    />
                                </ListItem>
                                <ListItem>
                                    <ListItemText
                                        primary="Character Count"
                                        secondary={results.file_info?.char_count?.toLocaleString()}
                                    />
                                </ListItem>
                                <ListItem>
                                    <ListItemText
                                        primary="Estimated Pages"
                                        secondary={results.file_info?.pages}
                                    />
                                </ListItem>
                            </List>

                            <Divider sx={{ my: 2 }} />

                            {/* AI Detection */}
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                                <AIIcon color="primary" />
                                <Typography variant="subtitle1">AI Detection</Typography>
                            </Box>
                            <Alert
                                severity={results.ai_detection?.is_ai_generated ? 'warning' : 'success'}
                                sx={{ mb: 2 }}
                            >
                                {results.ai_detection?.is_ai_generated
                                    ? `${results.ai_detection.ai_probability}% probability of AI-generated content`
                                    : `Low AI probability (${results.ai_detection?.ai_probability}%) - Appears human-written`}
                            </Alert>

                            {/* Grammar Check */}
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                                <GrammarIcon color="primary" />
                                <Typography variant="subtitle1">Grammar Check</Typography>
                            </Box>
                            <Alert
                                severity={results.grammar_check?.error_count > 5 ? 'warning' : 'success'}
                                sx={{ mb: 2 }}
                            >
                                {results.grammar_check?.error_count || 0} grammar issue(s) found
                                {results.grammar_check?.warning && (
                                    <Typography variant="caption" display="block">
                                        Note: {results.grammar_check.warning}
                                    </Typography>
                                )}
                            </Alert>

                            {/* Download Report Button */}
                            <Button
                                fullWidth
                                variant="outlined"
                                color="primary"
                                startIcon={downloadingPdf ? <CircularProgress size={20} /> : <DownloadIcon />}
                                onClick={handleDownloadReport}
                                disabled={downloadingPdf}
                                sx={{ mt: 2 }}
                            >
                                {downloadingPdf ? 'Generating PDF...' : 'Download PDF Report'}
                            </Button>
                            
                            {/* Detailed Page-by-Page Report Button */}
                            <Tooltip title="Get detailed page-by-page analysis with highlighted issues, corrections, and suggestions to reach 100% quality">
                                <Button
                                    fullWidth
                                    variant="contained"
                                    color="secondary"
                                    startIcon={downloadingDetailed ? <CircularProgress size={20} /> : <DetailedIcon />}
                                    onClick={handleDownloadDetailedReport}
                                    disabled={downloadingDetailed}
                                    sx={{ mt: 1 }}
                                >
                                    {downloadingDetailed ? 'Generating Detailed Report...' : 'Download Detailed Report (Page-by-Page)'}
                                </Button>
                            </Tooltip>
                            
                            <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block', textAlign: 'center' }}>
                                The detailed report shows each page with highlighted AI content, grammar errors, corrections, and improvement suggestions.
                            </Typography>
                        </Paper>
                    ) : (
                        <Paper
                            sx={{
                                p: 3,
                                height: '100%',
                                minHeight: 400,
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                backgroundColor: 'grey.50',
                            }}
                        >
                            <Box sx={{ textAlign: 'center' }}>
                                <ScoreIcon sx={{ fontSize: 60, color: 'grey.400', mb: 2 }} />
                                <Typography variant="h6" color="text.secondary">
                                    Upload a document to see analysis results
                                </Typography>
                            </Box>
                        </Paper>
                    )}
                </Grid>
            </Grid>
        </Container>
    );
};

export default FileAnalyzer;
