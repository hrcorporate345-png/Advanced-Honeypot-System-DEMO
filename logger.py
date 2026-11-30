"""
PyHoneypot Logger - Saves all attack data to a JSON log file
and prints events to the console.
"""

import json
import threading
from datetime import datetime

LOG_FILE = "attack_logs.json"
lock = threading.Lock()  # Prevents file corruption from multiple threads


class AttackLogger:
    def log_event(self, event_type, message, ip=None, data=None):
        """Save an event to console + JSON log file."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        entry = {
            "timestamp": timestamp,
            "type": event_type,
            "message": message,
            "ip": ip,
            "data": data
        }

        # Console output
        print(f"[{timestamp}] {message}")

        # File output (thread-safe)
        with lock:
            try:
                with open(LOG_FILE, "r") as f:
                    logs = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                logs = []

            logs.append(entry)

            with open(LOG_FILE, "w") as f:
                json.dump(logs, f, indent=2)
