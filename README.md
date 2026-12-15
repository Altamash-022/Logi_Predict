🚚 Logi-Predict
Intelligent Shipment Delay Forecasting & Hub Operations Command Center
Live Demo: https://logi-predict.onrender.com/
Anticipating freight bottlenecks, automating inter-hub distance lookup, and predicting delivery risk before SLA breaches occur.Overview • Key Features • Workflow • Team Contributions • Quick Start📖 OverviewLogi-Predict is a full-stack logistics decision-support platform designed to help dispatchers and supply chain operators forecast shipment delays in real time. Instead of relying on static transit estimates, the platform combines calibrated inter-hub road distances, carrier historical performance, warehouse dwell time, and destination weather telemetry into a single unified command center.✨ Key Features🧠 ML-Powered Delay Forecasting: Estimates expected arrival delay (in hours), computes predicted ETA, and classifies shipments into ON_TIME, WATCH, or AT_RISK.📍 Automated Hub Distance Routing: Built-in road distance lookup (HUB_DISTANCES_KM) across 21 major Indian freight corridors with a dynamic Save button that appears as soon as Origin and Destination hubs are chosen.📊 Interactive Command Center UI: Multi-tab operational dashboard (Command Center, Shipments, Analytics, Network, Reports, and + New Shipment) with Light/Dark theme switching and Chart.js visualizations.🛡️ Production Hardening & Governance:Dedicated /privacy/, /terms/, and custom 404 error handling.Database-backed /bug-report/ form with honeypot spam protection, rate limiting, and Django Admin moderation.Crawler-ready /robots.txt and /sitemap.xml endpoints, environment-driven secrets (USE_HTTPS), and WhiteNoise static compression.🔄 Two-Step Prediction WorkflowSelect Hubs: Choose an Origin Hub and Destination Hub in the + New Shipment tab.Save Distance: The Save button dynamically appears beneath the hub fields—clicking it auto-populates the exact inter-hub road distance (km).Configure & Forecast: Select the carrier, warehouse processing hours, planned transit hours, and weather condition, then click Run Delay Forecast & Log Shipment to generate the ML delay prediction and risk status.👥 Team ContributionsThis project was built collaboratively by a 5-member team, with each member owning a core stage of the end-to-end pipeline:Team MemberRole & Key ResponsibilitiesSubhadip GhoraiData Collection & Preprocessing: Sourced raw logistics and transit datasets, handled missing values, removed outliers, and cleaned feature columns for reliable model ingestion.Sukanta MondalMachine Learning Engineering: Engineered domain features, trained and evaluated the delay prediction ML model, and exported the serialized model artifacts for inference.Dipankar PramanikBackend Architecture & Database: Built core Django models (Shipment, Carrier), database migrations, and server-side business logic.Souvik NaskarBackend APIs & Integration: Integrated the trained ML predictor service, weather service handlers, and backend request routing.Sk Altamash AliFrontend UI/UX, Full-Stack Integration & Production Deployment: Designed and refined the interactive dashboard, built the dynamic hub-selection Save distance flow, updated the HUB_DISTANCES_KM matrix, implemented the 20-point production checklist (Privacy, Terms, Bug Report + Admin, custom 404, SEO routes, cookie banner, client/server validation, environment secret hardening), and managed Git & Render cloud deployment.🛠️ Tech StackBackend & ORM: Python, Django, SQLiteMachine Learning & Data: Scikit-Learn / Joblib, NumPy, PandasFrontend: HTML5, CSS3, JavaScript, Bootstrap 5, Chart.jsDeployment & Security: Git, GitHub, Render PaaS, WhiteNoise, Environment-based Secrets🚀 Quick Start (Local Setup)Clone the repositorygit clone https://github.com/Altamash-022/Logi_Predict.git
cd Logi_Predict
Create and activate a virtual environmentpython -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
Install dependenciespip install -r backend/requirements.txt
Configure environment variablescp backend/.env.example backend/.env
Run migrations & start the servercd backend
python manage.py migrate
python manage.py runserver
Open http://127.0.0.1:8000/ in your browser.📂 Project StructureLogi_Predict/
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
