# 🚀 Space AQI Sentinel - ISRO-Inspired Dashboard

**Space-themed atmospheric monitoring dashboard** with orbital radar charts, trend analysis, glassmorphism UI, and cosmic particle effects. Powered by ML models for real-time AQI prediction.

![Space Dashboard Preview](preview.png)

## ✨ New Features
- 🌌 **Cosmic Theme**: Dark space background with animated stars
- 🛰️ **Orbital Metrics**: Live AQI, confidence, zone classification
- 📊 **Radar Chart**: Multi-pollutant visualization
- 📈 **Trend Analysis**: 24-hour AQI forecasts
- 🎮 **Mission Control**: Simplified slider interface
- ✨ **Glassmorphism**: Modern frosted glass cards

## 🚀 Quick Start

```bash
# Backend
cd project/backend
uvicorn app:app --reload

# Frontend (open in browser)
project/frontend/index.html
```

**Live Demo**: Fully functional with fallback simulation mode.

## 🎯 Core ML Pipeline
- **Classification**: HistGBM (85-95% accuracy)
- **Regression**: AQI prediction (RMSE 20-40)
- **Clustering**: K-Means city zones

[Full technical details below...]

## 🎯 Features

### 1. AQI Classification
- **Model**: Gradient Boosting Classifier with Random Search
- **Categories**: Good, Satisfactory, Moderate, Poor, Very Poor, Severe
- **Purpose**: Categorize air quality based on pollutant levels

### 2. Pollutant Level Regression
- **Model**: Gradient Boosting Regressor with Random Search
- **Target**: Predict numerical AQI values and pollutant concentrations
- **Pollutants**: PM2.5, PM10, NO2, CO, SO2, O3, Benzene, Toluene, Xylene

### 3. City Zone Clustering
- **Model**: K-Means Clustering (K=5)
- **Zones**: Industrial, Residential, Commercial, Mixed, Clean

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    SYSTEM ARCHITECTURE                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐   │
│  │  FRONTEND    │───▶│   BACKEND    │───▶│    ML       │   │
│  │  (Dashboard) │◀────│  (FastAPI)  │◀────│   MODELS    │   │
│  └─────────────┘    └─────────────┘    └─────────────┘   │
│                           │                    │           │
│                           ▼                    ▼           │
│                    ┌─────────────┐    ┌─────────────┐    │
│                    │   /predict   │    │  GBM +       │    │
│                    │   /cluster  │    │  Random     │    │
│                    │   /report    │    │  Search     │    │
│                    └─────────────┘    └─────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
project/
├── data/
│   └── city_hour.csv          # Original dataset (Indian Air Quality)
├── model/
│   ├── train_model.py        # Model training script
│   ├── classifier.pkl       # Classification model
│   ├── regressor.pkl       # Regression model
│   ├── clusterer.pkl       # Clustering model
│   ├── scaler.pkl          # Feature scaler
│   └── label_encoder_*.pkl # Label encoders
├── backend/
│   ├── app.py               # FastAPI application
│   └── requirements.txt    # Backend dependencies
├── frontend/
│   ├── index.html          # Dashboard UI
│   ├── styles.css         # Styling
│   └── app.js             # Frontend logic
├── pipeline/
│   └── (AML pipeline scripts)
├── config/
│   └── config.json
├── requirements.txt       # Project dependencies
└── README.md            # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip or conda

### Installation

1. **Clone/Create the project directory**
   ```bash
   cd project
   ```

2. **Create virtual environment (recommended)**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Running the System

1. **Data Location**
   - Place `city_hour.csv` in the `data/` folder
   - Path: `../../Downloads/archive (2)/city_hour.csv`

2. **Train Models**
   ```bash
   cd model
   python train_model.py
   ```
   
   Expected output:
   - Classification Accuracy: 85-95%
   - Regression RMSE: 20-40
   - Clustering Silhouette: 0.3-0.6

