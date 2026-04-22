import time
import logging
from collections import defaultdict
from app.config import settings

logger = logging.getLogger(__name__)

class IntrusionDetector:
    def __init__(self):
        # Store failed attempts: { 'ip': [timestamp1, timestamp2, ...] }
        self.failed_attempts = defaultdict(list)
        self.blocked_ips = set()
        
    def add_failed_attempt(self, ip_address: str) -> bool:
        """
        Records a failed attempt for an IP.
        Returns True if the IP should be blocked (threshold exceeded).
        """
        if ip_address in self.blocked_ips:
            return False # Already blocked
            
        current_time = time.time()
        self.failed_attempts[ip_address].append(current_time)
        
        # Clean up old attempts outside the time window
        window_start = current_time - settings.TIME_WINDOW_SECONDS
        self.failed_attempts[ip_address] = [
            ts for ts in self.failed_attempts[ip_address] if ts > window_start
        ]
        
        # Check threshold
        if len(self.failed_attempts[ip_address]) >= settings.MAX_FAILED_ATTEMPTS:
            logger.warning(f"Threshold exceeded for IP: {ip_address}")
            self.blocked_ips.add(ip_address)
            # Cleanup memory for blocked IP
            del self.failed_attempts[ip_address]
            return True
            
        return False
        
    def get_status(self):
        """Returns the current state of the detector for the dashboard."""
        return {
            "blocked_ips": list(self.blocked_ips),
            "tracked_ips_count": len(self.failed_attempts),
            "threshold": settings.MAX_FAILED_ATTEMPTS,
            "time_window_seconds": settings.TIME_WINDOW_SECONDS
        }
