# config/settings.py

# Network Configuration
HOST = "localhost"
PORT = 9999

# QKD Protocol Parameters
DEFAULT_QUBIT_COUNT = 300
SIMULATION_DISTANCE_KM = 0  # Default to 0 (perfect channel)

# Physics of the Channel
ATTENUATION_DB_PER_KM = 0.2  # Standard loss for optical fiber (dB/km)

# Security Thresholds
MAX_SAFE_QBER = 0.11  # ~11% QBER is the theoretical limit for BB84

# Logging
LOG_LEVEL = "INFO"
