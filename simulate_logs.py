import time
import random
import os

LOG_FILE = "logs/auth.log"

# Ensure logs directory exists
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

IPS = [
    "192.168.1.50",
    "10.0.0.15",
    "203.0.113.42",
    "198.51.100.2"
]

USERS = ["root", "admin", "ubuntu", "test"]

def generate_log():
    ip = random.choice(IPS)
    user = random.choice(USERS)
    # Simulate a burst of attacks from one IP to trigger threshold quickly sometimes
    if random.random() < 0.3:
        ip = "203.0.113.99" # The malicious IP
    
    log_line = f"Failed password for invalid user {user} from {ip} port {random.randint(10000, 60000)} ssh2\n"
    
    with open(LOG_FILE, "a") as f:
        f.write(log_line)
    
    print(f"Generated log: {log_line.strip()}")

if __name__ == "__main__":
    print(f"Starting log simulation. Writing to {LOG_FILE}...")
    try:
        while True:
            generate_log()
            # Random delay between 0.5 and 2 seconds
            time.sleep(random.uniform(0.5, 2.0))
    except KeyboardInterrupt:
        print("\nLog simulation stopped.")
