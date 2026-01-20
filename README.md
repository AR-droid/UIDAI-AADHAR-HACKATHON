# AIDE Platform - Aadhaar Intelligence & Decision Engine

An autonomous AI-driven decision support platform for UIDAI, transforming Aadhaar enrolment and update data into actionable governance intelligence.

## Features

- **Real-time Analytics Dashboard** - KPIs, trends, heatmaps, and age distribution
- **8 Intelligence Insight Categories** - Temporal, Geographic, Demographic, Anomaly, Operational, Forecast, Comparative, Policy
- **Agentic AI System** - 5 specialized agents with transparent reasoning
- **Autonomous Operations** - Background monitoring with alert generation
- **Natural Language Interface** - Chat with the AI about data insights

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
python3 app.py

# Open browser
open http://localhost:5000
```

## Project Structure

```
├── app.py              # Flask REST API
├── analytics.py        # Advanced analytics engine
├── ml_models.py        # ML models (Anomaly, Forecast)
├── alerts.py           # Alert management system
├── scheduler.py        # Autonomous operations
├── agents/             # Agentic AI system
│   ├── base_agent.py
│   ├── monitoring_agent.py
│   ├── anomaly_agent.py
│   ├── forecasting_agent.py
│   ├── policy_agent.py
│   └── nl_agent.py
├── static/             # Frontend
│   ├── index.html
│   ├── css/styles.css
│   └── js/app.js
└── data files
    ├── clean_enrolment.csv
    ├── clean_biometric.csv
    └── clean_demographic.csv
```

## Technologies

- **Backend:** Flask, Pandas, NumPy, Scikit-learn, Statsmodels, APScheduler
- **Frontend:** Vanilla JS, Chart.js, CSS3 (Dark/Light mode)
- **AI/ML:** Isolation Forest, ARIMA, Pattern Analysis

## License

MIT License - UIDAI Aadhaar Hackathon 2026
