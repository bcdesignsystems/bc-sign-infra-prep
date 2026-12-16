# TP02: synthesis and test log, v1.0.0

- Packet Tracer file: `TP02_v1.0.0.pkt`
- Addressing plan: `TP02-plan_v1.0.0.md`
- Devices: PC-Damien, PC-Sun (VLAN 20 MARKETING), PC-Lucie, PC-Eddie (VLAN 23 ACCOUNTING), SW-MARKETING and SW-ACCOUNTING (2960-24TT), CORE-SWITCH (3650, multilayer)
- **Result: ✅ routing between VLAN 20 and VLAN 23 works.**

## Test 1: PCs configured, switches NOT yet configured (factory default)

State: the 7 devices are cabled per the plan, and the PCs have their IP, mask and gateway.
The switches still have their factory configuration: every port is in **VLAN 1**, and there's no SVI or `ip routing` on the CORE.

### `ipconfig` on PC-Damien
```
FastEthernet0 Connection:(default port)
   Link-local IPv6 Address.........: FE80::230:F2FF:FE17:1A68
   IPv4 Address....................: 192.168.20.10
   Subnet Mask.....................: 255.255.255.0
   Default Gateway.................: ::
                                     192.168.20.1
```

### Ping Damien → Sun (same network 192.168.20.0/24): ✅ SUCCESS
```
C:\>ping 192.168.20.11
Reply from 192.168.20.11: bytes=32 time=1ms TTL=128
Reply from 192.168.20.11: bytes=32 time<1ms TTL=128
Reply from 192.168.20.11: bytes=32 time<1ms TTL=128
Reply from 192.168.20.11: bytes=32 time<1ms TTL=128
Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)
```

### Ping Damien → Lucie (other network 192.168.23.0/24): ❌ FAILURE
```
C:\>ping 192.168.23.10
Request timed out.
Request timed out.
Request timed out.
Request timed out.
Packets: Sent = 4, Received = 0, Lost = 4 (100% loss)
```

### Analysis
- **Damien → Sun works without any configuration**: an L2 switch works "out of the box", with all ports in VLAN 1.
  Damien sees that 192.168.20.11 is in **his** network (same /24), so he asks for Sun's MAC (ARP) and sends directly.
  SW-MARKETING switches by MAC address. No router is needed.
- **Damien → Lucie fails**: 192.168.23.10 is **not** in his network, so Damien must go through his **gateway 192.168.20.1**.
  At this stage **nobody owns 192.168.20.1** (no SVI Vlan20 on the CORE, no `ip routing`).
  Damien's ARP request for the gateway gets no answer, so the packet can't leave. Result: "Request timed out".
- **Conclusion:** switching (L2) is enough inside a network. **Going from one network to another needs routing (L3)**.
  That's the CORE-SWITCH's job.
- Note: `TTL=128` is the default TTL of a Windows-type host. The reply crossed **no router** (TTL not decremented).

## Configuring the switches: three mistakes found and fixed

### Mistake 1: SW-MARKETING Gig0/1 left in VLAN 1 (detected by CDP)
While configuring the CORE, CDP showed:
```
%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on GigabitEthernet1/0/1 (20),
with SW-MARKETING GigabitEthernet0/1 (1).
```
- The two ends of the cable didn't agree: CORE Gig1/0/1 in VLAN 20, SW-MARKETING Gig0/1 still in VLAN 1.
- Consequence: Marketing's traffic (VLAN 20) couldn't leave SW-MARKETING towards the CORE.
- Fix: on SW-MARKETING, `interface GigabitEthernet0/1` / `switchport mode access` / `switchport access vlan 20`.
- Lesson: **CDP detects VLAN mismatches between neighbours**. The two ends of a link are configured separately and must agree.

SW-MARKETING after the fix (correct):
```
1    default      active    Fa0/3 ... Fa0/24, Gig0/2
20   MARKETING    active    Fa0/1, Fa0/2, Gig0/1
```

### Mistake 2: SW-ACCOUNTING, wrong port configured (Gig0/2 instead of Gig0/1)
`show vlan brief` on SW-ACCOUNTING:
```
1    default      active    Fa0/3 ... Fa0/24, Gig0/1
23   ACCOUNTING   active    Fa0/1, Fa0/2, Gig0/2
```
- The cable to the CORE is on **Gig0/1**, but **Gig0/2** (no cable) was put in VLAN 23. Gig0/1 stayed in VLAN 1.
- Consequence: Accounting's traffic (VLAN 23) couldn't reach the CORE.
- Fix: put Gig0/1 in VLAN 23 and park Gig0/2 (VLAN 998 + shutdown).
- Lesson: **always check with `show vlan brief`** after configuring. The cable label (Gig0/1) is what counts.

