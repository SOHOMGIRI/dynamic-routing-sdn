#!/usr/bin/env python3
"""
Dynamic Routing Optimization in SDN (AR-SDN)
Component: Scaled Multi-Tier Clos & Leaf-Spine Data Center Topologies
Authors: Bratin Roy (Roll: 12200123042) & Sohom Giri (Roll: 12200123157)

Description:
    Provides scalable, production-representative Mininet OpenFlow 1.3 fabrics for
    evaluating AR-SDN + Self-Organizing Network (SON) performance beyond small meshes:

    1. fattree (Default Scaled Architecture - 20 Switches, 16 Hosts, 32 Core/Pod Links):
       - k=4 Three-Tier Clos Fat-Tree (Al-Fares et al., SIGCOMM 2008).
       - 4 Core switches (c1-c4, DPID 17-20)
       - 8 Aggregation/Spine switches across 4 Pods (a1-a8, DPID 9-16)
       - 8 Edge/Leaf switches across 4 Pods (e1-e8, DPID 1-8)
       - 16 End Hosts (h1-h16, 10.0.0.1 - 10.0.0.16)
       - Provides 4 edge-disjoint cross-pod paths for multi-path SON optimization.

    2. leaf-spine (12 Switches, 16 Hosts, 32 Fabric Links):
       - Two-tier full bipartite Clos topology: 4 Spine (sp1-sp4, DPID 9-12) and
         8 Leaf switches (lf1-lf8, DPID 1-8), 2 hosts per leaf.

    3. mesh (Legacy 6-Switch, 4-Host Redundant Mesh):
       - Preserved 100% for backward compatibility and baseline unit validation.

    Exports `analytics/logs/topology_metadata.json` at launch so the controller and
    Streamlit NOC dashboard automatically discover exact capacities, base delays,
    switch tiers, and layout coordinates.
"""

import argparse
from functools import partial
import json
import os
import time

from mininet.cli import CLI
from mininet.link import TCLink
from mininet.log import info, setLogLevel
from mininet.net import Mininet
from mininet.node import OVSSwitch, RemoteController
from mininet.topo import Topo


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(PROJECT_ROOT, "analytics", "logs")
METADATA_FILE = os.path.join(LOG_DIR, "topology_metadata.json")


def _export_metadata(arch_name, switches_meta, hosts_meta, links_meta):
    """Writes topology metadata for controller capacity awareness and UI rendering."""
    os.makedirs(LOG_DIR, exist_ok=True)
    payload = {
        "architecture": arch_name,
        "timestamp": time.time(),
        "switch_count": len(switches_meta),
        "host_count": len(hosts_meta),
        "inter_switch_link_count": len(links_meta),
        "switches": switches_meta,
        "hosts": hosts_meta,
        "links": links_meta,
    }
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


