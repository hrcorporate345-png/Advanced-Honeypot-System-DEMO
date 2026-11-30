"""
PyHoneypot - An Advanced Multi-Service Honeypot System
Author: Your Name
GitHub: https://github.com/yourusername/pyhoneypot
"""

import socket
import threading
import json
import time
import os
from datetime import datetime
from logger import AttackLogger

# Load configuration file
with open("config.json", "r") as f:
    CONFIG = json.load(f)

logger = AttackLogger()


class HoneypotService:
    """
    A single honeypot service that listens on a port
    and captures attacker behavior.
    """

    def __init__(self, service_name, port, banner):
        self.service_name = service_name
        self.port = port
        self.banner = banner
        self.host = CONFIG["listen_host"]

    def start(self):
        """Start listening on the configured port."""
        try:
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((self.host, self.port))
            server.listen(5)
            logger.log_event(
                "SYSTEM", f"[+] {self.service_name} honeypot started on port {self.port}"
            )

            while True:
                client_socket, attacker_ip = server.accept()
                # Handle each attacker connection in a separate thread
                thread = threading.Thread(
                    target=self.handle_connection,
                    args=(client_socket, attacker_ip),
                    daemon=True
                )
                thread.start()

        except Exception as e:
            logger.log_event("ERROR", f"[!] {self.service_name} error: {e}")

    def handle_connection(self, client_socket, attacker_ip):
        """
        Handle the attacker's connection:
        - Send a fake banner
        - Capture everything they type
        - Log the full session
        """
        port = attacker_ip[1]
        ip = attacker_ip[0]
        session_start = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        logger.log_event(
            "ATTACK",
            f"[!] {self.service_name} hit from {ip}:{port}",
            ip=ip
        )

        try:
            client_socket.settimeout(30)

            # Send fake service banner
            client_socket.send(self.banner.encode())

            # Capture attacker input
            while True:
                data = client_socket.recv(1024)
                if not data:
                    break

                captured = data.decode(errors="ignore").strip()
                logger.log_event(
                    "CAPTURE",
                    f"[{self.service_name}] {ip} sent: {captured}",
                    ip=ip,
                    data=captured
                )

                # Fake response to keep attacker engaged
                client_socket.send(b"command not recognized\r\n")

        except socket.timeout:
            pass
        except Exception:
            pass
        finally:
            session_end = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            logger.log_event(
                "SESSION_END",
                f"[-] Session {ip} ended ({session_start} -> {session_end})",
                ip=ip
            )
            client_socket.close()


class SSHHoneypot(HoneypotService):
    """
    Fake SSH server that logs usernames and passwords
    typed by attackers.
    """

    def __init__(self):
        super().__init__(
            "SSH",
            CONFIG["services"]["ssh"]["port"],
            "SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.1\r\n"
        )
        self.fake_username = "admin"
        self.fake_password = "admin123"

    def handle_connection(self, client_socket, attacker_ip):
        ip = attacker_ip[0]
        logger.log_event("ATTACK", f"[!] SSH connection from {ip}", ip=ip)

        try:
            client_socket.settimeout(30)
            client_socket.send(b"login: ")
            username = client_socket.recv(1024).decode(errors="ignore").strip()

            client_socket.send(b"password: ")
            password = client_socket.recv(1024).decode(errors="ignore").strip()

            logger.log_event(
                "CREDENTIALS",
                f"[!] SSH Credentials captured -> Username: {username} | Password: {password}",
                ip=ip,
                data=f"user={username},pass={password}"
            )

            # Fake shell interaction
            client_socket.send(b"Welcome to Ubuntu 22.04 LTS\r\nroot@server:~$ ")

            while True:
                data = client_socket.recv(1024)
                if not data:
                    break
                command = data.decode(errors="ignore").strip()
                logger.log_event(
                    "COMMAND",
                    f"[SSH] {ip} executed: {command}",
                    ip=ip,
                    data=command
                )
                client_socket.send(b"command not found\r\nroot@server:~$ ")

        except Exception:
            pass
        finally:
            client_socket.close()


def main():
    print("=" * 60)
    print("        PyHoneypot - Advanced Honeypot System")
    print("=" * 60)

    threads = []

    # Start the SSH honeypot
    ssh_pot = SSHHoneypot()
    t = threading.Thread(target=ssh_pot.start, daemon=True)
    t.start()
    threads.append(t)

    # Start other services (HTTP, FTP, Telnet)
    for service_name, service_cfg in CONFIG["services"].items():
        if service_name == "ssh":
            continue
        service = HoneypotService(
            service_name.upper(),
            service_cfg["port"],
            service_cfg["banner"]
        )
        t = threading.Thread(target=service.start, daemon=True)
        t.start()
        threads.append(t)

    print("[*] All honeypot services running. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[!] Shutting down honeypot...")
        logger.log_event("SYSTEM", "Honeypot stopped by user")


if __name__ == "__main__":
    main()
