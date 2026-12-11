\# Logi-Predict: Supply Chain Delivery Predictor



\## 1. Project Overview



Logi-Predict is a machine learning-based supply chain delivery prediction system that estimates shipment delays, predicts delivery arrival times and identifies high-risk shipments.



\## 2. Project Objectives



\- Predict shipment delays in hours.

\- Calculate predicted delivery ETA.

\- Classify shipment delivery status.

\- Identify high-risk shipments.

\- Support simulated shipment rerouting.

\- Provide an interactive monitoring dashboard.



\## 3. Technologies Used



\- Python 3.12

\- Pandas

\- NumPy

\- Scikit-learn

\- Linear Regression

\- Joblib

\- Django

\- Django REST Framework

\- SQLite

\- HTML, CSS and JavaScript

\- Bootstrap

\- Chart.js



\## 4. Team Responsibilities



| Member | Responsibility |

|---|---|

| Subhadip | Data cleaning and preprocessing |

| Sukanta Mandal | Feature engineering, ML training and evaluation |

| Dipankar | Django backend and API integration |



\## 5. Machine Learning Model



\*\*Selected algorithm:\*\* Linear Regression



\*\*Dataset size:\*\* 5,000 synthetic shipment records



\*\*Training data:\*\* 80%



\*\*Testing data:\*\* 20%



\*\*Model evaluation:\*\*



| Metric | Result |

|---|---|

| MAE | 1.6620 hours |

| RMSE | 2.0741 hours |

| R² Score | 0.4876 |



\## 6. Model Input Features



1\. Origin

2\. Destination

3\. Carrier

4\. Weather condition

5\. Distance in kilometres

6\. Planned lead hours

7\. Shipment creation hour

8\. Shipment creation day of week

9\. Shipment creation month



\## 7. Prediction Outputs



\- Predicted delay in hours

\- Planned ETA

\- Predicted ETA

\- Delivery status

\- Risk classification



\## 8. Risk Classification



| Predicted Delay | Risk Level |

|---|---|

| Below 2 hours | Low Risk |

| 2 to below 4 hours | Watch |

| 4 hours or above | At Risk |



\## 9. API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| GET | /api/health/ | System health check |

| GET | /api/shipments/ | Shipment records |

| GET | /api/carriers/ | Carrier information |

| POST | /api/predict/ | Generate shipment prediction |



\## 10. Installation and Execution



Install Python 3.12.



Open PowerShell inside the project folder.



Run:



```powershell

cd backend

py -3.12 -m pip install -r requirements.txt

py -3.12 manage.py migrate

py -3.12 manage.py check

py -3.12 manage.py runserver

```



Open the dashboard:



http://127.0.0.1:8000/



\## 11. Project Limitations



\- Weather information is simulated.

\- Rerouting is simulated.

\- The dataset is synthetic.

\- Historical shipment records may contain previous model predictions.

\- Warehouse processing hours and historical carrier delay averages are not direct inputs to the current ML model.

\- Dashboard timestamps are displayed in UTC.

\- The application is intended for academic demonstration and local development.



\## 12. Future Improvements



\- Real-time weather API integration.

\- GPS-based shipment tracking.

\- Real-time route optimization.

\- Training with real-world logistics datasets.

\- Improved prediction accuracy.

\- Production deployment and authentication.



\## 13. Conclusion



Logi-Predict integrates machine learning, backend services, database management and dashboard visualization to demonstrate predictive shipment delay monitoring and early risk identification.