3. **Start Backend**
   ```bash
   cd backend
   uvicorn app:app --reload --host 0.0.0.0 --port 8000
   ```

4. **Open Frontend**
   - Open `frontend/index.html` in a web browser
   - Or use a local server:
   ```bash
   python -m http.server 8080
   ```

### Using the Dashboard

1. **Enter City Name** - e.g., "Ahmedabad", "Delhi", "Mumbai"
2. **Optionally enter pollutant levels** - leave blank for prediction
3. **Click "Predict AQI"** - get predictions with:
   - AQI Value and Category
   - Health Recommendations
   - City Zone Classification
   - Pollutant Level Charts

## 📊 ML Models Explained

### Why Gradient Boosting?

1. **Classification**: 
   - Excellent accuracy on tabular data
   - Handles class imbalance well
   - Provides feature importance
   - Robust to outliers

2. **Regression**:
   - Predicts numerical pollutant values
   - Handles non-linear relationships
   - Low bias with high variance

### Random Search Optimization

Instead of manual tuning or Grid Search, Random Search:
- Samples random combinations from distributions
- More efficient for large parameter spaces
- Often finds better local optima
- Used to tune: n_estimators, learning_rate, max_depth, etc.

### K-Means Clustering

Groups cities by pollution patterns:
- **Industrial Zone**: High PM2.5, PM10, SO2
- **Residential Zone**: Moderate pollution
- **Commercial Zone**: High NO2, CO
- **Mixed Zone**: Variable patterns
- **Clean Zone**: Low overall pollution

## 📋 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/health` | GET | Health check |
| `/predict` | POST | Predict AQI |
| `/simulated/{city}` | GET | Get simulated data |

## 🎨 Dashboard Features

- 🌈 **Visual AQI Display**: Color-coded by severity
- 📊 **Pollutant Charts**: Interactive bar charts
- 🏭 **Zone Classification**: City zone identification
- 💡 **Health Advice**: Recommendations by AQI level
- 🔄 **Fallback Mode**: Works without backend

## 📦 Dataset

**Source**: Indian Air Quality Dataset (city_hour.csv)

**Features**:
| Feature | Description |
|---------|-------------|
| PM2.5 | Particulate Matter ≤ 2.5 μm |
| PM10 | Particulate Matter ≤ 10 μm |
| NO | Nitric Oxide |
| NO2 | Nitrogen Dioxide |
| NOx | Nitrogen Oxides |
| NH3 | Ammonia |
| CO | Carbon Monoxide |
| SO2 | Sulfur Dioxide |
| O3 | Ozone |
| Benzene | Benzene concentration |
| Toluene | Toluene concentration |
| Xylene | Xylene concentration |

**Target Variables**:
- `AQI` - Air Quality Index (for regression)
- `AQI_Bucket` - AQI Category (for classification)

## 🔧 Configuration

Edit `config/config.json` to adjust:
- Model parameters
- API settings
- Feature columns
- AQI category thresholds

## 📝 Example Usage

```python
# Direct model usage
import pickle

# Load models
with open('model/classifier.pkl', 'rb') as f:
    clf = pickle.load(f)

# Predict
sample = [[45, 80, 10, 35, 40, 15, 500, 20, 50, 2, 5, 2, 12, 6, 3]]
prediction = clf.predict(sample)
print(f"AQI Category: {prediction[0]}")
```

## 📈 Performance Metrics

| Model | Metric | Typical Value |
|-------|--------|---------------|
| Classifier | Accuracy | 85-95% |
| Regressor | RMSE | 20-40 |
| Regressor | R² Score | 0.7-0.9 |
| Clusterer | Silhouette Score | 0.3-0.6 |

## 🤝 Contributing

1. Fork this repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create Pull Request

## 📄 License

This project is for educational purposes.

## 🙏 Acknowledgments

- Dataset: Indian Air Quality Monitoring Program
- ML Libraries: scikit-learn, XGBoost, LightGBM

---

**Built with ❤️ using AML Pipeline**