SW-ACCOUNTING after the fix (correct):
```
23   ACCOUNTING   active    Fa0/1, Fa0/2, Gig0/1
998  PARKING      active    Gig0/2
```

### Mistake 3: CORE Gig1/0/2 left unfinished (detected by CDP, in the other direction)
Once SW-ACCOUNTING was fixed, CDP reported the reverse problem:
```
%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on GigabitEthernet0/1 (23),
with CORE-SWITCH GigabitEthernet1/0/2 (1).
```
- This time the L2 switch was right (VLAN 23) and the **CORE's** Gig1/0/2 was still in VLAN 1. Its configuration was interrupted by the CDP messages and never finished.
- Fix: on the CORE, `interface GigabitEthernet1/0/2` / `switchport mode access` / `switchport access vlan 23`.
- Lesson: CDP's message tells you **which side** is wrong. Read the VLAN number in brackets on each side.

CORE-SWITCH after the fix (correct):
```
20   MARKETING    active    Gig1/0/1
23   ACCOUNTING   active    Gig1/0/2
```

## Test 2: after configuring the switches ✅ ROUTING BETWEEN VLANs WORKS

### CORE-SWITCH: SVIs (end of `show ip interface brief`)
```
Vlan1                  unassigned      YES unset  administratively down down
Vlan20                 192.168.20.1    YES manual up                    up
Vlan23                 192.168.23.1    YES manual up                    up
```
- Vlan20 and Vlan23: IP set by hand (`manual`), interface on (`up`), working protocol (`up`), because an active port (Gig1/0/1, Gig1/0/2) is in each VLAN.
- Vlan1: Cisco's default SVI, unused and off. That's good practice.

### CORE-SWITCH: `show ip route`
```
Gateway of last resort is not set

     192.168.20.0/24 is variably subnetted, 2 subnets, 2 masks
C       192.168.20.0/24 is directly connected, Vlan20
L       192.168.20.1/32 is directly connected, Vlan20
     192.168.23.0/24 is variably subnetted, 2 subnets, 2 masks
C       192.168.23.0/24 is directly connected, Vlan23
L       192.168.23.1/32 is directly connected, Vlan23
```
- **C (connected)**: the networks the CORE is directly attached to through its SVIs. This is what lets it route between VLAN 20 and VLAN 23.
- **L (local)**: the CORE's own address on each network (/32 = exactly one address).
- "variably subnetted, 2 masks": the same block appears with two masks (/24 for the network, /32 for the local address).
- "Gateway of last resort is not set": no default route. There's no Internet access in this topology, which is normal.
- No routing protocol (RIP, OSPF...) is needed: both networks are directly connected to the same device.

### Ping PC-Damien (VLAN 20) → PC-Eddie 192.168.23.11 (VLAN 23): ✅
```
Request timed out.
Reply from 192.168.23.11: bytes=32 time<1ms TTL=127
Reply from 192.168.23.11: bytes=32 time=1ms TTL=127
Reply from 192.168.23.11: bytes=32 time<1ms TTL=127
Packets: Sent = 4, Received = 3, Lost = 1 (25% loss)
```

### Ping PC-Eddie (VLAN 23) → PC-Damien 192.168.20.10 (VLAN 20): ✅
```
Reply from 192.168.20.10: bytes=32 time<1ms TTL=127   (x4)
Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)
```

### Ping PC-Eddie → PC-Lucie 192.168.23.10 (same VLAN 23): ✅
```
Reply from 192.168.23.10: bytes=32 time<1ms TTL=128   (x4)
Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)
```

### Analysis
- **The first "Request timed out"** (Damien → Eddie) is normal: on the first packet, Damien had to learn the gateway's MAC address (ARP), and so did the CORE for Eddie's.
  The first packet was lost while waiting. The following ones go through. Eddie → Damien then gives 0% loss because the ARP tables were already filled.
- **TTL = 127 between VLANs vs TTL = 128 inside one VLAN**: proof that the packet went through **one router**.
  Each router decrements the TTL by 1. Eddie → Lucie (same network) doesn't go through the CORE, so TTL stays 128.
  Eddie → Damien (other network) goes through the CORE (routing), so TTL is 127.
- **Comparison with Test 1**: the same Damien → VLAN 23 ping went from **100% loss** to **success**.
  The difference: the gateways (SVIs Vlan20/Vlan23) and `ip routing` on the CORE.

## Conclusion
- The three switches are configured according to the plan, and each uplink has the same VLAN on both ends.
- **Switching (L2)** handles traffic inside a VLAN. **Routing (L3)** on the multilayer switch handles traffic between VLANs.
- Three configuration mistakes were found and fixed thanks to `show vlan brief` and CDP messages.
- Possible next version: add TP01's port security (port-security, nonegotiate) and park every unused port in VLAN 998.
