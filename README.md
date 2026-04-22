# Python-Based Cloud Intrusion Detection and Automated Response System on AWS

A complete, production-ready system that monitors logs for brute-force attacks, detects malicious IPs, and automatically responds by blocking them via AWS Network ACLs and sending alerts to Telegram.

## Architecture

1. **Monitor**: Continuously tails the specified log file (e.g., `/var/log/auth.log`) to identify failed login attempts.
2. **Detector**: Tracks the frequency of failed attempts per IP. Flags IPs that exceed the configured threshold (e.g., >5 attempts in 5 minutes).
3. **Response**: Uses `boto3` to communicate with AWS EC2 and dynamically insert a `DENY` rule into a specific Network ACL (NACL) to block the attacker.
4. **Alerts**: Uses the Telegram Bot API to notify administrators of the attack and the action taken.
5. **Dashboard**: An optional FastAPI dashboard (`/alerts`) to view currently blocked IPs and tracking statistics.

## Features

- Real-time log monitoring.
- In-memory threshold detection with rolling time windows.
- Automated AWS network-level blocking (via NACLs).
- Telegram notifications.
- REST API Dashboard (FastAPI).
- Dockerized for easy deployment.

## Setup Instructions

### 1. Prerequisites
- Python 3.10+
- AWS Account with programmatic access (Access Key ID & Secret)
- Telegram Bot Token (from BotFather) & Chat ID
- Docker (optional, for containerized deployment)

### 2. Installation
Clone the repository and install dependencies:
```bash
git clone <your-repo-url>
cd cloud-attack-detection
pip install -r requirements.txt
```

### 3. Configuration
Copy the `.env.example` to `.env` and fill in your details:
```bash
cp .env.example .env
```
Ensure you provide a valid `AWS_NACL_ID` and your Telegram credentials.

## How to Run

### Local Testing (Simulated Logs)
1. Start the main application (it will automatically create `logs/auth.log` if it doesn't exist):
```bash
python -m app.main
```
2. In a separate terminal, run the log simulator to inject fake attack logs:
```bash
python simulate_logs.py
```
3. Watch the terminal output of the main app to see it detect the attacks, or visit the dashboard: `http://localhost:8000/alerts`

### Deploying via Docker
```bash
docker build -t cloud-attack-detection .
docker run -d --name ids-app --env-file .env -v /var/log/auth.log:/app/logs/auth.log cloud-attack-detection
```
*(Note: adjust the volume mount `-v` to point to your server's actual auth log).*
