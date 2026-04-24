"""Ion Transport Unit (ITU) data loader."""

import csv
import json
from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class ITURecord:
    """Single Ion Transport Unit record."""
    itu_id: str
    platform_id: str
    environment: str
    concentration: float
    temperature: float
    lfi: float
    nifp: float
    dhct: float
    rkt: float
    msc: float
    icfd: float
    ntii: float
    days_to_failure: int


class ITULoader:
    """Load and manage Ion Transport Unit data."""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.records: List[ITURecord] = []

    def load_from_csv(self, filepath: str) -> List[ITURecord]:
        """Load ITU data from CSV file."""
        records = []
        with open(filepath, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                record = ITURecord(
                    itu_id=row.get('itu_id', ''),
                    platform_id=row.get('platform_id', ''),
                    environment=row.get('environment', ''),
                    concentration=float(row.get('concentration', 1.0)),
                    temperature=float(row.get('temperature', 298.15)),
                    lfi=float(row.get('lfi', 0.0)),
                    nifp=float(row.get('nifp', 0.0)),
                    dhct=float(row.get('dhct', 0.0)),
                    rkt=float(row.get('rkt', 0.0)),
                    msc=float(row.get('msc', 0.0)),
                    icfd=float(row.get('icfd', 0.0)),
                    ntii=float(row.get('ntii', 0.0)),
                    days_to_failure=int(row.get('days_to_failure', 38)),
                )
                records.append(record)

        self.records = records
        return records

    def get_statistics(self) -> Dict[str, float]:
        """Get statistics from loaded ITU data."""
        if not self.records:
            return {}

        lfi_values = [r.lfi for r in self.records]
        return {
            "count": len(self.records),
            "mean_lfi": sum(lfi_values) / len(lfi_values),
            "max_lfi": max(lfi_values),
            "min_lfi": min(lfi_values),
        }
