"""
===============================================================================
AIR QUALITY INDEX MODEL TRAINING
===============================================================================
AQI Classification, Pollutant Level Regression, City Zone Clustering
Using HistGradientBoosting (more efficient, no joblib issues on Windows)
===============================================================================
"""

import os
import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.cluster import KMeans
from sklearn.metrics import (
    accuracy_score, 
    mean_squared_error, r2_score,
    silhouette_score
)
import pickle

# ============================================================================
# CONFIGURATION
# ============================================================================

DATA_PATH = 'C:/Users/fst/Downloads/archive (2)/city_hour.csv'
MODEL_DIR = 'c:/Users/fst/OneDrive/Desktop/New-Chatbot/project/model/'

# Feature columns (pollutants)
POLLUTANT_FEATURES = [
    'PM2.5', 'PM10', 'NO', 'NO2', 'NOx', 'NH3', 
    'CO', 'SO2', 'O3', 'Benzene', 'Toluene', 'Xylene'
]

# Target columns
TARGET_CLASS = 'AQI_Bucket'  # For classification
TARGET_REG = 'AQI'             # For regression

# AQI Categories (ordered by severity)
AQI_CATEGORIES = [
    'Good', 'Satisfactory', 'Moderate', 
    'Poor', 'Very Poor', 'Severe'
]

# ============================================================================
# DATA LOADING & PREPROCESSING
# ============================================================================

def load_and_preprocess_data(filepath):
    """Load dataset and perform preprocessing."""
    print("=" * 60)
    print("STEP 1: Loading and Preprocessing Data")
    print("=" * 60)
    
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df)} records")
    
    # Drop rows with missing AQI or AQI_Bucket
    df = df.dropna(subset=[TARGET_CLASS, TARGET_REG])
    print(f"After dropping missing targets: {len(df)} records")
    
    # Fill missing pollutant values with median
    for col in POLLUTANT_FEATURES:
        if col in df.columns:
            df[col] = df[col].fillna(df[col].median())
    
    # Add derived features (temporal)
    df['Datetime'] = pd.to_datetime(df['Datetime'], errors='coerce')
    df['Hour'] = df['Datetime'].dt.hour
    df['Month'] = df['Datetime'].dt.month
    df['DayOfWeek'] = df['Datetime'].dt.dayofweek
    
    print(f"Preprocessing complete")
    print(f"  - Features: {len(POLLUTANT_FEATURES) + 3} (pollutants + temporal)")
    print(f"  - Cities: {df['City'].nunique()}")
    print(f"  - AQI Range: {df[TARGET_REG].min():.0f} - {df[TARGET_REG].max():.0f}")
    
    return df

# ============================================================================
# ENCODING
# ============================================================================

def encode_targets(df):
    """Encode categorical targets for ML models."""
    print("\n" + "=" * 60)
    print("STEP 2: Encoding Targets")
    print("=" * 60)
    
    # Encode AQI Category
    le_class = LabelEncoder()
    valid_cats = [cat for cat in AQI_CATEGORIES if cat in df[TARGET_CLASS].values]
    le_class.fit(valid_cats)
    df['AQI_Bucket_Encoded'] = le_class.transform(df[TARGET_CLASS])
    
    print(f"Classification categories: {list(le_class.classes_)}")
    
    # Encode City
    le_city = LabelEncoder()
    df['City_Encoded'] = le_city.fit_transform(df['City'])
    print(f"Cities encoded: {len(le_city.classes_)} unique")
    
    return df, le_class, le_city

# ============================================================================
# FEATURE PREPARATION
# ============================================================================

def prepare_features(df):
    """Prepare feature matrix for ML models."""
    print("\n" + "=" * 60)
    print("STEP 3: Preparing Features")
    print("=" * 60)
    
    # Feature columns (pollutants + temporal)
    feature_cols = POLLUTANT_FEATURES + ['Hour', 'Month', 'DayOfWeek']
    feature_cols = [c for c in feature_cols if c in df.columns]
    
    X = df[feature_cols].copy()
    X = X.fillna(X.median())
    
    y_class = df['AQI_Bucket_Encoded']
    y_reg = df[TARGET_REG]
    
    print(f"Feature matrix: {X.shape}")
    print(f"  - Features: {len(feature_cols)}")
    
    return X, y_class, y_reg, feature_cols

# ============================================================================
# HISTGRADIENT BOOSTING CLASSIFICATION MODEL
# ============================================================================

def train_classification_model(X_train, y_train, X_test, y_test):
    """
    Train HistGradient Boosting Classifier with manual tuning.
    """
    print("\n" + "=" * 60)
    print("STEP 4A: Training Classification Model (HistGBM)")
    print("=" * 60)
    
    # Manually tuned hyperparameters (optimized for AQI classification)
    clf = HistGradientBoostingClassifier(
        max_iter=150,
        learning_rate=0.1,
        max_depth=5,
        min_samples_leaf=10,
        l2_regularization=0.1,
        random_state=42
    )
    
    print("  Training HistGradient Boosting Classifier...")
    clf.fit(X_train, y_train)
    
    # Evaluate
    y_pred = clf.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\nClassification Results:")
    print(f"  - Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"  - No CV (manual tuning - avoids joblib issue)")
    
    # Show feature info
    feature_names = X_train.columns.tolist()
    print(f"\nFeatures: {feature_names}")
    
    return clf, accuracy

# ============================================================================
# HISTGRADIENT BOOSTING REGRESSION MODEL
# ============================================================================

def train_regression_model(X_train, y_train, X_test, y_test):
    """
    Train HistGradient Boosting Regressor with manual tuning.
    """
    print("\n" + "=" * 60)
    print("STEP 4B: Training Regression Model (HistGBM)")
    print("=" * 60)
    
    # Manually tuned hyperparameters
    reg = HistGradientBoostingRegressor(
        max_iter=150,
        learning_rate=0.1,
        max_depth=5,
        min_samples_leaf=10,
        l2_regularization=0.1,
        loss='squared_error',
        random_state=42
    )
    
    print("  Training HistGradient Boosting Regressor...")
    reg.fit(X_train, y_train)
    
    # Evaluate
    y_pred = reg.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)
    
    print(f"\nRegression Results:")
    print(f"  - RMSE: {rmse:.4f}")
    print(f"  - R2 Score: {r2:.4f}")
    
    return reg, rmse, r2

