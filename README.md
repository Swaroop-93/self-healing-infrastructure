# Self-Healing Infrastructure with Prometheus, Alertmanager & Ansible

An automated infrastructure monitoring and self-healing project built on AWS EC2 using Prometheus, Alertmanager, Python Flask, Ansible, and NGINX.

The system continuously monitors NGINX availability. When a failure is detected, Prometheus triggers an alert, Alertmanager sends a webhook notification to a Python Flask application, and Ansible automatically executes a recovery playbook to restart the failed service.

## Project Overview

In traditional infrastructure management, administrators often need to identify service failures and manually restart services.

This project implements an automated self-healing mechanism that detects failures and attempts recovery without manual intervention.

**Key objectives:**
- Monitor server and application health.
- Detect NGINX service failures automatically.
- Generate and manage alerts using Prometheus and Alertmanager.
- Trigger automated recovery through a Python Flask webhook.
- Restart and verify services using Ansible.
- Reduce manual intervention and improve service availability.

## Architecture

```text
                 AWS EC2 - Ubuntu
                         |
                         v
                    NGINX Server
                         |
                         v
                  Blackbox Exporter
                         |
                         v
                    Prometheus
                         |
                    Alert Rules
                         |
                         v
                   Alertmanager
                         |
                   Webhook Request
                         |
                         v
                  Python Flask App
                         |
                         v
                    Ansible
                         |
                   Recovery Playbook
                         |
                         v
                   Restart NGINX
                         |
                         v
                  Health Verification
                         |
                         v
                   Service Restored
```

## Automated Recovery Workflow

1. **Monitoring:** Prometheus continuously collects monitoring data using Node Exporter and Blackbox Exporter.
2. **Failure Detection:** Blackbox Exporter checks NGINX HTTP availability.
3. **Alert Generation:** When NGINX becomes unavailable, Prometheus triggers the `NGINXDown` alert.
4. **Alert Notification:** Alertmanager sends an HTTP webhook request to the Flask application.
5. **Recovery Execution:** Flask receives the alert and executes the Ansible recovery playbook.
6. **Service Restart:** Ansible restarts the NGINX service.
7. **Health Verification:** Ansible checks whether NGINX is responding successfully on port 80.
8. **Recovery Confirmation:** The Flask application logs the recovery result, and Prometheus can subsequently mark the alert as resolved.

## Technologies Used

| Technology | Purpose |
|---|---|
| AWS EC2 | Cloud infrastructure |
| Ubuntu 24.04 | Operating system |
| Docker & Docker Compose | Monitoring stack deployment |
| Prometheus | Metrics collection and alerting |
| Alertmanager | Alert management and webhook notifications |
| Node Exporter | Server resource monitoring |
| Blackbox Exporter | HTTP endpoint monitoring |
| Python Flask | Webhook application |
| Ansible | Automated recovery and service management |
| NGINX | Web server |
| Git & GitHub | Version control and project hosting |

## Project Structure

```text
self-healing-infrastructure/
│
├── alertmanager/
│   └── alertmanager.yml
│
├── ansible/
│   ├── inventory.ini
│   └── recovery.yml
│
├── prometheus/
│   ├── alerts.yml
│   ├── blackbox.yml
│   └── prometheus.yml
│
├── webhook/
│   └── app.py
│
├── screenshots/
│
├── scripts/
│
├── docker-compose.yml
└── .gitignore
```

## Monitoring and Alerting

The project includes monitoring rules for infrastructure health.

### 1. NGINX Down Alert

- Detects when the NGINX HTTP endpoint becomes unavailable.
- Uses Blackbox Exporter probe results.
- Triggers after the configured failure duration.
- Sends a critical alert to Alertmanager.

### 2. High CPU Usage Alert

- Monitors CPU utilization through Node Exporter.
- Triggers when CPU usage exceeds the configured threshold.
- Uses Prometheus alert rules for detection.

## Automated Recovery Using Ansible

The Ansible recovery playbook performs the following operations:

