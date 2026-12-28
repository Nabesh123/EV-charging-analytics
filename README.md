# ⚡ EV Charge IQ – Tamil Nadu Smart Charging Analytics

An intelligent EV charging analytics platform designed to analyse electric vehicle charging patterns, estimate energy requirements, forecast charging demand, and recommend suitable charging stations across Tamil Nadu.

---

## 📌 Project Overview

EV Charge IQ is a data-driven analytics platform that combines Machine Learning, Data Analytics, and Web Application Development to address challenges in electric vehicle charging infrastructure.

The platform aims to help EV users identify suitable charging stations while providing insights into charging demand, station utilization, energy consumption, and infrastructure requirements.

The application integrates predictive models, analytical services, and a web-based dashboard to demonstrate how data science can support smarter EV charging decisions.

## 🎯 Project Objectives

- Analyse EV charging behaviour and usage patterns.
- Estimate energy consumption and vehicle range.
- Forecast charging demand based on temporal and environmental factors.
- Recommend suitable charging stations based on distance, availability, and demand.
- Analyse charging infrastructure utilization across Tamil Nadu.
- Provide interactive visualizations and analytical insights.

## ✨ Key Features

### 1. EV Range and Energy Prediction
- Estimate vehicle range using charging-related parameters.
- Calculate estimated energy consumption.
- Analyse charging requirements for a selected journey.

### 2. Charging Demand Forecasting
- Analyse hourly and city-level charging demand.
- Identify peak charging periods.
- Explore relationships between traffic, weather, and charging demand.

### 3. Smart Charging Station Recommendation
- Rank charging stations based on multiple parameters.
- Consider geographical distance.
- Evaluate station availability and utilization.
- Incorporate demand, ratings, and estimated waiting time.

### 4. Route and Charging Analysis
- Estimate journey distance and travel duration.
- Calculate approximate energy requirements.
- Identify potential charging stops.
- Estimate charging costs.

### 5. EV Infrastructure Analytics
- Analyse charging station utilization.
- Identify high-demand and low-utilization stations.
- Generate city-level infrastructure insights.
- Visualize charging trends and usage patterns.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Analysis | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| ML Algorithms | Linear Regression, Gradient Boosting |
| Backend | Flask, Flask-CORS |
| Frontend | HTML, CSS, JavaScript |
| Data Visualization | JavaScript-based charts |
| Model Persistence | Joblib |
| Geospatial Calculations | Haversine Formula |
| Development Tools | VS Code, Git, GitHub |

## 🧠 Machine Learning Components

The project includes the following model components:

| Model | Algorithm | Objective |
|---|---|---|
| Range Prediction | Linear Regression | Estimate range-related outcomes |
| Range Prediction | Gradient Boosting Regressor | Model nonlinear relationships |
| Demand Forecasting | Gradient Boosting Regressor | Estimate charging demand |
| Energy Prediction | Linear Regression | Estimate energy-related values |
| Rating Prediction | Implementation requires further verification | Predict station ratings |

**Note:** The current implementation uses Scikit-learn's Gradient Boosting Regressor rather than the XGBoost library. Model performance and target definitions require further validation before reporting accuracy claims.

## 📊 Dataset Description

The project documentation describes a dataset containing:

- 30,000 records.
- 35 features.
- Charging station information from 10 Tamil Nadu cities.

### Dataset Categories

| Category | Example Features |
|---|---|
| Location | City, District, Station Name |
| Charging Infrastructure | Charger Type, Charger Power, Total Ports |
| Availability | Available Ports, Occupied Ports |
| Charging Behaviour | Charging Duration, Energy Delivered |
| Demand | Demand Index, Queue Length |
| Environment | Temperature, Rainfall, Traffic Density |
| User Feedback | User Rating, Sentiment Score |
| Operations | Maintenance Flag, Overload Flag |

**Dataset availability:** The dataset is not included in the public repository. Users must provide the dataset in the expected location before running model training.

**Data authenticity:** Dataset origin and whether the records are real or synthetic should be documented and independently verified.

## 🏗️ Project Architecture

