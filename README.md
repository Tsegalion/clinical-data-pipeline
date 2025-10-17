# Hospital Data Pipeline

A Python-based data pipeline that processes and unifies hospital data (doctors, patients, and visits) into an analytics-ready dataset for insights and reporting.

## 📁 Project Structure



## ⚙️ Setup & Usage

1. Install dependencies:
   ```bash
   pip install -r requirements.txt

Place your doctors.csv, patients.csv, and hospital_visits.csv files inside the data/ folder.

Run the script: python process_data.py

The processed dataset will be saved at: output/final_dataset.csv

📊 Analyses Supported
Daily hospital visit counts
Patients attended per doctor per month
Female-to-male visit ratio per month

id	patient_id	doctor_id	created_at	type
