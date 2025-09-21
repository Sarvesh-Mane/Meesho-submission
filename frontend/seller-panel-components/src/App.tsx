import React, { useState } from 'react';
import {
  ThemeProvider,
  createTheme,
  CssBaseline,
  AppBar,
  Toolbar,
  Typography,
  Container,
  Tabs,
  Tab,
  Box,
  Paper
} from '@mui/material';
import {
  Assessment,
  TrendingUp,
  Dashboard
} from '@mui/icons-material';
import ViabilityChecker from './ViabilityChecker';
import ROIAdvisor from './ROIAdvisor';

const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
  },
  typography: {
    h4: {
      fontWeight: 600,
    },
    h6: {
      fontWeight: 500,
    },
  },
});

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`simple-tabpanel-${index}`}
      aria-labelledby={`simple-tab-${index}`}
      {...other}
    >
      {value === index && (
        <Box sx={{ p: 3 }}>
          {children}
        </Box>
      )}
    </div>
  );
}

function App() {
  const [tabValue, setTabValue] = useState(0);
  const [viabilityScore, setViabilityScore] = useState<number | null>(null);
  const [roiScore, setROIScore] = useState<number | null>(null);

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  const handleViabilityChange = (score: number) => {
    setViabilityScore(score);
  };

  const handleROIChange = (roi: number) => {
    setROIScore(roi);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Meesho Seller Intelligence Suite
          </Typography>
          <Typography variant="body2">
            AI-Powered Seller Tools
          </Typography>
        </Toolbar>
      </AppBar>
      
      <Container maxWidth="xl" sx={{ mt: 2 }}>
        <Paper sx={{ width: '100%' }}>
          <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
            <Tabs 
              value={tabValue} 
              onChange={handleTabChange} 
              aria-label="seller intelligence tabs"
              centered
            >
              <Tab 
                icon={<Assessment />} 
                label="Product Viability" 
                id="tab-0"
                aria-controls="tabpanel-0"
              />
              <Tab 
                icon={<TrendingUp />} 
                label="Ad ROI Advisor" 
                id="tab-1"
                aria-controls="tabpanel-1"
              />
              <Tab 
                icon={<Dashboard />} 
                label="Dashboard" 
                id="tab-2"
                aria-controls="tabpanel-2"
              />
            </Tabs>
          </Box>
          
          <TabPanel value={tabValue} index={0}>
            <ViabilityChecker onViabilityChange={handleViabilityChange} />
          </TabPanel>
          
          <TabPanel value={tabValue} index={1}>
            <ROIAdvisor 
              productId="sample-product-123"
              onROIChange={handleROIChange}
            />
          </TabPanel>
          
          <TabPanel value={tabValue} index={2}>
            <Box sx={{ p: 3 }}>
              <Typography variant="h5" gutterBottom>
                Seller Dashboard
              </Typography>
              <Typography variant="body1" paragraph>
                Welcome to the Seller Intelligence Suite! This dashboard provides AI-powered insights 
                to help you optimize your product listings and advertising campaigns.
              </Typography>
              
              <Box sx={{ mt: 4 }}>
                <Typography variant="h6" gutterBottom>
                  Current Status
                </Typography>
                {viabilityScore !== null && (
                  <Typography variant="body2" color="text.secondary">
                    Last Viability Score: {viabilityScore}%
                  </Typography>
                )}
                {roiScore !== null && (
                  <Typography variant="body2" color="text.secondary">
                    Last ROI Prediction: {roiScore.toFixed(2)}x
                  </Typography>
                )}
              </Box>
            </Box>
          </TabPanel>
        </Paper>
      </Container>
    </ThemeProvider>
  );
}

export default App;
