#!/usr/bin/env python3
"""
Dynamic Routing Optimization in SDN (AR-SDN)
Component: Traffic Generator (Elephant vs. Mice Flow Synthesis - Scaled Clos Ready)
Author: Bratin Roy (Roll: 12200123042)
Branch: feature/network-topology-and-chaos

Description:
    Simulates real-world data center / cloud traffic patterns across Mesh or
    Scaled Clos (Fat-Tree / Leaf-Spine) Mininet topologies:
    1. Mice Flows: Continuous low-bandwidth latency-sensitive flows (HTTP/DNS simulation).
    2. Elephant Flows: High-bandwidth bursts (e.g., 18 Mbps on a 15 Mbps trunk/uplink)
       to trigger SON Self-Optimization and evaluate dynamic detouring.
"""

import argparse
import json
import os
import subprocess
import sys
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METADATA_FILE = os.path.join(PROJECT_ROOT, "analytics", "logs", "topology_metadata.json")


def _get_default_endpoints():
    """Selects optimal cross-pod endpoints from topology_metadata.json if available."""
    if os.path.exists(METADATA_FILE):
        try:
            with open(METADATA_FILE, "r", encoding="utf-8") as f:
                meta = json.load(f)
            hosts = meta.get("hosts", {})
            arch = meta.get("architecture", "mesh")
            if arch in ("fattree", "adaptive-clos", "leaf-spine") and "h1" in hosts and "h16" in hosts:
                return "h1", "h16", hosts["h16"]["ip"]
            if "h1" in hosts and "h2" in hosts:
                return "h1", "h2", hosts["h2"]["ip"]
        except Exception:
            pass
    return "h1", "h2", "10.0.0.2"


def _exec_in_host(host_name, inner_cmd, background=False):
    """Runs a command inside a Mininet host namespace using mnexec (fallback to mn -m)."""
    pid_proc = subprocess.run(
        ["pgrep", "-f", f"mininet:{host_name}$"],
        capture_output=True,
        text=True,
    )
    pids = [p.strip() for p in pid_proc.stdout.splitlines() if p.strip()]
    if pids:
        full_cmd = f"sudo mnexec -a {pids[0]} {inner_cmd}"
    else:
        full_cmd = f"sudo mn -m --target {host_name} {inner_cmd}"

    if background:
        return subprocess.Popen(full_cmd, shell=True)
    return subprocess.run(full_cmd, shell=True)


def run_iperf_server(host_name=None):
    """Starts iperf3 server on destination host."""
    _, def_dst, _ = _get_default_endpoints()
    target = host_name or def_dst
    print(f"[*] Starting iperf3 server on {target}...")
    _exec_in_host(target, "iperf3 -s -D")


def inject_mice_flow(src=None, dst_ip=None, duration=30, port=5001):
    """Generates continuous lightweight latency-sensitive packets (port 5001)."""
    def_src, _, def_ip = _get_default_endpoints()
    src_host = src or def_src
    target_ip = dst_ip or def_ip
    print(f"[+] Injecting Mice Flow: {src_host} -> {target_ip}:{port} (500 Kbps, Duration: {duration}s)...")
    _exec_in_host(src_host, f"iperf3 -c {target_ip} -p {port} -u -b 500K -t {duration}", background=True)


def inject_elephant_flow(src=None, dst_ip=None, bandwidth="18M", duration=20, port=5201):
    """
    Generates a high-bandwidth burst exceeding bottleneck capacity (15 Mbps),
    triggering SON Self-Optimization detouring without dropping packets.
    """
    def_src, _, def_ip = _get_default_endpoints()
    src_host = src or def_src
    target_ip = dst_ip or def_ip
    print(f"[!] INJECTING ELEPHANT FLOW: {src_host} -> {target_ip}:{port} | Rate: {bandwidth} | Duration: {duration}s")
    _exec_in_host(src_host, f"iperf3 -c {target_ip} -p {port} -u -b {bandwidth} -t {duration}")


if __name__ == "__main__":
    def_src, def_dst, def_ip = _get_default_endpoints()

    parser = argparse.ArgumentParser(description="SDN Dynamic Traffic Injector")
    parser.add_argument("--mode", choices=["mice", "elephant", "mixed"], default="mixed", help="Traffic profile to inject")
    parser.add_argument("--src", default=def_src, help=f"Source Mininet host (default: {def_src})")
    parser.add_argument("--dst-host", default=def_dst, help=f"Destination host for iperf3 server (default: {def_dst})")
    parser.add_argument("--dst-ip", default=def_ip, help=f"Destination IP (default: {def_ip})")
    parser.add_argument("--rate", default="18M", help="Elephant flow bandwidth rate (e.g., 18M)")
    parser.add_argument("--duration", type=int, default=25, help="Burst duration in seconds")
    args = parser.parse_args()

    print("==================================================")
    print("      SDN TRAFFIC SYNTHESIS & STRESS ENGINE       ")
    print("==================================================")

    run_iperf_server(args.dst_host)

    if args.mode == "mice":
        inject_mice_flow(src=args.src, dst_ip=args.dst_ip, duration=args.duration)
    elif args.mode == "elephant":
        inject_elephant_flow(src=args.src, dst_ip=args.dst_ip, bandwidth=args.rate, duration=args.duration)
    elif args.mode == "mixed":
        inject_mice_flow(src=args.src, dst_ip=args.dst_ip, duration=args.duration + 5)
        print("[*] Mice flow active. Injecting elephant congestion spike in 5 seconds...")
        time.sleep(5)
        inject_elephant_flow(src=args.src, dst_ip=args.dst_ip, bandwidth=args.rate, duration=args.duration)