class FatTreeClosTopo(Topo):
    """
    k=4 Three-Tier Clos Fat-Tree Architecture (20 Switches, 16 Hosts).
    Solves STP's 7-hop diameter & 50%-blocked-link limitation via SON Proxy-ARP.
    """

    def __init__(self, k=4, **opts):
        self.k = k
        self.switches_meta = {}
        self.hosts_meta = {}
        self.links_meta = []
        super().__init__(**opts)

    def build(self):
        k = self.k
        num_pods = k
        half_k = k // 2
        num_core = half_k * half_k  # 4 core switches

        core_switches = []
        agg_switches = []
        edge_switches = []

        info(f"*** Building k={k} Fat-Tree Clos Fabric ({num_core} Core, {num_pods * half_k} Agg, {num_pods * half_k} Edge, {num_pods * half_k * half_k} Hosts)...\n")

        # 1. Edge (Leaf) switches: DPIDs 1 .. 8
        for pod in range(num_pods):
            for idx in range(half_k):
                dpid_num = pod * half_k + idx + 1
                name = f"s{dpid_num}"
                sw = self.addSwitch(name, dpid=f"{dpid_num:016x}")
                edge_switches.append(sw)
                self.switches_meta[name] = {
                    "dpid": dpid_num,
                    "label": f"e{dpid_num} (Leaf P{pod})",
                    "tier": "Edge/Leaf",
                    "pod": pod,
                    "x": (dpid_num - 1) * 2.0 + 1.0,
                    "y": 1.0,
                }

        # 2. Aggregation (Spine) switches: DPIDs 9 .. 16
        agg_offset = num_pods * half_k
        for pod in range(num_pods):
            for idx in range(half_k):
                dpid_num = agg_offset + pod * half_k + idx + 1
                name = f"s{dpid_num}"
                sw = self.addSwitch(name, dpid=f"{dpid_num:016x}")
                agg_switches.append(sw)
                self.switches_meta[name] = {
                    "dpid": dpid_num,
                    "label": f"a{pod * half_k + idx + 1} (Agg P{pod})",
                    "tier": "Aggregation",
                    "pod": pod,
                    "x": (pod * half_k + idx) * 2.0 + 1.0,
                    "y": 3.0,
                }

        # 3. Core switches: DPIDs 17 .. 20
        core_offset = agg_offset + num_pods * half_k
        for i in range(num_core):
            dpid_num = core_offset + i + 1
            name = f"s{dpid_num}"
            sw = self.addSwitch(name, dpid=f"{dpid_num:016x}")
            core_switches.append(sw)
            self.switches_meta[name] = {
                "dpid": dpid_num,
                "label": f"c{i + 1} (Core)",
                "tier": "Core",
                "pod": -1,
                "x": 2.0 + i * 3.6,
                "y": 5.0,
            }

        # 4. End Hosts: 2 hosts per Edge switch (h1 .. h16)
        host_num = 1
        for edge_idx, edge_name in enumerate(edge_switches):
            edge_dpid = edge_idx + 1
            for h_slot in range(half_k):
                h_name = f"h{host_num}"
                ip_addr = f"10.0.0.{host_num}/24"
                mac_addr = f"00:00:00:00:00:{host_num:02x}"
                self.addHost(h_name, ip=ip_addr, mac=mac_addr)
                self.addLink(h_name, edge_name, bw=100, delay="1ms")
                self.hosts_meta[h_name] = {
                    "ip": f"10.0.0.{host_num}",
                    "mac": mac_addr,
                    "switch": edge_name,
                    "dpid": edge_dpid,
                    "port": h_slot + 1,
                    "x": self.switches_meta[edge_name]["x"] + (-0.45 if h_slot == 0 else 0.45),
                    "y": -0.4,
                }
                host_num += 1

        # 5. Inter-Switch Links: Edge <-> Aggregation within each Pod
        for pod in range(num_pods):
            for e_idx in range(half_k):
                e_name = edge_switches[pod * half_k + e_idx]
                for a_idx in range(half_k):
                    a_name = agg_switches[pod * half_k + a_idx]
                    # Make first pod primary uplink (s1 <-> s9) the 15 Mbps stress bottleneck candidate
                    is_primary_uplink = (e_name == "s1" and a_name == "s9")
                    bw = 15 if is_primary_uplink else 25
                    delay_ms = 5 if is_primary_uplink else 3
                    self.addLink(e_name, a_name, bw=bw, delay=f"{delay_ms}ms", max_queue_size=100)
                    self.links_meta.append({
                        "src": e_name,
                        "dst": a_name,
                        "src_dpid": self.switches_meta[e_name]["dpid"],
                        "dst_dpid": self.switches_meta[a_name]["dpid"],
                        "capacity_mbps": bw,
                        "base_delay_ms": float(delay_ms),
                        "tier": "Edge-Agg",
                        "is_primary_trunk": is_primary_uplink,
                    })

        # 6. Inter-Switch Links: Aggregation <-> Core across Pods
        for pod in range(num_pods):
            for a_idx in range(half_k):
                a_name = agg_switches[pod * half_k + a_idx]
                for c_sub in range(half_k):
                    core_idx = a_idx * half_k + c_sub
                    c_name = core_switches[core_idx]
                    bw = 30
                    delay_ms = 4
                    self.addLink(a_name, c_name, bw=bw, delay=f"{delay_ms}ms", max_queue_size=120)
                    self.links_meta.append({
                        "src": a_name,
                        "dst": c_name,
                        "src_dpid": self.switches_meta[a_name]["dpid"],
                        "dst_dpid": self.switches_meta[c_name]["dpid"],
                        "capacity_mbps": bw,
                        "base_delay_ms": float(delay_ms),
                        "tier": "Agg-Core",
                        "is_primary_trunk": False,
                    })

        _export_metadata("fattree", self.switches_meta, self.hosts_meta, self.links_meta)


