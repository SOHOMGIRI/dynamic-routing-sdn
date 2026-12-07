#!/usr/bin/env python3
"""
Dynamic Routing Optimization in SDN (AR-SDN)
Component: Chaos Link Failure & SON Self-Healing Recovery Injector
Author: Bratin Roy (Roll: 12200123042)
Branch: feature/network-topology-and-chaos

Description:
    Simulates sudden physical trunk/uplink breakage (cable cuts, switch port failures)
    and subsequent automatic link recovery to evaluate controller Self-Healing speed
    and packet survival across Mesh and Scaled Clos (Fat-Tree / Leaf-Spine) topologies.
"""

import argparse
import json
import os
import subprocess
import sys
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METADATA_FILE = os.path.join(PROJECT_ROOT, "analytics", "logs", "topology_metadata.json")


def _detect_primary_trunk_interface():
    """Finds the OVS trunk interface on s1 connecting to the primary trunk/uplink."""
    try:
        res = subprocess.run(["sudo", "ovs-vsctl", "list-ports", "s1"], capture_output=True, text=True, timeout=3)
        if res.returncode == 0:
            ports = [p.strip() for p in res.stdout.splitlines() if p.strip()]
            # Prefer s1-eth3 (first uplink in fattree/leaf-spine after 2 host ports) or s1-eth2 / s1-eth5
            if os.path.exists(METADATA_FILE):
                with open(METADATA_FILE, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                arch = meta.get("architecture", "mesh")
                if arch in ("fattree", "adaptive-clos", "leaf-spine") and "s1-eth3" in ports:
                    return "s1", "s1-eth3"
            if "s1-eth2" in ports and "s1-eth5" not in ports:
                return "s1", "s1-eth2"
            if "s1-eth5" in ports:
                return "s1", "s1-eth5"
            if ports:
                return "s1", ports[-1]
    except Exception:
        pass
    return "s1", "s1-eth2"


def set_link_status(switch="s1", port="s1-eth2", status="down"):
    """Brings an Open vSwitch port down or up to simulate physical link failure."""
    action = "down" if status.lower() == "down" else "up"
    print(f"[!] CHAOS EVENT: Setting {switch} port {port} to [{action.upper()}]...")
    cmd = f"sudo ip link set dev {port} {action}"
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if res.returncode == 0:
        print(f"[+] Port {port} successfully set to {action.upper()}.")
    else:
        print(f"[X] Error altering port: {res.stderr.strip()}")


def run_chaos_test(switch="s1", port="s1-eth2", down_duration=10):
    """
    Executes a complete Self-Healing failure-and-recovery cycle:
    1. Runs normally for 5 seconds.
    2. Severs the link for down_duration seconds.
    3. Restores the link so SON Self-Healing re-integrates capacity.
    """
    print("==================================================")
    print("        SDN CHAOS LINK FAILURE INJECTOR           ")
    print("==================================================")
    print(f"[*] Starting test cycle on target link: {port}")
    print("[*] Normal operations for 5 seconds...")
    time.sleep(5)

    print(f"\n[>>>] INITIATING SUDDEN LINK SEVERANCE at {time.strftime('%X')}")
    set_link_status(switch=switch, port=port, status="down")

    print(f"[*] Link severed. Observing SON sub-15ms failover behavior for {down_duration} seconds...")
    time.sleep(down_duration)

    print(f"\n[<<<] INITIATING LINK RESTORATION at {time.strftime('%X')}")
    set_link_status(switch=switch, port=port, status="up")
    print("[+] Chaos test cycle completed. Link returned to service.\n")


if __name__ == "__main__":
    def_switch, def_port = _detect_primary_trunk_interface()

    parser = argparse.ArgumentParser(description="SDN Chaos Link Severance Tool")
    parser.add_argument("--switch", default=def_switch, help=f"Switch hosting target link (default: {def_switch})")
    parser.add_argument("--port", default=def_port, help=f"Port interface name to sever (default: {def_port})")
    parser.add_argument("--duration", type=int, default=10, help="Downtime duration in seconds")
    args = parser.parse_args()

    run_chaos_test(switch=args.switch, port=args.port, down_duration=args.duration)
