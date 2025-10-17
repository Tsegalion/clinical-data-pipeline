import pandas as pd
import os
from logger import logger
from sqlalchemy import create_engine, text
import config
from dotenv import load_dotenv

# Load environment variables from .env file -----
load_dotenv()

def extract():
    """Extract raw data from CSV files."""
    doctors = pd.read_csv("data/doctors.csv")
    patients = pd.read_csv("data/patients.csv")
    visits = pd.read_csv("data/hospital_visits.csv")
    logger.info("Data extracted successfully.")
    return doctors, patients, visits

def transform(doctors, patients, visits):
    """Transform data into a single clean dataset."""
    # Add suffixes to avoid column name collisions
    doctors = doctors.add_suffix("_doc")
    patients = patients.add_suffix("_pat")

    merged = (
        visits
        .merge(doctors, left_on="doctor_id", right_on="id_doc")
        .merge(patients, left_on="patient_id", right_on="id_pat")
    )
    logger.info(f"Merged columns: {merged.columns.tolist()}")

    # Rename and select important columns
    final_dataset = merged.rename(columns={
        "id": "visit_id",
        "created_at": "visit_date",
        "name_doc": "doctor_name",
        "name_pat": "patient_name",
        "sex_pat": "sex"
    })[["visit_id", "visit_date", "doctor_name", "patient_name", "sex", "type"]]

    logger.info("Transformation complete.")
    logger.info(f"Number of rows in final dataset: {len(final_dataset)}")
    return final_dataset

def load_to_postgres(final_dataset, db_url):
    """Load the final dataset into a PostgreSQL database."""
    engine = create_engine(db_url)
    table_name = config.TABLE_NAME

    with engine.begin() as conn:  # Use `begin()` to ensure transactions are committed
        for _, row in final_dataset.iterrows():
            insert_query = text("""
                INSERT INTO hospital_visits (visit_id, visit_date, doctor_name, patient_name, sex, type)
                VALUES (:visit_id, :visit_date, :doctor_name, :patient_name, :sex, :type)
                ON CONFLICT (visit_id) DO NOTHING
            """)
            conn.execute(insert_query, row.to_dict())
    logger.info(f"Final dataset loaded into table '{table_name}'")

def main():
    try:
        # Database connection URL (update with your credentials)
        db_url = os.getenv("DB_URL")

        doctors, patients, visits = extract()
        final_dataset = transform(doctors, patients, visits)
        load_to_postgres(final_dataset, db_url)
        logger.info("ETL process completed successfully.")
    except Exception as e:
        logger.error(f"ETL process failed: {e}", exc_info=True)

if __name__ == "__main__":
    main()
