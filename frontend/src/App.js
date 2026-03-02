import React, { useState } from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { AppBar, Toolbar, Typography, Tabs, Tab, Box, Container } from '@mui/material';
import { CompareArrows as CompareIcon, Upload as UploadIcon } from '@mui/icons-material';
import PlagiarismAnalyzer from './components/PlagiarismAnalyzer';
import FileAnalyzer from './components/FileAnalyzer';

const theme = createTheme({
    palette: {
        mode: 'light',
        primary: {
            main: '#1976d2',
        },
        secondary: {
            main: '#dc004e',
        },
    },
});

function TabPanel({ children, value, index }) {
    return (
        <div hidden={value !== index}>
            {value === index && <Box>{children}</Box>}
        </div>
    );
}

function App() {
    const [tabValue, setTabValue] = useState(0);

    const handleTabChange = (event, newValue) => {
        setTabValue(newValue);
    };

    return (
        <ThemeProvider theme={theme}>
            <CssBaseline />
            <AppBar position="static" elevation={1}>
                <Toolbar>
                    <Typography variant="h6" sx={{ flexGrow: 1 }}>
                        Plagiarism Detection System
                    </Typography>
                </Toolbar>
                <Container maxWidth="lg">
                    <Tabs
                        value={tabValue}
                        onChange={handleTabChange}
                        textColor="inherit"
                        indicatorColor="secondary"
                        sx={{ backgroundColor: 'primary.dark' }}
                    >
                        <Tab icon={<CompareIcon />} label="Text Comparison" iconPosition="start" />
                        <Tab icon={<UploadIcon />} label="File Analysis" iconPosition="start" />
                    </Tabs>
                </Container>
            </AppBar>
            
            <TabPanel value={tabValue} index={0}>
                <PlagiarismAnalyzer />
            </TabPanel>
            <TabPanel value={tabValue} index={1}>
                <FileAnalyzer />
            </TabPanel>
        </ThemeProvider>
    );
}

export default App;