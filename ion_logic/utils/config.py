"""Configuration loader for YAML/TOML files."""

import json
import os
from typing import Any, Dict, Optional


class ConfigLoader:
    """Load configuration from YAML or JSON files."""

    def __init__(self, config_dir: str = "configs"):
        self.config_dir = config_dir

    def load_yaml(self, filename: str) -> Dict[str, Any]:
        """Load YAML configuration file."""
        # Simple YAML parser for basic configs
        filepath = os.path.join(self.config_dir, filename)
        if not os.path.exists(filepath):
            return self._get_default_config()

        config = {}
        with open(filepath, 'r') as f:
            current_section = "root"
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if line.endswith(':'):
                    current_section = line[:-1]
                    config[current_section] = {}
                elif ':' in line and current_section != "root":
                    key, value = line.split(':', 1)
                    key = key.strip()
                    value = value.strip()
                    # Try to parse value
                    if value.lower() == 'true':
                        value = True
                    elif value.lower() == 'false':
                        value = False
                    else:
                        try:
                            if '.' in value:
                                value = float(value)
                            else:
                                value = int(value)
                        except ValueError:
                            pass
                    config[current_section][key] = value

        return config

    def load_json(self, filename: str) -> Dict[str, Any]:
        """Load JSON configuration file."""
        filepath = os.path.join(self.config_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                return json.load(f)
        return self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            "environment": {
                "name": "default",
                "concentration": 1.0,
                "temperature": 298.15,
            },
            "transport": {
                "lfi_threshold": 0.38,
                "electroneutrality": True,
            },
            "descriptors": {
                "weights": {
                    "nifp": 0.26,
                    "dhct": 0.22,
                    "rkt": 0.20,
                    "msc": 0.16,
                    "icfd": 0.10,
                    "ntii": 0.06,
                }
            },
        }