- Connects to the local web server.
- Restarts the NGINX service.
- Waits for port 80 to become available.
- Verifies the HTTP response.
- Reports the recovery result.

The Flask webhook application receives Alertmanager notifications and executes the recovery playbook for the configured NGINX failure alert.

## Installation and Setup

### Prerequisites

- AWS account
- Ubuntu EC2 instance
- SSH access to EC2
- Docker and Docker Compose
- Ansible
- Python 3 and pip
- NGINX
- Git

### Step 1: Clone the Repository

```bash
git clone git@github.com:Swaroop-93/self-healing-infrastructure.git

cd self-healing-infrastructure
```

### Step 2: Start the Monitoring Stack

```bash
docker compose up -d
```

Check running containers:

```bash
docker compose ps
```

### Step 3: Start the Flask Webhook Application

Create and activate the Python virtual environment if it does not already exist:

```bash
python3 -m venv webhook/venv

source webhook/venv/bin/activate
```

Install Flask:

```bash
pip install flask
```

Start the application:

```bash
nohup webhook/venv/bin/python -u webhook/app.py > logs/flask-output.log 2>&1 &
```

### Step 4: Verify Services

Check NGINX:

```bash
systemctl status nginx
```

Check the Flask health endpoint:

```bash
curl http://127.0.0.1:5000/health
```

Check the monitoring containers:

```bash
docker compose ps
```

### Step 5: Access Monitoring Dashboards

For security, monitoring interfaces are bound to localhost on the EC2 instance. Access them through SSH tunnels using MobaXterm.

| Service | Local access URL |
|---|---|
| Prometheus | http://127.0.0.1:19090 |
| Alertmanager | http://127.0.0.1:19093 |

The Prometheus SSH tunnel should forward your local port `19090` to EC2 port `9090`.

The Alertmanager SSH tunnel should forward your local port `19093` to EC2 port `19093`.

## Testing and Results

The automated recovery workflow was tested by intentionally stopping the NGINX service.

**Test scenario: NGINX service failure**

1. Stopped the NGINX service.
2. Blackbox Exporter detected the HTTP endpoint failure.
3. Prometheus generated the `NGINXDown` alert.
4. Alertmanager sent a webhook notification.
5. Flask received the alert and triggered Ansible.
6. Ansible successfully restarted NGINX.
7. Port 80 and HTTP response verification succeeded.
8. Alertmanager subsequently received the resolved notification.

**Observed Ansible recovery result:**

```text
PLAY RECAP
ok=5
changed=1
unreachable=0
failed=0
```

**Result:** The automated NGINX recovery workflow completed successfully without manual service restart.

## Security Considerations

- Monitoring services are bound to localhost rather than exposed publicly.
- SSH is used for secure server access.
- Sensitive credentials and private keys must not be committed to GitHub.
- Virtual environments, Python cache files, and application logs are excluded through `.gitignore`.

## Future Enhancements

- Add Grafana dashboards for infrastructure visualization.
- Implement automated recovery for additional services.
- Add Slack or email alert notifications.
- Integrate CI/CD using Jenkins.
- Implement recovery history and reporting.
- Add more infrastructure health checks.

## Learning Outcomes

Through this project, I gained practical experience in:

- Deploying applications and monitoring tools on AWS EC2.
- Configuring Prometheus monitoring and alert rules.
- Managing notifications using Alertmanager.
- Building Python Flask webhook integrations.
- Automating service recovery using Ansible.
- Working with Docker Compose and Linux services.
- Managing project code using Git and GitHub.

## Author

**Jyothi Swaroop Makina**

GitHub: [Swaroop-93](https://github.com/Swaroop-93)

LinkedIn: [Jyothi Swaroop](https://www.linkedin.com/in/jyothi-swaroop-makina-3a158a35b)

---

**Project:** Self-Healing Infrastructure with Prometheus, Alertmanager & Ansible

**Platform:** AWS EC2 | Ubuntu 24.04

**Status:** Automated NGINX recovery successfully tested.