```text
EV-Charge-IQ/
│
├── backend/
│   ├── app.py
│   ├── routes/
│   │   ├── predict.py
│   │   ├── recommend.py
│   │   ├── analytics.py
│   │   ├── feedback.py
│   │   └── nlp.py
│   │
│   └── services/
│       ├── prediction_service.py
│       ├── demand_service.py
│       ├── recommendation_service.py
│       ├── route_service.py
│       └── analytics_service.py
│
├── frontend/
│   ├── index.html
│   ├── css/
│   ├── js/
│   └── assets/
│
├── ml/
│   ├── dataset/
│   ├── models/
│   ├── train_range_model.py
│   └── train_demand_model.py
│
├── data/
│
├── setup.py
├── requirements.txt
├── .gitignore
└── README.md
```

*Directory structure represents the documented project organization. Confirm actual filenames and paths against the repository before publishing.*

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or later (verify compatibility with the dependency versions).
- pip package manager.
- Git.
- A code editor such as VS Code.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Nabesh123/EV-charging-analytics.git
```

```bash
cd EV-charging-analytics
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment.

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the Dataset

Place the dataset in the expected directory:

```text
ml/dataset/ev_data.csv
```

Ensure that the dataset contains the required feature columns referenced by the model training scripts.

### Step 5: Train the Machine Learning Models

Run the project setup script:

```bash
python setup.py
```

Alternatively, train the models individually:

```bash
python ml/train_range_model.py
```

```bash
python ml/train_demand_model.py
```

Ensure the generated model files are available at the paths expected by the backend.

### Step 6: Start the Backend

```bash
python backend/app.py
```

The Flask backend is configured to run locally. Check the terminal for the actual host and port.

### Step 7: Launch the Frontend

Open the frontend entry point:

```text
frontend/index.html
```

Use a local development server if required for browser-side API requests.

## 🔌 API Endpoints

The application documents the following API endpoints:

| Endpoint | Method | Description |
|---|---|---|
| `/api/health` | GET | Backend health check |
| `/api/predict` | POST | EV prediction and trip analysis |
| `/api/recommend` | GET | Charging station recommendations |
| `/api/stations/all` | GET | Retrieve charging stations |
| `/api/analytics/insights` | GET | Infrastructure analytics |
| `/api/analytics/hourly` | GET | Hourly charging demand |
| `/api/analytics/cities` | GET | City-level analytics |

### Example API Request

```http
POST /api/predict
Content-Type: application/json
```

Example payload:

```json
{
  "origin": "Coimbatore",
  "destination": "Chennai"
}
```

*Note: This is an illustrative request. Confirm the exact required request fields from the backend implementation.*

## 📈 Model Evaluation

The machine learning workflow uses standard regression evaluation techniques.

| Metric | Purpose |
|---|---|
| MAE | Measures average absolute prediction error |
| RMSE | Penalizes larger prediction errors |
| R² Score | Measures explained variance |

Model evaluation should use independent test data, appropriate time-based validation for forecasting, and checks for data leakage.

No validated performance figures are claimed in this README.

## 🔍 Future Improvements

- Integrate verified real-world EV charging station datasets.
- Improve vehicle range estimation using actual vehicle specifications.
- Implement leakage-free time-series demand forecasting.
- Introduce Random Forest, XGBoost and other models for comparison.
- Integrate real-time charging station availability.
- Implement route-aware charging station optimization.
- Improve geospatial visualization with verified coordinates.
- Add explainable AI using SHAP.
- Introduce automated model evaluation and testing.
- Improve API security and production deployment.
- Add comprehensive documentation and reproducible experiments.

## ⚠️ Current Limitations

- Dataset provenance and authenticity require verification.
- Charging station coordinates are approximate in the current setup.
- Some prediction targets are derived from calculated values rather than independent real-world observations.
- Demand forecasting requires correction of target leakage.
- Route calculations use simplified assumptions.
- Model performance requires independent validation.
- The application is currently a prototype rather than a production-ready EV navigation platform.

## 🎓 Project Applications

Potential applications include:

- EV charging infrastructure planning.
- Charging demand analysis.
- Charging station utilization monitoring.
- EV energy consumption analysis.
- Data-driven infrastructure optimization.
- Smart mobility analytics.

## 👨‍💻 Author

**Nabesh**

GitHub: [@Nabesh123](https://github.com/Nabesh123)

---

## 📄 License

Add an appropriate open-source license to the repository before distributing or reusing the project.

---

**EV Charge IQ – Making EV Charging Smarter Through Data and Analytics.** ⚡
