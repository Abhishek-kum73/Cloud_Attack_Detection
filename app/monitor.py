import os
import time
import re
import logging
from app.config import settings

logger = logging.getLogger(__name__)

# Regex to match standard SSH failed password logs and extract IP
# Example: "Failed password for invalid user admin from 192.168.1.100 port 54321 ssh2"
FAILED_LOGIN_REGEX = re.compile(r"Failed password for (?:invalid user )?\w+ from (\d+\.\d+\.\d+\.\d+)")

def tail_logs():
    """
    Generator that tails the log file and yields new lines as they are added.
    """
    log_path = settings.LOG_FILE_PATH
    
    if not os.path.exists(log_path):
        logger.warning(f"Log file not found: {log_path}. Creating a dummy one for testing.")
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
        with open(log_path, 'w') as f:
            f.write("")

    with open(log_path, 'r') as f:
        # Move to the end of file
        f.seek(0, 2)
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue
            yield line

def parse_log_line(line: str):
    """
    Parses a log line and returns the IP address if it's a failed login attempt.
    """
    match = FAILED_LOGIN_REGEX.search(line)
    if match:
        return match.group(1)
    return None
