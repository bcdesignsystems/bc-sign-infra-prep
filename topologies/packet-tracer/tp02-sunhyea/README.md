# TP02: Inter-VLAN routing with a multilayer switch

![TP02 topology in Cisco Packet Tracer](Images/Capture.png)

Cisco Packet Tracer lab: two departments (**Marketing** and **Accounting**) on separate VLANs and switches.
A **multilayer switch (CORE-SWITCH)** routes between them through SVIs.

**Status:** ✅ v1.0.0, working and tested (routing between VLAN 20 and VLAN 23 verified).

---

## Topology

```
 PC-Damien            PC-Sun                     PC-Lucie            PC-Eddie
 192.168.20.10        192.168.20.11              192.168.23.10       192.168.23.11
      Fa0/1              Fa0/2                        Fa0/1              Fa0/2
         \               /                               \               /
        SW-MARKETING (2960-24TT)                       SW-ACCOUNTING (2960-24TT)
               Gi0/1   (access VLAN 20)                       Gi0/1   (access VLAN 23)
                  \                                            /
                Gi1/0/1 ─────── CORE-SWITCH (3650-24PS) ─────── Gi1/0/2
                                SVI Vlan20 = 192.168.20.1
                                SVI Vlan23 = 192.168.23.1
                                ip routing
```

Star topology. Each department has its own L2 switch. The links to the core are **access** ports, because each L2 switch carries a single VLAN.

## Files

| File                      | Description |
|---------------------------------------------------------------------------------------------------------------------------------
| `TP02_v1.0.0.pkt`         | The Packet Tracer topology, fully configured 
| `TP02-plan_v1.0.0.md`     | Addressing plan: workstations, switch ports, VLANs, packet path, design notes 
| `TP02-synthese_v1.0.0.md` | Test log and synthesis: tests before and after configuration, mistakes found and fixed, analysis 
| `README.md`               | This file 

## Requirements

- **Cisco Packet Tracer 8.2 or newer** (built and tested with 9.0.1)

## Addressing plan

### VLANs
| VLAN | Name        | Network                     | Gateway (SVI on CORE-SWITCH) |
|----------------------------------------------------------------------------------
| 20   | MARKETING   | 192.168.20.0/24             | 192.168.20.1 
| 23   | ACCOUNTING  | 192.168.23.0/24             | 192.168.23.1 
| 998  | PARKING     | (unused ports)              | none 
| 999  | NATIVE-NULL | reserved for future trunks  | none 

### Workstations
| Device                      | User    | Connected to        | VLAN | IPv4 Address  | Gateway 
|---------------------------------------------------------------------------------------------------
| PC-Damien (PC-01-MARKETING) | Damien | SW-MARKETING Fa0/1  | 20    | 192.168.20.10 | 192.168.20.1 
| PC-Sun (PC-02-MARKETING)    | Sun    | SW-MARKETING Fa0/2  | 20    | 192.168.20.11 | 192.168.20.1 
| PC-Lucie (PC-01-ACCOUNTING) | Lucie  | SW-ACCOUNTING Fa0/1 | 23    | 192.168.23.10 | 192.168.23.1 
| PC-Eddie (PC-02-ACCOUNTING) | Eddie  | SW-ACCOUNTING Fa0/2 | 23    | 192.168.23.11 | 192.168.23.1 

### Switches
| Device        | Model     | Role             | Key configuration 
|------------------------------------------------------------------------------------------------------------------------------------------
| SW-MARKETING  | 2960-24TT | L2 access switch | Fa0/1-2 access VLAN 20 + PortFast + BPDU Guard. Gi0/1 access VLAN 20 to the core |
| SW-ACCOUNTING | 2960-24TT | L2 access switch | Fa0/1-2 access VLAN 23 + PortFast + BPDU Guard. Gi0/1 access VLAN 23 to the core. Gi0/2 parked (VLAN 998, shutdown) |
| CORE-SWITCH   | 3650-24PS | L3 core switch   | `ip routing`. Gi1/0/1 access VLAN 20, Gi1/0/2 access VLAN 23. SVIs Vlan20 / Vlan23 as gateways |

## How to test

1. Open `TP02_v1.0.0.pkt` in Packet Tracer and wait until every link indicator is green (or use **Fast Forward Time**).
2. On **PC-Damien → Desktop → Command Prompt**:

| Command              | Tests                                        | Expected
|--------------------------------------------------------------------------------------------
| `ping 192.168.20.11` | Same VLAN (switching only)                   | Replies, **TTL=128** 
| `ping 192.168.20.1`  | Own gateway (SVI Vlan20)                     | Replies 
| `ping 192.168.23.10` | Other VLAN (**routing** through CORE-SWITCH) | Replies, **TTL=127** 

The first ping to another VLAN may show one `Request timed out`, while ARP resolves the MAC addresses. That's normal.

3. On **CORE-SWITCH → CLI**:
   - `show ip interface brief`: Vlan20 and Vlan23 should be **up / up**
   - `show ip route`: two connected routes, `C 192.168.20.0/24` (Vlan20) and `C 192.168.23.0/24` (Vlan23)
   - `show vlan brief`: Gi1/0/1 in VLAN 20, Gi1/0/2 in VLAN 23

## Results

| Test                                         | Before configuration       | After configuration 
|-------------------------------------------------------------------------------------------
| PC-Damien → PC-Sun (same VLAN)               | ✅ TTL=128                | ✅ TTL=128 
| PC-Damien → PC-Lucie / PC-Eddie (other VLAN) | ❌ 100% loss (no gateway) | ✅ TTL=127 

**TTL 127 instead of 128** proves the packet crossed exactly one router: the CORE-SWITCH.
See `TP02-synthese_v1.0.0.md` for the full outputs and analysis.

## Key concepts

- **Switching (L2):** inside a VLAN, switches forward frames using MAC addresses. No router is needed.
- **Routing (L3):** between VLANs, hosts send traffic to their **gateway**. The multilayer switch routes it through its **SVIs** (one virtual interface per VLAN) once `ip routing` is enabled.
- **IPs stay the same end to end. MAC addresses change at each routing hop.**
- **CDP** (Cisco Discovery Protocol) detects VLAN mismatches between the two ends of a link. It helped find the configuration mistakes documented in the synthesis.

## Notes

- VLAN 22, which appears on the original Figma board, isn't used: **VLAN 23 = ACCOUNTING** (confirmed by the tutor).
- In Packet Tracer, the **3650** has no power supply by default. Add an **AC-POWER-SUPPLY** in its Physical tab.
- Possible next version: add TP01's port security (`port-security`, `nonegotiate`) and park every unused port in VLAN 998.

## Changelog

- **v1.0.0**: First version. Topology built, VLANs 20 and 23, inter-VLAN routing on CORE-SWITCH, tests documented.