class LeafSpineClosTopo(Topo):
    """
    12-Switch, 16-Host Two-Tier Leaf-Spine Clos Fabric.
    - 8 Leaf Switches (s1..s8) + 4 Spine Switches (s9..s12).
    - Full bipartite Clos connectivity (32 inter-switch links).
    """

    def __init__(self, num_leaf=8, num_spine=4, hosts_per_leaf=2, **opts):
        self.num_leaf = num_leaf
        self.num_spine = num_spine
        self.hosts_per_leaf = hosts_per_leaf
        self.switches_meta = {}
        self.hosts_meta = {}
        self.links_meta = []
        super().__init__(**opts)

    def build(self):
        info(f"*** Building Leaf-Spine Clos Fabric ({self.num_spine} Spine, {self.num_leaf} Leaf, {self.num_leaf * self.hosts_per_leaf} Hosts)...\n")

        leaf_switches = []
        spine_switches = []

        for i in range(1, self.num_leaf + 1):
            name = f"s{i}"
            self.addSwitch(name, dpid=f"{i:016x}")
            leaf_switches.append(name)
            self.switches_meta[name] = {
                "dpid": i,
                "label": f"lf{i} (Leaf)",
                "tier": "Edge/Leaf",
                "pod": (i - 1) // 2,
                "x": (i - 1) * 2.0 + 1.0,
                "y": 1.0,
            }

        for j in range(1, self.num_spine + 1):
            dpid_num = self.num_leaf + j
            name = f"s{dpid_num}"
            self.addSwitch(name, dpid=f"{dpid_num:016x}")
            spine_switches.append(name)
            self.switches_meta[name] = {
                "dpid": dpid_num,
                "label": f"sp{j} (Spine)",
                "tier": "Spine",
                "pod": -1,
                "x": 2.0 + (j - 1) * 3.6,
                "y": 4.0,
            }

        host_num = 1
        for leaf_idx, leaf_name in enumerate(leaf_switches):
            leaf_dpid = leaf_idx + 1
            for h_slot in range(self.hosts_per_leaf):
                h_name = f"h{host_num}"
                ip_addr = f"10.0.0.{host_num}/24"
                mac_addr = f"00:00:00:00:00:{host_num:02x}"
                self.addHost(h_name, ip=ip_addr, mac=mac_addr)
                self.addLink(h_name, leaf_name, bw=100, delay="1ms")
                self.hosts_meta[h_name] = {
                    "ip": f"10.0.0.{host_num}",
                    "mac": mac_addr,
                    "switch": leaf_name,
                    "dpid": leaf_dpid,
                    "port": h_slot + 1,
                    "x": self.switches_meta[leaf_name]["x"] + (-0.45 if h_slot == 0 else 0.45),
                    "y": -0.4,
                }
                host_num += 1

        for leaf_name in leaf_switches:
            for sp_idx, spine_name in enumerate(spine_switches):
                is_primary_uplink = (leaf_name == "s1" and sp_idx == 0)
                bw = 15 if is_primary_uplink else 25
                delay_ms = 5 if is_primary_uplink else 4
                self.addLink(leaf_name, spine_name, bw=bw, delay=f"{delay_ms}ms", max_queue_size=100)
                self.links_meta.append({
                    "src": leaf_name,
                    "dst": spine_name,
                    "src_dpid": self.switches_meta[leaf_name]["dpid"],
                    "dst_dpid": self.switches_meta[spine_name]["dpid"],
                    "capacity_mbps": bw,
                    "base_delay_ms": float(delay_ms),
                    "tier": "Leaf-Spine",
                    "is_primary_trunk": is_primary_uplink,
                })

        _export_metadata("leaf-spine", self.switches_meta, self.hosts_meta, self.links_meta)


