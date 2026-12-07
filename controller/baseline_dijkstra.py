#!/usr/bin/env python3
"""
Dynamic Routing Optimization in SDN
Component: Classical Static Shortest-Path Baseline (OSPF / Dijkstra Equivalent)
Author: Sohom Giri (Roll: 12200123157) - Team Lead & Core Engine Architect
Branch: feature/adaptive-routing-engine

Description:
    Implements classical static shortest path routing (OSPF equivalent) with
    dynamic host learning so it can benchmark accurately on both the legacy
    6-switch Mesh and the scaled 12-switch Leaf-Spine / 20-switch Fat-Tree Clos.
    Demonstrates the flaws of traditional static algorithms:
    - Uses fixed static hop count metrics (Cost = 1.0 per link).
    - Congestion-Blind: Funnels all flows along the same path even when saturated.
    - Lacks SON Self-Optimization & sub-15ms surgical flow migration.
"""

import json
import os
import time

import networkx as nx
from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER, set_ev_cls
from ryu.lib import hub
from ryu.lib.packet import arp, ether_types, ethernet
from ryu.lib.packet import packet
from ryu.ofproto import ofproto_v1_3
from ryu.topology.api import get_link, get_switch


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(PROJECT_ROOT, "analytics", "logs")
METADATA_FILE = os.path.join(LOG_DIR, "topology_metadata.json")


class StaticBaselineController(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super(StaticBaselineController, self).__init__(*args, **kwargs)
        self.topology_api_app = self
        self.network_graph = nx.DiGraph()
        self.datapaths = {}
        self.inter_switch_ports = set()
        self.known_switch_ports = {}
        self.host_locations = {}
        self.ip_to_mac = {}

        os.makedirs(LOG_DIR, exist_ok=True)
        self._load_metadata()
        self.logger.info("=====================================================")
        self.logger.info("   CLASSICAL STATIC BASELINE (OSPF / Hop-Count)      ")
        self.logger.info("=====================================================")
        self.discovery_thread = hub.spawn(self._discovery_loop)

    def _load_metadata(self):
        if os.path.exists(METADATA_FILE):
            try:
                with open(METADATA_FILE, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                for h in meta.get("hosts", {}).values():
                    self.host_locations[h["mac"]] = (int(h["dpid"]), int(h["port"]))
                    self.ip_to_mac[h["ip"]] = h["mac"]
                return
            except Exception:
                pass
        self.host_locations = {
            "00:00:00:00:00:01": (1, 1),
            "00:00:00:00:00:02": (2, 1),
            "00:00:00:00:00:03": (4, 1),
            "00:00:00:00:00:04": (5, 1),
        }

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        self.datapaths[datapath.id] = datapath

        match = parser.OFPMatch()
        actions = [parser.OFPActionOutput(ofproto.OFPP_CONTROLLER, ofproto.OFPCML_NO_BUFFER)]
        inst = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions)]
        mod = parser.OFPFlowMod(datapath=datapath, priority=0, match=match, instructions=inst)
        datapath.send_msg(mod)

    def _discovery_loop(self):
        while True:
            try:
                switch_list = get_switch(self.topology_api_app, None)
                for s in switch_list:
                    self.network_graph.add_node(s.dp.id)
                    ports = self.known_switch_ports.setdefault(s.dp.id, set())
                    for p in s.ports:
                        if p.port_no < s.dp.ofproto.OFPP_MAX:
                            ports.add(p.port_no)

                links = get_link(self.topology_api_app, None)
                trunks = set()
                for l in links:
                    trunks.add((l.src.dpid, l.src.port_no))
                    trunks.add((l.dst.dpid, l.dst.port_no))
                    # Static routing: every link weight = 1.0 (Hop Count)
                    self.network_graph.add_edge(l.src.dpid, l.dst.dpid, port=l.src.port_no, weight=1.0)
                    self.network_graph.add_edge(l.dst.dpid, l.src.dpid, port=l.dst.port_no, weight=1.0)
                if trunks:
                    self.inter_switch_ports = trunks
            except Exception:
                pass
            hub.sleep(2)

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        msg = ev.msg
        datapath = msg.datapath
        dpid = datapath.id
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        in_port = msg.match["in_port"]

        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocols(ethernet.ethernet)[0]
        if eth.ethertype in (ether_types.ETH_TYPE_LLDP, ether_types.ETH_TYPE_IPV6):
            return

        src_mac = eth.src
        dst_mac = eth.dst
        if (dpid, in_port) not in self.inter_switch_ports:
            self.host_locations[src_mac] = (dpid, in_port)

        if eth.ethertype == ether_types.ETH_TYPE_ARP:
            arp_pkt = pkt.get_protocol(arp.arp)
            if arp_pkt and arp_pkt.opcode == arp.ARP_REQUEST and arp_pkt.dst_ip in self.ip_to_mac:
                t_mac = self.ip_to_mac[arp_pkt.dst_ip]
                rep = packet.Packet()
                rep.add_protocol(ethernet.ethernet(ethertype=ether_types.ETH_TYPE_ARP, dst=src_mac, src=t_mac))
                rep.add_protocol(arp.arp(opcode=arp.ARP_REPLY, src_mac=t_mac, src_ip=arp_pkt.dst_ip, dst_mac=src_mac, dst_ip=arp_pkt.src_ip))
                rep.serialize()
                datapath.send_msg(parser.OFPPacketOut(
                    datapath=datapath, buffer_id=ofproto.OFP_NO_BUFFER,
                    in_port=ofproto.OFPP_CONTROLLER,
                    actions=[parser.OFPActionOutput(in_port)], data=rep.data
                ))
            return

        if dst_mac not in self.host_locations:
            return

        dst_dpid, dst_port = self.host_locations[dst_mac]
        if dpid == dst_dpid:
            out_port = dst_port
        else:
            try:
                path = nx.shortest_path(self.network_graph, source=dpid, target=dst_dpid, weight="weight")
                out_port = self.network_graph[dpid][path[1]]["port"]
            except Exception:
                return

        actions = [parser.OFPActionOutput(out_port)]
        match = parser.OFPMatch(in_port=in_port, eth_dst=dst_mac, eth_src=src_mac)
        inst = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions)]
        mod = parser.OFPFlowMod(datapath=datapath, priority=10, match=match, instructions=inst, idle_timeout=15)
        datapath.send_msg(mod)

        data = msg.data if msg.buffer_id == ofproto.OFP_NO_BUFFER else None
        out = parser.OFPPacketOut(datapath=datapath, buffer_id=msg.buffer_id, in_port=in_port, actions=actions, data=data)
        datapath.send_msg(out)
