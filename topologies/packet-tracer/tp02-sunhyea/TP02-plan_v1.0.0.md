# TP02: addressing plan (Topologie 2), v1.0.0

Packet Tracer file: `TP02_v1.0.0.pkt`. Test results: see `TP02-synthese_v1.0.0.md`.

## Diagram
```
 PC-01-MARKETING (Damien)  PC-02-MARKETING (Sun)    PC-01-ACCOUNTING (Lucie)  PC-02-ACCOUNTING (Eddie)
   192.168.20.10            192.168.20.11             192.168.23.10            192.168.23.11
        Fa0/1                    Fa0/2                     Fa0/1                    Fa0/2
          \                      /                           \                      /
           SW-MARKETING (2960-24TT)                          SW-ACCOUNTING (2960-24TT)
                 Gi0/1                                             Gi0/1
                   |  (access VLAN 20)                               |  (access VLAN 23)
                 Gi1/0/1 ---------- CORE-SWITCH (3650, L3) ------- Gi1/0/2
                                  SVI Vlan20 = 192.168.20.1
                                  SVI Vlan23 = 192.168.23.1
                                  ip routing
```
4 users: Damien and Sun (Marketing), Lucie and Eddie (Accounting).

## Path of a packet
- **Damien → Sun (same VLAN 20):** Damien sees that .20.11 is in his network, so he asks for Sun's MAC (ARP) and sends directly.
  SW-MARKETING switches by MAC (Fa0/1 → Fa0/2). The core switch is **never** involved.
- **Damien → Lucie (VLAN 20 → VLAN 23):** .23.10 isn't in his network, so he sends to his **gateway** 192.168.20.1.
  1. Frame: src MAC = Damien, dst MAC = SVI Vlan20 of the CORE. SW-MARKETING: Fa0/1 → Gi0/1.
  2. CORE: receives on Gi1/0/1 (VLAN 20). Routing table: 192.168.23.0/24 is directly connected via Vlan23.
  3. CORE asks for Lucie's MAC (ARP) and builds a **new frame**: src MAC = SVI Vlan23, dst MAC = Lucie. Out through Gi1/0/2.
  4. SW-ACCOUNTING: Gi0/1 → Fa0/1 → Lucie.
  - **Key rule:** the **IPs** (src .20.10, dst .23.10) **stay the same** end to end. The **MACs change** at each routing hop.

## Workstations
| Hostname         | User   | Switch port         | VLAN | IPv4 / mask       | Gateway      | MAC (in the tutor's file) |
|------------------------------------------------------------------------------------------------------------ ----------
| PC-01-MARKETING  | Damien | SW-MARKETING Fa0/1  | 20   | 192.168.20.10 /24 | 192.168.20.1 | 00D0.9783.6A91 
| PC-02-MARKETING  | Sun    | SW-MARKETING Fa0/2  | 20   | 192.168.20.11 /24 | 192.168.20.1 | 00D0.BA16.E6CC 
| PC-01-ACCOUNTING | Lucie  | SW-ACCOUNTING Fa0/1 | 23   | 192.168.23.10 /24 | 192.168.23.1 | 00D0.BCEC.944C 
| PC-02-ACCOUNTING | Eddie  | SW-ACCOUNTING Fa0/2 | 23   | 192.168.23.11 /24 | 192.168.23.1 | 0001.C720.72DD 

MAC addresses are assigned by Packet Tracer, so the ones in the built file are different. That's normal.

## Switches
| Name          | Model             | Port    | Connected to        | Mode                          | VLAN |
|------------------------------------------------------------------------------------------------------------
| SW-MARKETING  | 2960-24TT         | Fa0/1   | PC-01-MARKETING     | access + portfast + bpduguard | 20 
| SW-MARKETING  | 2960-24TT         | Fa0/2   | PC-02-MARKETING     | access + portfast + bpduguard | 20 
| SW-MARKETING  | 2960-24TT         | Gi0/1   | CORE Gi1/0/1        | access                        | 20 
| SW-ACCOUNTING | 2960-24TT         | Fa0/1   | PC-01-ACCOUNTING    | access + portfast + bpduguard | 23 
| SW-ACCOUNTING | 2960-24TT         | Fa0/2   | PC-02-ACCOUNTING    | access + portfast + bpduguard | 23 
| SW-ACCOUNTING | 2960-24TT         | Gi0/1   | CORE Gi1/0/2        | access                        | 23 
| SW-ACCOUNTING | 2960-24TT         | Gi0/2   | (no cable)          | parked + shutdown             | 998 
| CORE-SWITCH   | 3650 (multilayer) | Gi1/0/1 | SW-MARKETING Gi0/1  | access                        | 20 
| CORE-SWITCH   | 3650 (multilayer) | Gi1/0/2 | SW-ACCOUNTING Gi0/1 | access                        | 23 

## VLANs
| VLAN | Name                             | Network          | Gateway (SVI on CORE) |
|-------------------------------------------------------------------------------------
| 20   | MARKETING                        | 192.168.20.0 /24 | 192.168.20.1 
| 23   | ACCOUNTING                       | 192.168.23.0 /24 | 192.168.23.1 
| 998  | PARKING                          | none             | none 
| 999  | NATIVE-NULL                      | none             | none 

## Decisions
- **VLAN 23 = ACCOUNTING.** Tutor's answer (2026-12-15, by phone): VLAN 22 on the Figma cards is just an example and doesn't exist.
- Hostnames used: `SW-MARKETING`, `SW-ACCOUNTING`, `CORE-SWITCH`.

## Notes on the Figma board
1. **VLAN 22 vs 23** (resolved, see Decisions): the VLAN cards create `vlan 22 name ACCOUNTING`, but every port, SVI and IP uses **23**.
2. The SW-ACCOUNTING port cards show "Vlan 20" in their status fields (copied from the Marketing cards). The commands say 23.
3. SW-ACCOUNTING creates VLAN 20 MARKETING, which isn't needed on that switch.
4. Eddie's card says "FastEthernet 0/1", but his MAC is learned on **Fa0/2** (MAC table) and Fa0/2's description is PC-02-ACCOUNTING. Eddie = **Fa0/2**.
5. The switch hostnames aren't given in the commands (resolved, see Decisions).
6. TP01's security (port-security, nonegotiate, parking + shutdown) isn't in TP02's cards. Possible improvement for a next version.

## Notes
- The links to the CORE are **access**, not trunks: each L2 switch carries only **one** VLAN, so a trunk isn't needed.
  Trunks (and native VLAN 999) will be needed once a switch carries several VLANs (Topologie 3?).
- Packet Tracer: the **3650** comes **without a power supply**. In the Physical tab, drag **AC-POWER-SUPPLY** into the empty slot (there's no power button: the switch starts once the supply is in). Otherwise every port stays red.
- Test order: PC-01-MKT → PC-02-MKT (same VLAN, switching by MAC) → 192.168.20.1 (gateway) → 192.168.23.1 → PC-01-ACC (routing between VLANs).
