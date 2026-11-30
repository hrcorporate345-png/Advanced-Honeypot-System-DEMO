# Advanced-Honeypot-System-DEMO
Educational honeypot project — simulates fake network services (SSH/HTTP/FTP/Telnet) to detect and log malicious activity.

# PyHoneypot 

An advanced multi-service honeypot system written in pure Python.

##  Disclaimer
This tool is for **educational purposes and authorized security testing only**.
Deploy it only on systems you own or have permission to test.

##  What does it do?
- Runs fake SSH, HTTP, FTP, and Telnet servers
- Captures attacker IPs, credentials, and commands
- Saves all activity to `attack_logs.json`
- Uses threads to handle many attackers at once

## How to Run
```bash
git clone https://github.com/hrcorporation345-pnd/pyhoneypot.git
cd pyhoneypot
python3 honeypot.py
