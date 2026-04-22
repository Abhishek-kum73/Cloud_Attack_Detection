import os
import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
import uvicorn

from app.config import settings
from app.monitor import tail_logs, parse_log_line
from app.detector import IntrusionDetector
from app.response import block_ip
from app.alerts import send_telegram_alert

# Ensure logs directory exists before configuring logging
os.makedirs("logs", exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("main")
detector = IntrusionDetector()

async def monitor_logs_task():
    """Background task to continuously monitor logs."""
    logger.info("Starting log monitoring task...")
    
    # Run the blocking generator in a thread-like executor 
    # to avoid blocking the asyncio event loop
    loop = asyncio.get_running_loop()
    
    def watch_logs():
        for line in tail_logs():
            ip_address = parse_log_line(line)
            if ip_address:
                logger.info(f"Failed login attempt detected from IP: {ip_address}")
                should_block = detector.add_failed_attempt(ip_address)
                
                if should_block:
                    logger.warning(f"Initiating block for IP: {ip_address}")
                    success = block_ip(ip_address)
                    
                    if success:
                        send_telegram_alert(ip_address, "Blocked via AWS NACL")
                    else:
                        send_telegram_alert(ip_address, "Failed to block via AWS NACL")
                        
    # Run the watch_logs blocking loop in an executor
    await loop.run_in_executor(None, watch_logs)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Start the background monitoring task
    task = asyncio.create_task(monitor_logs_task())
    yield
    # Shutdown: Cancel the background task
    task.cancel()

app = FastAPI(title="Cloud Intrusion Detection System", lifespan=lifespan)

@app.get("/")
def read_root():
    return {"message": "Cloud Intrusion Detection System is running. Check /alerts for dashboard."}

@app.get("/alerts")
def get_alerts():
    """Dashboard endpoint to view current status and blocked IPs."""
    return detector.get_status()

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
