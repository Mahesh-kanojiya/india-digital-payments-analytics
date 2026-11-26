"""
Master Pipeline Runner for India Digital Payments Analytics
Orchestrates:
1. Ingestion of raw datasets from official NPCI & RBI records
2. Cleaning, schema validation, and unit normalization
3. Feature engineering (MoM, YoY, rolling averages, market share)
4. Dimension table generation for Star Schema modeling
5. Data Quality Audit report generation
"""

import sys
import os
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("PipelineRunner")

def run_all():
    logger.info("================================================================================")
    logger.info("STAGE 1: Ingesting Official Data (NPCI UPI/IMPS & RBI NEFT/RTGS)...")
    logger.info("================================================================================")
    from src.ingestion.fetch_official_data import main as ingest_main
    ingest_main()

    logger.info("================================================================================")
    logger.info("STAGE 2: Cleaning Data & Generating Quality Reports...")
    logger.info("================================================================================")
    from src.cleaning.generate_quality_report import generate_report
    generate_report()

    logger.info("================================================================================")
    logger.info("STAGE 3: Running Feature Engineering & Dimensional Modeling...")
    logger.info("================================================================================")
    from src.transformation.feature_engineering import PaymentFeatureEngineer
    project_root = os.path.dirname(os.path.abspath(__file__))
    processed_dir = os.path.join(project_root, 'data', 'processed')
    fe = PaymentFeatureEngineer(processed_dir)
    fe.run_transformations()

    logger.info("================================================================================")
    logger.info("SUCCESS: Data Pipeline completed successfully!")
    logger.info("================================================================================")

if __name__ == '__main__':
    run_all()