class AdaptiveClosTopo(FatTreeClosTopo):
    """
    Adaptive Topology Construction Fabric (20 Switches, 16 Hosts, 38 Inter-Switch Links).
    Extends k=4 Fat-Tree Clos by constructing 6 cross-pod Small-World express bypass
    bridges between congested Pod pairs (Edge-to-Edge & Agg-to-Agg shortcuts).
    Reduces cross-pod hop stretch from 4 hops down to 2 hops without STP blocking.
    """

    def build(self):
        super().build()
        info("*** Constructing Adaptive Cross-Pod Express Shortcuts...\n")
        shortcuts = [
            ("s1", "s3", 30, 2),
            ("s2", "s4", 30, 2),
            ("s5", "s7", 30, 2),
            ("s6", "s8", 30, 2),
            ("s9", "s15", 35, 3),
            ("s12", "s14", 35, 3),
        ]
        for u, v, bw, delay_ms in shortcuts:
            self.addLink(u, v, bw=bw, delay=f"{delay_ms}ms", max_queue_size=120)
            self.links_meta.append({
                "src": u,
                "dst": v,
                "src_dpid": self.switches_meta[u]["dpid"],
                "dst_dpid": self.switches_meta[v]["dpid"],
                "capacity_mbps": bw,
                "base_delay_ms": float(delay_ms),
                "tier": "Adaptive Bypass",
                "is_primary_trunk": False,
            })

        _export_metadata("adaptive-clos", self.switches_meta, self.hosts_meta, self.links_meta)


def build_architecture(arch="fattree"):
    if arch == "fattree":
        return FatTreeClosTopo(k=4)
    if arch == "adaptive-clos":
        return AdaptiveClosTopo(k=4)
    if arch == "leaf-spine":
        return LeafSpineClosTopo(num_leaf=8, num_spine=4, hosts_per_leaf=2)
    if arch == "mesh":
        from mesh_topology import DynamicMeshTopo
        return DynamicMeshTopo()
    raise ValueError(f"Unknown architecture '{arch}'. Choose from: fattree, adaptive-clos, leaf-spine, mesh")


def start_network(arch="fattree"):
    topo = build_architecture(arch)
    ovs13 = partial(OVSSwitch, protocols="OpenFlow13")

    net = Mininet(
        topo=topo,
        switch=ovs13,
        controller=None,
        link=TCLink,
        autoSetMacs=True,
        autoStaticArp=False,  # Exercise real Controller Proxy-ARP (no pre-populated host ARP tables needed)
    )

    info("*** Connecting to Remote Ryu SDN Controller at 127.0.0.1:6653...\n")
    net.addController("c0", controller=RemoteController, ip="127.0.0.1", port=6653)

    net.start()
    info(f"*** Waiting 4s for Ryu LLDP topology discovery on '{arch}' Clos fabric...\n")
    time.sleep(4)
    info(f"*** Scaled '{arch}' Fabric Initialized Successfully.\n")
    info("*** Type 'pingall' to verify loop-free SON Proxy-ARP reachability or 'exit' to quit.\n")
    CLI(net)
    net.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AR-SDN Scaled Clos Topology Launcher")
    parser.add_argument(
        "--arch",
        choices=["fattree", "adaptive-clos", "leaf-spine", "mesh"],
        default="fattree",
        help="Mininet fabric architecture (default: fattree 20-switch k=4 Clos)",
    )
    args = parser.parse_args()
    setLogLevel("info")
    start_network(arch=args.arch)
