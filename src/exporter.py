import logging
from typing import List
from pathlib import Path
import pandas as pd
from config.settings import DATA_DIR
from src.parser import JobModel

logger = logging.getLogger(__name__)

class DataExporter:
    """Exports structured models into CSV and JSON files using Pandas."""

    def __init__(self, jobs: List[JobModel]):
        self.jobs = jobs
        self.df = pd.DataFrame([job.model_dump() for job in jobs]) if jobs else pd.DataFrame()

    def to_csv(self, filename: str = "jobs.csv") -> Path:
        """Exports data to CSV format."""
        file_path = DATA_DIR / filename
        if self.df.empty:
            logger.warning("Dataframe is empty. Generating empty CSV file.")
            self.df.to_csv(file_path, index=False)
            return file_path

        self.df.to_csv(file_path, index=False, encoding="utf-8")
        logger.info(f"Successfully exported {len(self.df)} jobs to {file_path}")
        return file_path

    def to_json(self, filename: str = "jobs.json") -> Path:
        """Exports data to JSON format."""
        file_path = DATA_DIR / filename
        if self.df.empty:
            logger.warning("Dataframe is empty. Generating empty JSON file.")
            file_path.write_text("[]", encoding="utf-8")
            return file_path

        self.df.to_json(file_path, orient="records", indent=4, force_ascii=False)
        logger.info(f"Successfully exported {len(self.df)} jobs to {file_path}")
        return file_path