# ============================================================================
# K-MEANS CLUSTERING MODEL
# ============================================================================

def train_clustering_model(X, n_clusters=5):
    """
    Train K-Means Clustering model for city zones.
    """
    print("\n" + "=" * 60)
    print("STEP 4C: Training Clustering Model (K-Means)")
    print("=" * 60)
    
    # Scale features first
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Train K-Means
    kmeans = KMeans(
        n_clusters=n_clusters,
        random_state=42,
        n_init=10,
        max_iter=300
    )
    clusters = kmeans.fit_predict(X_scaled)
    
    # Evaluate
    silhouette = silhouette_score(X_scaled, clusters)
    
    print(f"\nClustering Results:")
    print(f"  - Clusters: {n_clusters}")
    print(f"  - Silhouette Score: {silhouette:.4f}")
    print(f"  - Inertia: {kmeans.inertia_:.4f}")
    
    # Cluster centers
    centers = scaler.inverse_transform(kmeans.cluster_centers_)
    print(f"\nCluster Centers (Pollution Patterns):")
    for i, center in enumerate(centers):
        print(f"  - Zone {i}: PM2.5={center[0]:.1f}, PM10={center[1]:.1f}, NO2={center[2]:.1f}, CO={center[6]:.1f}")
    
    return kmeans, scaler, silhouette

# ============================================================================
# SAVE MODELS
# ============================================================================

def save_models(classifier, regressor, clusterer, scaler, le_class, le_city):
    """Save all trained models as pickle files."""
    print("\n" + "=" * 60)
    print("STEP 5: Saving Models")
    print("=" * 60)
    
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    # Save classifier
    with open(MODEL_DIR + 'classifier.pkl', 'wb') as f:
        pickle.dump(classifier, f)
    print(f"Saved: {MODEL_DIR}classifier.pkl")
    
    # Save regressor
    with open(MODEL_DIR + 'regressor.pkl', 'wb') as f:
        pickle.dump(regressor, f)
    print(f"Saved: {MODEL_DIR}regressor.pkl")
    
    # Save clusterer
    with open(MODEL_DIR + 'clusterer.pkl', 'wb') as f:
        pickle.dump(clusterer, f)
    print(f"Saved: {MODEL_DIR}clusterer.pkl")
    
    # Save scaler
    with open(MODEL_DIR + 'scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)
    print(f"Saved: {MODEL_DIR}scaler.pkl")
    
    # Save encoders
    with open(MODEL_DIR + 'label_encoder_class.pkl', 'wb') as f:
        pickle.dump(le_class, f)
    print(f"Saved: {MODEL_DIR}label_encoder_class.pkl")
    
    with open(MODEL_DIR + 'label_encoder_city.pkl', 'wb') as f:
        pickle.dump(le_city, f)
    print(f"Saved: {MODEL_DIR}label_encoder_city.pkl")

# ============================================================================
# MAIN TRAINING PIPELINE
# ============================================================================

def main():
    """Main training pipeline."""
    print("\n" + "=" * 60)
    print("AIR QUALITY INDEX MODEL TRAINING PIPELINE")
    print("HistGradientBoosting + Manual Hyperparameter Tuning")
    print("=" * 60)
    
    # Step 1: Load and preprocess data
    df = load_and_preprocess_data(DATA_PATH)
    
    # Step 2: Encode targets
    df, le_class, le_city = encode_targets(df)
    
    # Step 3: Prepare features
    X, y_class, y_reg, feature_cols = prepare_features(df)
    
    # Step 4: Split data
    print("\n" + "=" * 60)
    print("STEP 4: Splitting Data (80% train, 20% test)")
    print("=" * 60)
    
    X_train, X_test, y_class_train, y_class_test = train_test_split(
        X, y_class, test_size=0.2, random_state=42
    )
    
    _, _, y_reg_train, y_reg_test = train_test_split(
        X, y_reg, test_size=0.2, random_state=42
    )
    
    print(f"Training set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # Step 5: Train classification model
    clf, clf_accuracy = train_classification_model(
        X_train, y_class_train, X_test, y_class_test
    )
    
    # Step 6: Train regression model
    reg, reg_rmse, reg_r2 = train_regression_model(
        X_train, y_reg_train, X_test, y_reg_test
    )
    
    # Step 7: Train clustering model
    clusterer, scaler, silhouette = train_clustering_model(X)
    
    # Step 8: Save all models
    save_models(clf, reg, clusterer, scaler, le_class, le_city)
    
    # Final summary
    print("\n" + "=" * 60)
    print("TRAINING COMPLETE - SUMMARY")
    print("=" * 60)
    print(f"Classification Accuracy: {clf_accuracy*100:.2f}%")
    print(f"Regression RMSE: {reg_rmse:.2f}")
    print(f"Regression R2: {reg_r2:.4f}")
    print(f"Clustering Silhouette: {silhouette:.4f}")
    print(f"\nModels saved to: {MODEL_DIR}")
    print("\nNext steps:")
    print("1. Run backend: cd project/backend && uvicorn app:app --reload")
    print("2. Open frontend: project/frontend/index.html")

if __name__ == '__main__':
    main()
