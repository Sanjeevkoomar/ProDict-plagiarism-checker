import React, { useState } from 'react';
import {
    Container,
    Paper,
    Typography,
    TextField,
    Button,
    Grid,
    Slider,
    FormControlLabel,
    Switch,
    Alert,
    CircularProgress,
    Card,
    CardContent,
    Chip,
    Divider,
    Box,
} from '@mui/material';
import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    ResponsiveContainer,
    Cell,
} from 'recharts';
import { analyzeTexts } from '../services/api';

const PlagiarismAnalyzer = () => {
    const [texts, setTexts] = useState(['', '']);
    const [threshold, setThreshold] = useState(0.8);
    const [options, setOptions] = useState({
        checkGrammar: true,
        checkAI: true,
    });
    const [loading, setLoading] = useState(false);
    const [results, setResults] = useState(null);
    const [error, setError] = useState(null);

    const handleAddText = () => {
        setTexts([...texts, '']);
    };

    const handleRemoveText = (index) => {
        if (texts.length > 2) {
            const newTexts = texts.filter((_, i) => i !== index);
            setTexts(newTexts);
        }
    };

    const handleTextChange = (index, value) => {
        const newTexts = [...texts];
        newTexts[index] = value;
        setTexts(newTexts);
    };

    const handleAnalyze = async () => {
        // Filter out empty texts
        const nonEmptyTexts = texts.filter(text => text.trim().length > 0);
        
        if (nonEmptyTexts.length < 2) {
            setError('Please enter at least 2 non-empty texts');
            return;
        }

        setLoading(true);
        setError(null);
        
        try {
            const data = await analyzeTexts(nonEmptyTexts, threshold, options);
            setResults(data);
        } catch (err) {
            setError('Analysis failed. Please try again.');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const getColorForSimilarity = (value) => {
        if (value < 0.6) return '#4caf50'; // Green
        if (value < 0.8) return '#ff9800'; // Orange
        return '#f44336'; // Red
    };

    const prepareChartData = () => {
        if (!results?.plagiarism?.clone_pairs) return [];
        
        return results.plagiarism.clone_pairs.map(pair => ({
            name: `Text ${pair.text1_index + 1} - Text ${pair.text2_index + 1}`,
            similarity: (pair.similarity * 100).toFixed(1),
            color: getColorForSimilarity(pair.similarity),
        }));
    };

    return (
        <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
            <Typography variant="h4" gutterBottom>
                Plagiarism Detection System
            </Typography>
            
            <Grid container spacing={3}>
                {/* Input Section */}
                <Grid item xs={12} md={8}>
                    <Paper sx={{ p: 3 }}>
                        <Typography variant="h6" gutterBottom>
                            Enter Texts to Analyze
                        </Typography>
                        
                        {texts.map((text, index) => (
                            <Grid container spacing={2} key={index} sx={{ mb: 2 }}>
                                <Grid item xs={10}>
                                    <TextField
                                        fullWidth
                                        multiline
                                        rows={3}
                                        label={`Text ${index + 1}`}
                                        value={text}
                                        onChange={(e) => handleTextChange(index, e.target.value)}
                                        variant="outlined"
                                    />
                                </Grid>
                                <Grid item xs={2}>
                                    {texts.length > 2 && (
                                        <Button
                                            variant="outlined"
                                            color="error"
                                            onClick={() => handleRemoveText(index)}
                                            fullWidth
                                        >
                                            Remove
                                        </Button>
                                    )}
                                </Grid>
                            </Grid>
                        ))}
                        
                        <Button
                            variant="outlined"
                            onClick={handleAddText}
                            sx={{ mt: 1 }}
                        >
                            Add Another Text
                        </Button>
                    </Paper>
                </Grid>
                
                {/* Settings Section */}
                <Grid item xs={12} md={4}>
                    <Paper sx={{ p: 3 }}>
                        <Typography variant="h6" gutterBottom>
                            Analysis Settings
                        </Typography>
                        
                        <Typography gutterBottom>
                            Similarity Threshold: {(threshold * 100).toFixed(0)}%
                        </Typography>
                        <Slider
                            value={threshold}
                            onChange={(_, value) => setThreshold(value)}
                            min={0.5}
                            max={1}
                            step={0.05}
                            marks={[
                                { value: 0.5, label: '50%' },
                                { value: 0.75, label: '75%' },
                                { value: 1, label: '100%' },
                            ]}
                            sx={{ mb: 3 }}
                        />
                        
                        <FormControlLabel
                            control={
                                <Switch
                                    checked={options.checkGrammar}
                                    onChange={(e) => setOptions({...options, checkGrammar: e.target.checked})}
                                />
                            }
                            label="Check Grammar"
                        />
                        
                        <FormControlLabel
                            control={
                                <Switch
                                    checked={options.checkAI}
                                    onChange={(e) => setOptions({...options, checkAI: e.target.checked})}
                                />
                            }
                            label="Detect AI-generated text"
                        />
                        
                        <Button
                            fullWidth
                            variant="contained"
                            onClick={handleAnalyze}
                            disabled={loading}
                            sx={{ mt: 2 }}
                        >
                            {loading ? <CircularProgress size={24} /> : 'Analyze Texts'}
                        </Button>
                        
                        {error && (
                            <Alert severity="error" sx={{ mt: 2 }}>
                                {error}
                            </Alert>
                        )}
                    </Paper>
                </Grid>
                
                {/* Results Section */}
                {results && (
                    <Grid item xs={12}>
                        <Paper sx={{ p: 3 }}>
                            <Typography variant="h6" gutterBottom>
                                Analysis Results
                            </Typography>
                            
                            <Grid container spacing={3}>
                                {/* Plagiarism Chart */}
                                <Grid item xs={12} md={6}>
                                    <Card>
                                        <CardContent>
                                            <Typography variant="subtitle1" gutterBottom>
                                                Plagiarism Detection
                                            </Typography>
                                            <ResponsiveContainer width="100%" height={300}>
                                                <BarChart data={prepareChartData()}>
                                                    <CartesianGrid strokeDasharray="3 3" />
                                                    <XAxis dataKey="name" />
                                                    <YAxis domain={[0, 100]} />
                                                    <Tooltip />
                                                    <Bar dataKey="similarity">
                                                        {prepareChartData().map((entry, index) => (
                                                            <Cell key={`cell-${index}`} fill={entry.color} />
                                                        ))}
                                                    </Bar>
                                                </BarChart>
                                            </ResponsiveContainer>
                                            
                                            {results.plagiarism.clone_pairs.length === 0 && (
                                                <Typography color="success.main" sx={{ mt: 2 }}>
                                                    ✓ No plagiarism detected above threshold
                                                </Typography>
                                            )}
                                        </CardContent>
                                    </Card>
                                </Grid>
                                
                                {/* AI Detection Results */}
                                {options.checkAI && (
                                    <Grid item xs={12} md={3}>
                                        <Card>
                                            <CardContent>
                                                <Typography variant="subtitle1" gutterBottom>
                                                    AI Detection
                                                </Typography>
                                                {results.ai_detection.map((item, idx) => (
                                                    <Box key={idx} sx={{ mb: 2 }}>
                                                        <Typography variant="body2">
                                                            Text {item.text_index + 1}:
                                                        </Typography>
                                                        <Chip
                                                            label={`${item.ai_probability}% AI`}
                                                            color={item.is_ai_generated ? 'error' : 'success'}
                                                            size="small"
                                                            sx={{ mt: 1 }}
                                                        />
                                                    </Box>
                                                ))}
                                            </CardContent>
                                        </Card>
                                    </Grid>
                                )}
                                
                                {/* Grammar Check Results */}
                                {options.checkGrammar && (
                                    <Grid item xs={12} md={3}>
                                        <Card>
                                            <CardContent>
                                                <Typography variant="subtitle1" gutterBottom>
                                                    Grammar Issues
                                                </Typography>
                                                {results.grammar_check.map((item, idx) => (
                                                    <Box key={idx} sx={{ mb: 2 }}>
                                                        <Typography variant="body2">
                                                            Text {item.text_index + 1}:
                                                        </Typography>
                                                        <Chip
                                                            label={`${item.error_count} issues`}
                                                            color={item.error_count > 0 ? 'warning' : 'success'}
                                                            size="small"
                                                            sx={{ mt: 1 }}
                                                        />
                                                    </Box>
                                                ))}
                                            </CardContent>
                                        </Card>
                                    </Grid>
                                )}
                            </Grid>
                        </Paper>
                    </Grid>
                )}
            </Grid>
        </Container>
    );
};

export default PlagiarismAnalyzer;