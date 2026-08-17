#!/usr/bin/env python3
import subprocess
import datetime

LOG_FILE = "/var/log/trinity-watchdog.log"

def log(msg):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"[{now}] [WATCHDOG] {msg}\n"
    print(formatted, end="")
    try:
        with open(LOG_FILE, "a") as f:
            f.write(formatted)
    except Exception:
        pass

def run_cmd(cmd):
    try:
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return res.returncode, res.stdout.strip()
    except Exception as e:
        return 1, str(e)

def check_and_heal_service(service_name, proc_pattern):
    code, out = run_cmd(f"systemctl is-active {service_name}")
    is_active = (code == 0 and out == "active")
    
    code_pgrep, _ = run_cmd(f"pgrep -f '{proc_pattern}'")
    has_proc = (code_pgrep == 0)

    if is_active and has_proc:
        log(f"OK: {service_name} is active and process '{proc_pattern}' is running.")
        return

    log(f"WARNING: {service_name} degraded (active={is_active}, proc={has_proc}). Self-healing triggered.")
    run_cmd(f"systemctl restart {service_name}")
    log(f"HEALED: Sent restart signal to {service_name}.")

def main():
    log("Running periodic self-healing health check...")
    check_and_heal_service("claude-remote-control.service", "claude rc")
    check_and_heal_service("codex-remote-control.service", "codex app-server")

if __name__ == "__main__":
    main()
