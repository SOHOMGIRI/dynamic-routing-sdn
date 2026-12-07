#!/bin/bash
# Script to launch Mininet Fabric (fattree | adaptive-clos | leaf-spine | mesh)
ARCH="${1:-fattree}"
echo "====================================================="
echo "   STARTING MININET FABRIC: ${ARCH^^} (Bratin Roy)"
echo "====================================================="
if [ "$ARCH" = "mesh" ]; then
    sudo python3 topologies/mesh_topology.py
else
    sudo python3 topologies/scaled_clos_topology.py --arch "$ARCH"
fi
