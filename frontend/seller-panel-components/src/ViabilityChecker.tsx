import React, { useState, useEffect, useCallback, ChangeEvent } from 'react';
import {
  Box,
  Card,
  CardContent,
  Ty  const handleInputChange = (field: keyof FormData, value: string | number) => {
    setFormData((prev: FormData) => ({
      ...prev,
      [field]: valueaphy,
  TextField,
  Button,
  Chip,
  Alert,
  CircularProgress,
  Grid,
  Paper,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider
} from '@mui/material';
import {
  CheckCircle,
  Warning,
  Error,
  Lightbulb,
  Image,
  Description,
  AttachMoney
} from '@mui/icons-material';
import { CircularProgressbar, buildStyles } from 'react-circular-progressbar';
import 'react-circular-progressbar/dist/styles.css';
import axios from 'axios';

interface ViabilityPrediction {
  viability_score: number;
  price_competitiveness: string;
  market_demand: string;
  quality_assessment: string;
  confidence_score: number;
  recommendations: string[];
  similar_successful_products: Array<{
    title: string;
    price: number;
    sales_rank: string;
  }>;
}

interface FormData {
  title: string;
  description: string;
  price: number;
  categoryId: string;
  imageUrls: string[];
}

interface ViabilityCheckerProps {
  onViabilityChange?: (score: number) => void;
  initialData?: Partial<FormData>;
    price: number;
    categoryId: string;
    imageUrls: string[];
    sellerId: string;
  };
}

const ViabilityChecker: React.FC<ViabilityCheckerProps> = ({
  onViabilityChange,
  initialData
}: ViabilityCheckerProps) => {
  const [formData, setFormData] = useState<FormData>({
    title: initialData?.title || '',
    description: initialData?.description || '',
    price: initialData?.price || 0,
    categoryId: initialData?.categoryId || '',
    imageUrls: initialData?.imageUrls || ['']
  });

  const [prediction, setPrediction] = useState<ViabilityPrediction | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Mock response instead of API call
  const debouncedPredict = useCallback(
    debounce(async (data: typeof formData) => {
      if (!data.title || !data.description || data.price <= 0) {
        return;
      }

      setLoading(true);
      setError(null);

      // Simulate API delay
      await new Promise(resolve => setTimeout(resolve, 1000));

      // Return fixed mock data
      const mockResponse = {
        viability_score: 85,
        price_competitiveness: "HIGH",
        market_demand: "MEDIUM_HIGH",
        quality_assessment: "HIGH",
        recommendations: [
          "Price point is competitive in the current market",
          "Product images show good quality and detail",
          "Product description is comprehensive and well-structured",
          "Consider adding more product variations for higher market reach"
        ],
        similar_successful_products: [
          {
            title: "Wireless Earbuds Pro Max",
            price: 2699,
            sales_rank: "Top 5% in Electronics"
          }
        ]
      };

      setPrediction(mockResponse);
      onViabilityChange?.(mockResponse.viability_score);
      setLoading(false);
    }, 500),
    [onViabilityChange]
  );

  // Trigger prediction when form data changes
  useEffect(() => {
    debouncedPredict(formData);
  }, [formData, debouncedPredict]);

  const handleInputChange = (field: keyof typeof formData, value: any) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleImageUrlChange = (index: number, value: string) => {
    const newImageUrls = [...formData.imageUrls];
    newImageUrls[index] = value;
    setFormData(prev => ({
      ...prev,
      imageUrls: newImageUrls
    }));
  };

  const addImageUrl = () => {
    setFormData(prev => ({
      ...prev,
      imageUrls: [...prev.imageUrls, '']
    }));
  };

  const removeImageUrl = (index: number) => {
    if (formData.imageUrls.length > 1) {
      const newImageUrls = formData.imageUrls.filter((_, i) => i !== index);
      setFormData(prev => ({
        ...prev,
        imageUrls: newImageUrls
      }));
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 70) return '#4caf50';
    if (score >= 40) return '#ff9800';
    return '#f44336';
  };

  const getScoreLabel = (score: number) => {
    if (score >= 70) return 'High Viability';
    if (score >= 40) return 'Medium Viability';
    return 'Low Viability';
  };

  const getScoreIcon = (score: number) => {
    if (score >= 70) return <CheckCircle />;
    if (score >= 40) return <Warning />;
    return <Error />;
  };

  return (
    <Box sx={{ maxWidth: 1200, margin: '0 auto', p: 2 }}>
      <Typography variant="h4" gutterBottom align="center" color="primary">
        Product Viability Checker
      </Typography>
      
      <Grid container spacing={3}>
        {/* Input Form */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Product Information
              </Typography>
              
              <TextField
                fullWidth
                label="Product Title"
                value={formData.title}
                onChange={(e) => handleInputChange('title', e.target.value)}
                margin="normal"
                placeholder="Enter a compelling product title"
                helperText="Include relevant keywords for better visibility"
              />
              
              <TextField
                fullWidth
                label="Product Description"
                value={formData.description}
                onChange={(e) => handleInputChange('description', e.target.value)}
                margin="normal"
                multiline
                rows={4}
                placeholder="Describe your product in detail"
                helperText="Detailed descriptions help customers understand your product better"
              />
              
              <TextField
                fullWidth
                label="Price (INR)"
                type="number"
                value={formData.price}
                onChange={(e) => handleInputChange('price', parseFloat(e.target.value) || 0)}
                margin="normal"
                placeholder="Enter product price"
              />
              
              <TextField
                fullWidth
                label="Category ID"
                value={formData.categoryId}
                onChange={(e) => handleInputChange('categoryId', e.target.value)}
                margin="normal"
                placeholder="e.g., electronics, clothing, home"
              />
              
              <Typography variant="subtitle1" sx={{ mt: 2, mb: 1 }}>
                Product Images
              </Typography>
              {formData.imageUrls.map((url, index) => (
                <Box key={index} sx={{ display: 'flex', gap: 1, mb: 1 }}>
                  <TextField
                    fullWidth
                    label={`Image URL ${index + 1}`}
                    value={url}
                    onChange={(e) => handleImageUrlChange(index, e.target.value)}
                    placeholder="https://example.com/image.jpg"
                  />
                  {formData.imageUrls.length > 1 && (
                    <Button
                      variant="outlined"
                      color="error"
                      onClick={() => removeImageUrl(index)}
                    >
                      Remove
                    </Button>
                  )}
                </Box>
              ))}
              <Button
                variant="outlined"
                onClick={addImageUrl}
                startIcon={<Image />}
                sx={{ mt: 1 }}
              >
                Add Image URL
              </Button>
            </CardContent>
          </Card>
        </Grid>

        {/* Results */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Viability Analysis
              </Typography>
              
              {loading && (
                <Box display="flex" justifyContent="center" alignItems="center" p={4}>
                  <CircularProgress />
                  <Typography variant="body2" sx={{ ml: 2 }}>
                    Analyzing product viability...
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
                  {/* Score Display */}
                  <Box display="flex" justifyContent="center" mb={3}>
                    <Box sx={{ width: 200, height: 200 }}>
                      <CircularProgressbar
                        value={prediction.viability_score}
                        text={`${prediction.viability_score}%`}
                        styles={buildStyles({
                          pathColor: getScoreColor(prediction.viability_score),
                          textColor: getScoreColor(prediction.viability_score),
                          trailColor: '#d6d6d6',
                          textSize: '16px'
                        })}
                      />
                    </Box>
                  </Box>
                  
                  <Box textAlign="center" mb={3}>
                    <Chip
                      icon={getScoreIcon(prediction.viability_score)}
                      label={getScoreLabel(prediction.viability_score)}
                      color={prediction.viability_score >= 70 ? 'success' : 
                             prediction.viability_score >= 40 ? 'warning' : 'error'}
                      sx={{ fontSize: '1rem', py: 2, px: 3 }}
                    />
                    <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                      Confidence: {(prediction.confidence_score * 100).toFixed(1)}%
                    </Typography>
                  </Box>
                  
                  {/* Suggestions */}
                  {prediction.suggestions.length > 0 && (
                    <Paper sx={{ p: 2, bgcolor: 'grey.50' }}>
                      <Typography variant="h6" gutterBottom>
                        <Lightbulb sx={{ mr: 1, verticalAlign: 'middle' }} />
                        Improvement Suggestions
                      </Typography>
                      <List dense>
                        {prediction.suggestions.map((suggestion, index) => (
                          <ListItem key={index} sx={{ py: 0.5 }}>
                            <ListItemIcon sx={{ minWidth: 36 }}>
                              <Description fontSize="small" color="primary" />
                            </ListItemIcon>
                            <ListItemText
                              primary={suggestion}
                              primaryTypographyProps={{ variant: 'body2' }}
                            />
                          </ListItem>
                        ))}
                      </List>
                    </Paper>
                  )}
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

// Debounce utility function
function debounce<T extends (...args: any[]) => any>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: NodeJS.Timeout;
  return (...args: Parameters<T>) => {
    clearTimeout(timeout);
    timeout = setTimeout(() => func(...args), wait);
  };
}

export default ViabilityChecker;
