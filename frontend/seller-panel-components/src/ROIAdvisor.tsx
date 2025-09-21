import React, { useState, useEffect, useCallback, ChangeEvent } from 'react';
import * as ReactJSXRuntime from 'react/jsx-runtime';
import {
  Box,
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  Slider,
  Alert,
  CircularProgress,
  Grid,
  Paper,
  Chip,
  Divider,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  LinearProgress
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  AttachMoney,
  Schedule,
  Lightbulb,
  Assessment,
  Speed
} from '@mui/icons-material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import axios from 'axios';

interface ROIPrediction {
  predicted_roi: number;
  confidence_score: number;
  recommendations: string[];
}

interface ROIAdvisorProps {
  productId: string;
  onROIChange?: (roi: number) => void;
  initialData?: {
    cogs: number;
    proposedAdSpend: number;
  };
}

interface FormData {
  cogs: number;
  proposedAdSpend: number;
}

const ROIAdvisor: React.FC<ROIAdvisorProps> = ({
  productId,
  onROIChange,
  initialData
}: ROIAdvisorProps) => {
  const [formData, setFormData] = useState({
    cogs: initialData?.cogs || 0,
    proposedAdSpend: initialData?.proposedAdSpend || 100
  });

  const [prediction, setPrediction] = useState<ROIPrediction | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  interface HistoricalData {
    date: string;
    roi: number;
    ad_spend: number;
  }
  
  const [historicalData, setHistoricalData] = useState<HistoricalData[]>([]);

  // Mock response instead of API call
  const debouncedPredict = useCallback(
    debounce(async (data: typeof formData) => {
      if (data.cogs <= 0 || data.proposedAdSpend <= 0) {
        return;
      }

      setLoading(true);
      setError(null);

      // Simulate API delay
      await new Promise(resolve => setTimeout(resolve, 1000));

      // Return fixed mock data
      const mockResponse = {
        predicted_roi: 18.5,
        confidence_score: 0.85,
        recommendations: [
          "Increasing catalog size by 20% could improve ROI by 3-5%",
          "Reducing return rate to under 2% could boost ROI by 2.5%",
          "Faster order processing (under 20 hours) correlates with higher ROI"
        ]
      };

      setPrediction(mockResponse);
      onROIChange?.(mockResponse.predicted_roi);
      setLoading(false);
    }, 500),
    [onROIChange]
  );

  // Load historical data
  useEffect(() => {
    const loadHistoricalData = async () => {
      try {
        const response = await axios.get(`http://localhost:8002/v1/ads/roi-history/${productId}`);
        setHistoricalData(response.data.historical_roi || []);
      } catch (err) {
        console.warn('Could not load historical data:', err);
      }
    };

    loadHistoricalData();
  }, [productId]);

  // Trigger prediction when form data changes
  useEffect(() => {
    debouncedPredict(formData);
  }, [formData, debouncedPredict]);

  const handleInputChange = (field: keyof typeof formData, value: number) => {
    setFormData((prev: typeof formData) => ({
      ...prev,
      [field]: value
    }));
  };

  const getROIColor = (roi: number) => {
    if (roi >= 2.0) return '#4caf50';
    if (roi >= 1.5) return '#8bc34a';
    if (roi >= 1.2) return '#ff9800';
    return '#f44336';
  };

  const getROILabel = (roi: number) => {
    if (roi >= 2.0) return 'Excellent ROI';
    if (roi >= 1.5) return 'Good ROI';
    if (roi >= 1.2) return 'Moderate ROI';
    return 'Low ROI';
  };

  const getROIIcon = (roi: number) => {
    if (roi >= 1.2) return <TrendingUp />;
    return <TrendingDown />;
  };

  const calculateProjectedProfit = (roi: number, adSpend: number) => {
    return (roi - 1) * adSpend;
  };

  const generateROIChartData = () => {
    if (!prediction) return [];
    
    const days = 30;
    const dailyAdSpend = formData.proposedAdSpend;
    const dailyProfit = dailyAdSpend * (prediction.predicted_roi / 100);
    const dailyNetProfit = dailyProfit - dailyAdSpend;
    
    return Array.from({ length: days }, (_, i: number) => ({
      day: i + 1,
      cumulativeProfit: dailyProfit * (i + 1),
      cumulativeAdSpend: dailyAdSpend * (i + 1),
      netProfit: dailyNetProfit * (i + 1)
    }));
  };

  return (
    <Box sx={{ maxWidth: 1200, margin: '0 auto', p: 2 }}>
      <Typography variant="h4" gutterBottom align="center" color="primary">
        Ad ROI Advisor
      </Typography>
      
      <Grid container spacing={3}>
        {/* Input Controls */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Campaign Settings
              </Typography>
              
              <TextField
                fullWidth
                label="Cost of Goods Sold (COGS)"
                type="number"
                value={formData.cogs}
                onChange={(e: ChangeEvent<HTMLInputElement>) => handleInputChange('cogs', parseFloat(e.target.value) || 0)}
                margin="normal"
                placeholder="Enter COGS per unit"
                helperText="Cost to produce one unit of your product"
                InputProps={{
                  startAdornment: <AttachMoney />
                }}
              />
              
              <Typography variant="subtitle1" sx={{ mt: 3, mb: 2 }}>
                Daily Ad Spend: ₹{formData.proposedAdSpend}
              </Typography>
              
              <Slider
                value={formData.proposedAdSpend}
                onChange={(_: Event, value: number | number[]) => {
                  if (Array.isArray(value)) {
                    handleInputChange('proposedAdSpend', value[0]);
                  } else {
                    handleInputChange('proposedAdSpend', value);
                  }
                }}
                min={10}
                max={1000}
                step={10}
                marks={[
                  { value: 10, label: '₹10' },
                  { value: 100, label: '₹100' },
                  { value: 500, label: '₹500' },
                  { value: 1000, label: '₹1000' }
                ]}
                valueLabelDisplay="auto"
                valueLabelFormat={(value: number) => `₹${value}`}
              />
              
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                Adjust your daily ad budget to see ROI predictions
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* ROI Prediction */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                ROI Prediction
              </Typography>
              
              {loading && (
                <Box display="flex" justifyContent="center" alignItems="center" p={4}>
                  <CircularProgress />
                  <Typography variant="body2" sx={{ ml: 2 }}>
                    Calculating ROI...
                  </Typography>
                </Box>
              )}
              
              {error && (
                <Alert severity="error" sx={{ mb: 2 }}>
                  {error}
                </Alert>
              )}
              
              {prediction && !loading && (
                <Box>
                  {/* ROI Score */}
                  <Box textAlign="center" mb={3}>
                    <Typography variant="h2" color={getROIColor(prediction.predicted_roi / 100)}>
                      {(prediction.predicted_roi).toFixed(1)}%
                    </Typography>
                    <Chip
                      icon={getROIIcon(prediction.predicted_roi / 100)}
                      label={getROILabel(prediction.predicted_roi / 100)}
                      color={prediction.predicted_roi >= 15 ? 'success' : 
                             prediction.predicted_roi >= 10 ? 'warning' : 'error'}
                      sx={{ fontSize: '1rem', py: 1, px: 2 }}
                    />
                    <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                      Confidence: {(prediction.confidence_score * 100).toFixed(1)}%
                    </Typography>
                  </Box>
                  
                  {/* Profit Projection */}
                  <Paper sx={{ p: 2, bgcolor: 'grey.50', mb: 2 }}>
                    <Typography variant="subtitle2" gutterBottom>
                      <Assessment sx={{ mr: 1, verticalAlign: 'middle' }} />
                      Daily Projections
                    </Typography>
                    <Typography variant="body2">
                      Expected Daily Profit: ₹{(formData.proposedAdSpend * prediction.predicted_roi / 100).toFixed(2)}
                    </Typography>
                    <Typography variant="body2">
                      Monthly Profit (30 days): ₹{(formData.proposedAdSpend * prediction.predicted_roi / 100 * 30).toFixed(2)}
                    </Typography>
                  </Paper>
                  
                  {/* Recommendations */}
                  <Paper sx={{ p: 2, bgcolor: 'grey.50' }}>
                    <Typography variant="subtitle2" gutterBottom>
                      <Lightbulb sx={{ mr: 1, verticalAlign: 'middle' }} />
                      Recommendations
                    </Typography>
                    <List>
                      {prediction.recommendations.map((recommendation: string, index: number) => (
                        <ListItem key={index} sx={{ py: 0.5 }}>
                          <ListItemIcon>
                            <Lightbulb color="primary" fontSize="small" />
                          </ListItemIcon>
                          <ListItemText 
                            primary={recommendation}
                            primaryTypographyProps={{ variant: 'body2' }}
                          />
                        </ListItem>
                      ))}
                    </List>
                  </Paper>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Charts and Analytics */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Profit Projection
              </Typography>
              
              {prediction && (
                <Box sx={{ height: 300 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={generateROIChartData()}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="day" />
                      <YAxis />
                      <Tooltip 
                        formatter={(value: any, name: string) => [
                          `₹${Number(value).toFixed(2)}`, 
                          name === 'netProfit' ? 'Net Profit' : 'Cumulative Profit'
                        ]}
                      />
                      <Line 
                        type="monotone" 
                        dataKey="netProfit" 
                        stroke="#4caf50" 
                        strokeWidth={2}
                        name="Net Profit"
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Historical Performance */}
      {historicalData.length > 0 && (
        <Card sx={{ mt: 3 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Historical Performance
            </Typography>
            <Grid container spacing={2}>
              {historicalData.map((data: HistoricalData, index: number) => (
                <Grid item xs={12} sm={6} md={3} key={index}>
                  <Paper sx={{ p: 2, textAlign: 'center' }}>
                    <Typography variant="subtitle2" color="text.secondary">
                      {data.date}
                    </Typography>
                    <Typography variant="h6" color={getROIColor(data.roi)}>
                      {data.roi.toFixed(2)}x ROI
                    </Typography>
                    <Typography variant="body2">
                      Ad Spend: ₹{data.ad_spend}
                    </Typography>
                  </Paper>
                </Grid>
              ))}
            </Grid>
          </CardContent>
        </Card>
      )}
    </Box>
  );
};

// Debounce utility function
function debounce<T extends (...args: any[]) => any>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: ReturnType<typeof setTimeout>;
  return (...args: Parameters<T>) => {
    clearTimeout(timeout);
    timeout = setTimeout(() => func(...args), wait);
  };
}

export default ROIAdvisor;
