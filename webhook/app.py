from flask import Flask, request, jsonify
from pathlib import Path
import subprocess
import logging
import threading
import time

app = Flask(__name__)

# Find the project directory automatically
BASE_DIR = Path(__file__).resolve().parent.parent

INVENTORY = BASE_DIR / "ansible" / "inventory.ini"
PLAYBOOK = BASE_DIR / "ansible" / "recovery.yml"
LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=str(LOG_DIR / "webhook.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

last_recovery = 0
recovery_lock = threading.Lock()
COOLDOWN_SECONDS = 60


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "self-healing-webhook"
    }), 200


@app.route("/alert", methods=["POST"])
def receive_alert():

    global last_recovery

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    alerts = data.get("alerts", [])

    if not isinstance(alerts, list):
        return jsonify({"error": "Invalid alerts list"}), 400

    results = []

    for alert in alerts:

        labels = alert.get("labels", {})
        alert_name = labels.get("alertname", "Unknown")
        status = alert.get("status", data.get("status", "unknown"))

        logging.info(
            "Alert received: %s, Status: %s",
            alert_name,
            status
        )

        # Only recover for the NGINXDown firing alert
        if alert_name != "NGINXDown" or status != "firing":
            results.append({
                "alert": alert_name,
                "action": "ignored"
            })
            continue

        with recovery_lock:

            if time.time() - last_recovery < COOLDOWN_SECONDS:
                logging.info("Recovery skipped due to cooldown")
                results.append({
                    "alert": alert_name,
                    "action": "cooldown"
                })
                continue

            last_recovery = time.time()

            try:
                logging.info("Starting Ansible recovery")

                process = subprocess.run(
                    [
                        "ansible-playbook",
                        "-i", str(INVENTORY),
                        str(PLAYBOOK)
                    ],
                    cwd=str(BASE_DIR),
                    capture_output=True,
                    text=True,
                    timeout=120
                )

                logging.info("Ansible output:\n%s", process.stdout)

                if process.stderr:
                    logging.warning(
                        "Ansible errors/output:\n%s",
                        process.stderr
                    )

                if process.returncode == 0:
                    logging.info("NGINX recovery successful")

                    results.append({
                        "alert": alert_name,
                        "action": "recovered",
                        "message": "Ansible playbook completed successfully"
                    })

                else:
                    logging.error("Ansible recovery failed")

                    results.append({
                        "alert": alert_name,
                        "action": "failed"
                    })

            except subprocess.TimeoutExpired:
                logging.error("Ansible recovery timed out")
                results.append({
                    "alert": alert_name,
                    "action": "timeout"
                })

            except Exception:
                logging.exception("Error executing Ansible")
                results.append({
                    "alert": alert_name,
                    "action": "error"
                })

    return jsonify({
        "message": "Alert processing completed",
        "results": results
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
