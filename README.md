<div align="center">

# 🚚 Logi-Predict
### Intelligent Shipment Delay Forecasting & Hub Operations Command Center

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.0-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Machine Learning](https://img.shields.io/badge/ML-Delay_Forecasting-FF6F00?style=for-the-badge&logo=scikit-learn&logoColor=white)](#)
[![Render](https://img.shields.io/badge/Deployed_on-Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)](https://logi-predict.onrender.com/)

**Live Demo:** [https://logi-predict.onrender.com/](https://logi-predict.onrender.com/)

*Anticipating freight bottlenecks, automating inter-hub distance lookup, and predicting delivery risk before SLA breaches occur.*

---

[Overview](#-overview) • [Key Features](#-key-features) • [Workflow](#-two-step-prediction-workflow) • [Team Contributions](#-team-contributions) • [Quick Start](#-quick-start-local-setup)

</div>

---

## 📖 Overview

**Logi-Predict** is a full-stack logistics decision-support platform designed to help dispatchers and supply chain operators forecast shipment delays in real time. Instead of relying on static transit estimates, the platform combines calibrated inter-hub road distances, carrier historical performance, warehouse dwell time, and destination weather telemetry into a single unified command center.

---

## ✨ Key Features

- **🧠 ML-Powered Delay Forecasting:** Estimates expected arrival delay (in hours), computes predicted ETA, and classifies shipments into `ON_TIME`, `WATCH`, or `AT_RISK`.
- **📍 Automated Hub Distance Routing:** Built-in road distance lookup (`HUB_DISTANCES_KM`) across 21 major Indian freight corridors with a dynamic **Save** button that appears as soon as Origin and Destination hubs are chosen.
- **📊 Interactive Command Center UI:** Multi-tab operational dashboard (`Command Center`, `Shipments`, `Analytics`, `Network`, `Reports`, and `+ New Shipment`) with Light/Dark theme switching and Chart.js visualizations.
- **🛡️ Production Hardening & Governance:**
  - Dedicated `/privacy/`, `/terms/`, and custom `404` error handling.
  - Database-backed `/bug-report/` form with honeypot spam protection, rate limiting, and Django Admin moderation.
  - Crawler-ready `/robots.txt` and `/sitemap.xml` endpoints, environment-driven secrets (`USE_HTTPS`), and WhiteNoise static compression.

---

## 🔄 Two-Step Prediction Workflow

1. **Select Hubs:** Choose an **Origin Hub** and **Destination Hub** in the `+ New Shipment` tab.
2. **Save Distance:** The **Save** button dynamically appears beneath the hub fields—clicking it auto-populates the exact inter-hub road distance (`km`).
3. **Configure & Forecast:** Select the carrier, warehouse processing hours, planned transit hours, and weather condition, then click **Run Delay Forecast & Log Shipment** to generate the ML delay prediction and risk status.

---

## 👥 Team Contributions

This project was built collaboratively by a 5-member team, with each member owning a core stage of the end-to-end pipeline:

| Team Member | Role & Key Responsibilities |
| :--- | :--- |
| **Subhadip Ghorai** | **Data Collection & Preprocessing:** Sourced raw logistics and transit datasets, handled missing values, removed outliers, and cleaned feature columns for reliable model ingestion. |
| **Sukanta Mondal** | **Machine Learning Engineering:** Engineered domain features, trained and evaluated the delay prediction ML model, and exported the serialized model artifacts for inference. |
| **Dipankar Pramanik** | **Backend Architecture & Database:** Built core Django models (`Shipment`, `Carrier`), database migrations, and server-side business logic. |
| **Souvik Naskar** | **Backend APIs & Integration:** Integrated the trained ML predictor service, weather service handlers, and backend request routing. |
| **Sk Altamash Ali** | **Frontend UI/UX, Full-Stack Integration & Production Deployment:** Designed and refined the interactive dashboard,implemented the 20-point production checklist (Privacy, Terms, Bug Report + Admin, custom 404, SEO routes, cookie banner, client/server validation, environment secret hardening), and managed Git & Render cloud deployment. |

---

## 🛠️ Tech Stack

- **Backend & ORM:** Python, Django, SQLite
- **Machine Learning & Data:** Scikit-Learn / Joblib, NumPy, Pandas
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5, Chart.js
- **Deployment & Security:** Git, GitHub, Render PaaS, WhiteNoise, Environment-based Secrets

---

## 🚀 Quick Start (Local Setup)

<details>
<summary><b>Click to expand local installation instructions</b></summary>

1. **Clone the repository**
   ```bash
   git clone https://github.com/Altamash-022/Logi_Predict.git
   cd Logi_Predict
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r backend/requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp backend/.env.example backend/.env
   ```

5. **Run migrations & start the server**
   ```bash
   cd backend
   python manage.py migrate
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/` in your browser.

</details>

---

## 📂 Project Structure

```text
Logi_Predict/
├── backend/
│   ├── config/                 # Django project settings, URLs & WSGI
│   ├── predictor/
│   │   ├── migrations/         # Database schema & default carrier seeds
│   │   ├── static/images/      # Lightweight SVG favicon & OG preview
│   │   ├── templates/predictor/# Dashboard, Privacy, Terms, Bug Report & 404
│   │   ├── admin.py            # Django Admin config (Shipments, Carriers, BugReports)
│   │   ├── models.py           # Shipment, Carrier, BugReport & HUB_DISTANCES_KM
│   │   ├── sitemaps.py         # Static view sitemap generator
│   │   ├── urls.py             # App-level routing
│   │   └── views.py            # Forecast, save_distance, validation & legal views
│   ├── .env.example            # Safe environment variable template
│   └── manage.py
└── README.md
```

---

<div align="center">
  <sub>Built with ❤️ by Subhadip, Sukanta, Dipankar, Souvik, and Sk Altamash Ali</sub>
</div>
