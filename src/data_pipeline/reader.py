import csv
import logging
from typing import Iterator

logger = logging.getLogger(__name__)

class CsvDataReader:
    """
    Class responsible for reading data from a CSV file.
    """
    def __init__(self, file_path: str):
        self.file_path = file_path

    def read_data(self) -> Iterator[dict]:
        """
        Reads the CSV file and yields each row as a dictionary.
        """
        try:
            with open(self.file_path, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row_idx, row in enumerate(reader):
                    yield row
        except FileNotFoundError:
            logger.error(f"Data file not found at path: {self.file_path}")
        except Exception as e:
            logger.error(f"Error reading file {self.file_path}: {e}")
