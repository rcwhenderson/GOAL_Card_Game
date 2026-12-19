"""What the game needs to know from Tailscale: our address, and the other computers of the network."""
import json
import os
import shutil
import subprocess

# Used when the command is not in the PATH
USUAL_PLACES = [r"C:\Program Files\Tailscale\tailscale.exe", "/usr/local/bin/tailscale", "/opt/homebrew/bin/tailscale",
                "/Applications/Tailscale.app/Contents/MacOS/Tailscale"]
NOT_COMPUTERS = {"android", "ios", "tvos"}


class TailscaleError(Exception):
    """Tailscale can't be used; the text says why, for the player."""


def get_status():
    command = shutil.which("tailscale") or next((path for path in USUAL_PLACES if os.path.exists(path)), None)
    if command is None:
        raise TailscaleError("Tailscale is not installed on this computer.")
    try:
        result = subprocess.run([command, "status", "--json"], capture_output=True, timeout=5,
                                env={**os.environ, "TAILSCALE_BE_CLI": "1"},  # Mac: the app is also the command
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))  # Windows: no terminal
        status = json.loads(result.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        raise TailscaleError("Tailscale does not answer. Is it started?")
    if status.get("BackendState") != "Running":
        raise TailscaleError("Tailscale is not connected. Open it and log in, then try again.")
    return status


def ipv4(node):
    return next((ip for ip in node.get("TailscaleIPs") or [] if "." in ip), None)


def own_address():
    """The Tailscale address of this computer. Raises TailscaleError if there is none."""
    address = ipv4(get_status()["Self"])
    if address is None:
        raise TailscaleError("Tailscale gave no address to this computer.")
    return address


def other_computers():
    """[(name, address, online)] of the other computers, those online first. Can raise TailscaleError."""
    computers = []
    for node in (get_status().get("Peer") or {}).values():
        address = ipv4(node)
        if address is not None and node.get("OS", "").lower() not in NOT_COMPUTERS:
            name = node.get("DNSName", "").split(".")[0] or node.get("HostName", address)
            computers.append((name, address, bool(node.get("Online"))))
    return sorted(computers, key=lambda computer: (not computer[2], computer[0]))
