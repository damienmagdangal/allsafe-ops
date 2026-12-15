# Network Administration curriculum and question inventory

54 topics with 172 questions. Three practical challenges add 15 questions.
The sequence below includes each prerequisite. Pass the previous assessment before you open the next unit.
Run `python -m scripts.network_inventory` after editing the curriculum.

| Unit | Stage | Topic or practical challenge | Minutes | Questions | Practice ticket |
|---|---|---|---:|---:|---|
| 01 | Easy | Introduction to Computer Networks | 45 | 5 | SR-NET-101 |
| 02 | Easy | Network Topologies | 45 | 3 | — |
| 03 | Easy | OSI and TCP/IP Models | 45 | 3 | — |
| 04 | Easy | Ethernet and Physical Connectivity | 45 | 3 | INC-NET-104 |
| 05 | Easy | MAC Addresses, ARP and Switching | 45 | 3 | — |
| 06 | Easy | IPv4 Addressing | 45 | 3 | — |
| 07 | Easy | Subnetting and CIDR | 45 | 3 | — |
| 08 | Easy | IPv6 Fundamentals | 45 | 3 | — |
| 09 | Easy | TCP, UDP and ICMP | 45 | 3 | — |
| 10 | Easy | Ports and Network Services | 45 | 3 | — |
| 11 | Easy | DHCP Fundamentals | 45 | 3 | INC-NET-111 |
| 12 | Easy | DNS Fundamentals | 45 | 5 | INC-NET-112 |
| 13 | Easy | Routing Fundamentals | 45 | 3 | — |
| 14 | Easy | NAT and Internet Connectivity | 45 | 3 | — |
| 15 | Easy | Linux Network Administration | 45 | 3 | — |
| 16 | Easy | Windows and WSL Networking | 45 | 3 | — |
| 17 | Easy | Network Troubleshooting Fundamentals | 45 | 3 | INC-NET-117 |
| 18 | Easy | Proxmox Network Discovery and Virtual Networking | 100 | 5 | CHG-NET-118 |
| Challenge 1 | Easy | Restore Network Connectivity | 120 | 5 | INC-NET-001 |
| 19 | Medium | Managed and Unmanaged Switches | 65 | 3 | — |
| 20 | Medium | VLAN Fundamentals | 65 | 3 | — |
| 21 | Medium | Access Ports, Trunks and PVIDs | 65 | 3 | — |
| 22 | Medium | Proxmox VLAN-Aware Networking | 90 | 3 | — |
| 23 | Medium | pfSense Administration | 65 | 3 | — |
| 24 | Medium | Inter-VLAN Routing | 65 | 3 | — |
| 25 | Medium | Firewall Fundamentals | 65 | 3 | SR-NET-125 |
| 26 | Medium | pfSense Firewall Administration | 95 | 3 | CHG-NET-126 |
| 27 | Medium | Advanced DHCP and DNS Administration | 65 | 3 | — |
| 28 | Medium | Wireless Networking | 65 | 3 | — |
| 29 | Medium | Wireless VLAN Segmentation | 65 | 3 | — |
| 30 | Medium | VPN Administration | 65 | 3 | — |
| 31 | Medium | Packet Analysis | 65 | 3 | — |
| 32 | Medium | Network Monitoring | 65 | 3 | INC-NET-132 |
| 33 | Medium | Centralized Network Logging | 65 | 3 | — |
| 34 | Medium | Reverse Proxies and TLS | 65 | 3 | — |
| 35 | Medium | Network Storage Services | 65 | 3 | — |
| 36 | Medium | Network Performance Troubleshooting | 65 | 5 | INC-NET-136 |
| Challenge 2 | Medium | Implement Network Segmentation | 210 | 5 | CHG-NET-001 |
| 37 | Hard | Enterprise Network Architecture | 90 | 3 | — |
| 38 | Hard | Spanning Tree Protocol | 90 | 3 | — |
| 39 | Hard | Link Aggregation and NIC Bonding | 90 | 3 | — |
| 40 | Hard | Advanced Routing | 90 | 3 | — |
| 41 | Hard | Dynamic Routing | 90 | 3 | — |
| 42 | Hard | High Availability and Redundancy | 90 | 3 | INC-NET-142 |
| 43 | Hard | Load Balancing | 90 | 3 | — |
| 44 | Hard | Quality of Service and Traffic Management | 90 | 3 | — |
| 45 | Hard | Advanced Linux Networking | 90 | 3 | — |
| 46 | Hard | Container Networking | 90 | 3 | — |
| 47 | Hard | Infrastructure Network Security | 90 | 3 | — |
| 48 | Hard | Enterprise Network Troubleshooting | 90 | 3 | INC-NET-148 |
| 49 | Hard | Cloud Networking Fundamentals | 90 | 3 | — |
| 50 | Hard | Cloud Network Security and Connectivity | 90 | 3 | — |
| 51 | Hard | Hybrid Cloud Networking | 90 | 3 | INC-NET-151 |
| 52 | Hard | Network Automation with Python and Bash | 90 | 3 | INC-NET-152 |
| 53 | Hard | Infrastructure as Code and Configuration Management | 90 | 3 | — |
| 54 | Hard | Network Observability and Automated Operations | 90 | 5 | CHG-NET-154 |
| Challenge 3 | Hard | Enterprise Network Deployment | 360 | 5 | PRJ-NET-001 |

## Topic 1 · Introduction to Computer Networks

Understanding networks · [Official reference](https://www.rfc-editor.org/rfc/rfc1122.html)

Classify a connection by scope · Trace a client request to its server

1. **choice** · Which device requests the upload?
2. **exact** · Which Linux interface carries the sample request?
3. **match** · Match each network to its scope.
4. **choice** · Which technology creates a private logical path across another network?
5. **multi** · Which devices relay the example request between endpoints? Select all that apply.

## Topic 2 · Network Topologies

Understanding networks · [Official reference](https://www.cisco.com/site/us/en/learn/topics/networking/what-is-network-topology.html)

Distinguish four network shapes · Identify a single point of failure

1. **text** · Which device is the shared failure point?
2. **choice** · What shape describes the port list?
3. **match** · Match each design to its connection pattern.

## Topic 3 · OSI and TCP/IP Models

Understanding networks · [Official reference](https://www.rfc-editor.org/rfc/rfc1122.html)

Map OSI functions to TCP/IP · Locate a failure from protocol evidence

1. **number** · Which OSI layer number routes IP packets?
2. **order** · Order the units during outbound encapsulation.
3. **choice** · Where should support investigate the example first?

## Topic 4 · Ethernet and Physical Connectivity

Understanding networks · [Official reference](https://www.ieee802.org/3/)

Read Ethernet speed and duplex · Separate a cable fault from a service fault

1. **number** · What was the initial negotiated speed in Mb/s?
2. **text** · Which duplex mode did the NIC negotiate?
3. **choice** · Which item did the successful substitution isolate?

## Topic 5 · MAC Addresses, ARP and Switching

Understanding networks · [Official reference](https://www.rfc-editor.org/rfc/rfc826.html)

Read an ARP entry · Predict switch forwarding

1. **number** · Which port receives the known unicast to Jellyfin?
2. **text** · What protocol resolves the local IPv4 address?
3. **choice** · Which frame field populates the switch table?

## Topic 6 · IPv4 Addressing

Understanding networks · [Official reference](https://www.rfc-editor.org/rfc/rfc1918.html)

Classify IPv4 address ranges · Check gateway reachability

1. **cidr** · Which network contains the planned /24 lease?
2. **ip** · Which IPv4 gateway does the plan specify?
3. **choice** · What kind of address did eth0 receive?

## Topic 7 · Subnetting and CIDR

Addressing and protocols · [Official reference](https://www.rfc-editor.org/rfc/rfc4632.html)

Calculate subnet boundaries · Size a subnet for 50 hosts

1. **cidr** · What is the network prefix for the example host?
2. **ip** · What is the broadcast address of this subnet?
3. **number** · How many ordinary LAN hosts fit in this /26?

## Topic 8 · IPv6 Fundamentals

Addressing and protocols · [Official reference](https://www.rfc-editor.org/rfc/rfc4291.html)

Compress an IPv6 address · Separate link-local and global scope

1. **ip** · Enter the example client IPv6 address without its prefix.
2. **ip** · Which IPv6 address is the next hop?
3. **text** · Which protocol carries Neighbor Discovery messages?

## Topic 9 · TCP, UDP and ICMP

Addressing and protocols · [Official reference](https://www.rfc-editor.org/rfc/rfc9293.html)

Order the TCP handshake · Select a protocol for each diagnostic

1. **order** · Order the TCP handshake.
2. **number** · Which acknowledgment number completes the sample?
3. **match** · Match service behavior to protocol.

## Topic 10 · Ports and Network Services

Addressing and protocols · [Official reference](https://man7.org/linux/man-pages/man8/ss.8.html)

Interpret a listening socket · Check a service dependency

1. **number** · Which TCP port is listening in the sample?
2. **ip** · Which IPv4 bind address limits access to the server?
3. **choice** · Which command lists listening TCP sockets numerically?

## Topic 11 · DHCP Fundamentals

Addressing and protocols · [Official reference](https://www.rfc-editor.org/rfc/rfc2131.html)

Trace lease negotiation · Detect pool exhaustion

1. **order** · Order the initial DHCP exchange.
2. **number** · How many leases remain available before the change?
3. **choice** · Which response is missing immediately after Discover?

## Topic 12 · DNS Fundamentals

Addressing and protocols · [Official reference](https://www.rfc-editor.org/rfc/rfc1035.html)

Match DNS record types · Diagnose a cached answer

1. **match** · Match DNS record types.
2. **ip** · Which IPv4 address is currently authoritative?
3. **number** · How many seconds remain on the sample cached record?
4. **text** · Which record supports reverse lookup?
5. **choice** · Which device answers the client from cache?

## Topic 13 · Routing Fundamentals

Practical network operations · [Official reference](https://man7.org/linux/man-pages/man8/ip-route.8.html)

Read a routing table · Predict a next hop

1. **ip** · Which next hop serves the backup prefix?
2. **cidr** · Which prefix represents the IPv4 default?
3. **choice** · What does the local client use for 10.10.10.9?

## Topic 14 · NAT and Internet Connectivity

Practical network operations · [Official reference](https://www.rfc-editor.org/rfc/rfc3022.html)

Trace address translation · Identify upstream NAT

1. **ip** · Which source address reaches the site?
2. **number** · What external source port identifies this flow?
3. **text** · Which translation changes a destination address?

## Topic 15 · Linux Network Administration

Practical network operations · [Official reference](https://netplan.readthedocs.io/en/stable/netplan-yaml/)

Identify the active Linux network manager · Locate persistent settings

1. **exact** · Which profile controls ens18 in the example?
2. **text** · What IPv4 method requests a lease here?
3. **choice** · Which Ubuntu directory typically stores persistent Netplan YAML?

## Topic 16 · Windows and WSL Networking

Practical network operations · [Official reference](https://learn.microsoft.com/en-us/windows/wsl/networking)

Compare Windows and WSL2 routes · Verify local HTTP access

1. **ip** · Which gateway does the WSL guest use here?
2. **text** · Which PowerShell cmdlet displays the host IP configuration?
3. **number** · Which local port returned HTTP 200?

## Topic 17 · Network Troubleshooting Fundamentals

Practical network operations · [Official reference](https://man7.org/linux/man-pages/man8/tracepath.8.html)

Separate routing and DNS faults · Verify a repair end to end

1. **ip** · Which sample resolver returns the correct record?
2. **choice** · What should you check first after the successful address test?
3. **exact** · Which command shows active TCP sockets numerically?

## Topic 18 · Proxmox Network Discovery and Virtual Networking

Practical network operations · [Official reference](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#sysadmin_network_configuration)

Trace NICs through Linux bridges · Verify an isolated VM or LXC pair

1. **text** · Which bridge connects net1 in the sample?
2. **text** · Which pfSense NIC matches MAC suffix 02?
3. **ip** · Which gateway does the sample home client use?
4. **choice** · Which client has a recorded forwarded state?
5. **exact** · Which command reads VM 100 hardware settings?

## INC-NET-001 · Restore Network Connectivity

Practical challenge · [Official reference](https://man7.org/linux/man-pages/man8/ip-route.8.html)

Map the isolated network · Correct the gateway and DNS · Record an incident timeline

1. **ip** · Which approved default gateway replaces .254?
2. **ip** · Which nameserver should replace .99?
3. **cidr** · What network contains the records server?
4. **multi** · Which tests verify the final named service and its address? Select all that apply.
5. **number** · Which HTTP status confirms success in the terminal?

## Topic 19 · Managed and Unmanaged Switches

Switching and segmentation · [Official reference](https://www.tp-link.com/ph/support/download/tl-sg105e/)

Count required switch ports · Choose a switch by management capability

1. **number** · How many ports remain unused in the example?
2. **choice** · Which device can route between VLANs itself?
3. **text** · Which field classifies incoming untagged frames on this model?

## Topic 20 · VLAN Fundamentals

Switching and segmentation · [Official reference](https://www.ieee802.org/1/pages/802.1Q.html)

Assign VLAN IDs by trust · Predict broadcast reach

1. **number** · Which proposed ID separates Guest traffic?
2. **cidr** · What is the Servers prefix?
3. **choice** · Which traffic stays inside one VLAN by default?

## Topic 21 · Access Ports, Trunks and PVIDs

Switching and segmentation · [Official reference](https://www.tp-link.com/ph/support/download/tl-sg105e/)

Classify untagged input · Configure access and trunk membership

1. **number** · Which PVID fixes port 2?
2. **number** · Which sample port carries two tagged VLANs?
3. **choice** · How should VLAN 20 leave corrected port 2?

## Topic 22 · Proxmox VLAN-Aware Networking

Switching and segmentation · [Official reference](https://pve.proxmox.com/pve-docs/pve-admin-guide.html#sysadmin_network_configuration)

Enable VLAN filtering on a test bridge · Prove isolation by changing one guest tag

1. **number** · How many replies arrive after B moves to 20?
2. **exact** · Which Proxmox utility reads the container configuration?
3. **choice** · What stays fixed to isolate the effect of membership?

## Topic 23 · pfSense Administration

Switching and segmentation · [Official reference](https://docs.netgate.com/pfsense/en/latest/backup/index.html)

Map virtual interfaces by MAC · Prepare a tested recovery plan

1. **text** · Which optional interface has MAC suffix 03?
2. **choice** · What should contain the recovery rehearsal?
3. **exact** · Which command displays numeric routes at the pfSense shell?

## Topic 24 · Inter-VLAN Routing

Switching and segmentation · [Official reference](https://docs.netgate.com/pfsense/en/latest/vlan/index.html)

Assign two VLAN gateways · Verify separate DHCP scopes and routing

1. **ip** · Which gateway receives the Trusted client’s off-link request?
2. **number** · Which tag carries the forwarded frame toward the server?
3. **choice** · Which lease fits the Servers scope?

## Topic 25 · Firewall Fundamentals

Network security and services · [Official reference](https://docs.netgate.com/pfsense/en/latest/firewall/fundamentals.html)

Evaluate rules in order · Distinguish replies from new sessions

1. **number** · Which rule matches a fresh Trusted HTTPS connection?
2. **choice** · What happens to TCP 22 with this order?
3. **text** · What tracks the permitted reply?

## Topic 26 · pfSense Firewall Administration

Network security and services · [Official reference](https://docs.netgate.com/pfsense/en/latest/firewall/index.html)

Create an alias and narrow pass · Verify one pass and one logged block

1. **exact** · Which alias names the approved destination?
2. **number** · Which destination TCP port does CHG-FILES approve?
3. **multi** · Which items support a firewall block diagnosis? Select all that apply.

## Topic 27 · Advanced DHCP and DNS Administration

Network security and services · [Official reference](https://docs.netgate.com/pfsense/en/latest/services/dns/index.html)

Distinguish DHCP relay from DNS forwarding · Validate a split DNS answer

1. **cidr** · Which subnet should the relay select?
2. **ip** · Which address should internal clients receive for files.home.arpa?
3. **text** · What external DNS status appears?

## Topic 28 · Wireless Networking

Network security and services · [Official reference](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netsh-wlan)

Compare channel utilization and signal · Choose an access point location

1. **choice** · Which position has lower retries?
2. **number** · What is the busy percentage at B?
3. **text** · Which Wi-Fi 6 extension adds 6 GHz?

## Topic 29 · Wireless VLAN Segmentation

Network security and services · [Official reference](https://docs.netgate.com/pfsense/en/latest/vlan/index.html)

Map SSIDs to VLAN IDs · Test a guest denial against logs

1. **number** · Which VLAN carries IoT in the three-zone example?
2. **ip** · Which IPv4 address did the Guest client obtain?
3. **exact** · Which rule logged the sample denial?

## Topic 30 · VPN Administration

Network security and services · [Official reference](https://www.wireguard.com/quickstart/)

Select remote or site tunnels · Predict split tunnel routes

1. **cidr** · Which network enters this tunnel?
2. **ip** · Which gateway carries unrelated browsing?
3. **choice** · Which deployment connects two offices?

## Topic 31 · Packet Analysis

Monitoring and service delivery · [Official reference](https://www.wireshark.org/docs/wsug_html_chunked/)

Read packet headers · Distinguish a capture filter from a display filter

1. **number** · Which destination port carries the sample DNS request?
2. **number** · Which transaction ID repeats?
3. **choice** · What does the trace establish?

## Topic 32 · Network Monitoring

Monitoring and service delivery · [Official reference](https://prometheus.io/docs/prometheus/latest/querying/functions/)

Convert counters to throughput · Separate availability from performance

1. **number** · How many decimal Mb/s entered during the sample?
2. **text** · Which SNMPv3 security level adds privacy to authentication?
3. **choice** · What does up equal to zero indicate?

## Topic 33 · Centralized Network Logging

Monitoring and service delivery · [Official reference](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

Normalize timestamps · Correlate firewall and service events

1. **number** · How many seconds separate the pass and proxy error?
2. **number** · What HTTP status appears in request 71?
3. **text** · Which protocol synchronizes the clocks?

## Topic 34 · Reverse Proxies and TLS

Monitoring and service delivery · [Official reference](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

Separate TLS validation from backend health · Trace a reverse proxy request

1. **number** · Which upstream port should the proxy use?
2. **choice** · Which layer succeeded before 502?
3. **text** · Which internal hostname did the client request?

## Topic 35 · Network Storage Services

Monitoring and service delivery · [Official reference](https://man7.org/linux/man-pages/man5/exports.5.html)

Distinguish file and block storage · Separate connectivity and permissions

1. **exact** · Which export option explains the failed write?
2. **choice** · Which protocol presents block storage?
3. **number** · Which TCP port is established in the sample?

## Topic 36 · Network Performance Troubleshooting

Monitoring and service delivery · [Official reference](https://software.es.net/iperf/invoking.html)

Calculate throughput utilization · Identify a path MTU constraint

1. **number** · What is the maximum IPv4 TCP payload in bytes with the stated headers?
2. **number** · What percentage of the slowest link did the transfer use?
3. **text** · Which term means variation in delay?
4. **number** · By how many milliseconds did loaded RTT increase?
5. **choice** · Which link limits raw capacity?

## CHG-NET-001 · Implement Network Segmentation

Practical challenge · [Official reference](https://docs.netgate.com/pfsense/en/latest/vlan/index.html)

Plan six nonoverlapping subnets · Deploy access and trunk policies · Document positive and negative tests

1. **cidr** · Which proposed network belongs to Security Lab?
2. **ip** · What gateway serves Guest clients?
3. **multi** · Which new sessions should the supplied policy block? Select all that apply.
4. **number** · Which PVID should classify an untagged IoT device?
5. **order** · Order the change controls.

## Topic 37 · Enterprise Network Architecture

Enterprise network infrastructure · [Official reference](https://www.cisco.com/c/en/us/solutions/enterprise/design-zone-campus/index.html)

Place access, distribution and core functions · Calculate spare uplink capacity

1. **number** · What is peak demand in decimal Mb/s?
2. **number** · How many Mb/s remain before overhead?
3. **choice** · Which pair does the collapsed core combine?

## Topic 38 · Spanning Tree Protocol

Enterprise network infrastructure · [Official reference](https://www.ieee802.org/1/pages/802.1Q.html)

Elect a root bridge · Predict alternate-port recovery

1. **text** · Which bridge becomes root initially?
2. **number** · What is SW3’s new root cost after direct link loss?
3. **text** · Which RSTP role waits on SW3 toward SW2 initially?

## Topic 39 · Link Aggregation and NIC Bonding

Enterprise network infrastructure · [Official reference](https://docs.kernel.org/networking/bonding.html)

Compare active-backup and LACP · Verify member failover

1. **exact** · Which member is active after failure?
2. **number** · How many active links forward in active-backup mode?
3. **text** · Which protocol negotiates an 802.3ad group?

## Topic 40 · Advanced Routing

Enterprise network infrastructure · [Official reference](https://man7.org/linux/man-pages/man8/ip-rule.8.html)

Choose routes by prefix and metric · Identify asymmetric forwarding

1. **ip** · Which gateway wins the original lookup?
2. **number** · What metric wins for 10.60.2.7?
3. **text** · What term describes different forward and return paths?

## Topic 41 · Dynamic Routing

Enterprise network infrastructure · [Official reference](https://docs.frrouting.org/en/latest/ospfd.html)

Interpret an OSPF adjacency · Distinguish OSPF and BGP advertisements

1. **number** · Which area must B use to match A?
2. **text** · What neighbor state confirms synchronization here?
3. **ip** · Which next hop did OSPF install?

## Topic 42 · High Availability and Redundancy

Enterprise network infrastructure · [Official reference](https://docs.netgate.com/pfsense/en/latest/highavailability/index.html)

Identify a virtual gateway · Assess failover and state continuity

1. **ip** · Which address stays configured on clients?
2. **number** · How many seconds elapsed between failure and recovery?
3. **text** · Which mechanism replicates pfSense states?

## Topic 43 · Load Balancing

Advanced infrastructure operations · [Official reference](https://docs.haproxy.org/2.8/configuration.html)

Compare Layer 4 and Layer 7 decisions · Drain an unhealthy backend

1. **number** · How many consecutive failures remove A?
2. **ip** · Which backend remains eligible?
3. **choice** · Which layer can select by HTTP path?

## Topic 44 · Quality of Service and Traffic Management

Advanced infrastructure operations · [Official reference](https://man7.org/linux/man-pages/man8/tc.8.html)

Calculate a shaping rate · Measure loaded delay

1. **number** · What target rate in Mb/s follows the sample policy?
2. **number** · How many milliseconds of loaded delay did shaping remove?
3. **text** · What term describes excessive persistent queue delay?

## Topic 45 · Advanced Linux Networking

Advanced infrastructure operations · [Official reference](https://man7.org/linux/man-pages/man8/ip-netns.8.html)

Design an isolated namespace path · Inspect policy routing and connection tracking

1. **text** · Which virtual device pair joins network contexts?
2. **choice** · Which namespace contains the inspected nftables rules?
3. **cidr** · Which prefix contains both peers?

## Topic 46 · Container Networking

Advanced infrastructure operations · [Official reference](https://kubernetes.io/docs/concepts/services-networking/network-policies/)

Compare container network modes · Identify a missing policy permission

1. **number** · Which database TCP port needs approval?
2. **exact** · Which selector currently admits traffic?
3. **choice** · Which Docker mode shares the Linux host network namespace?

## Topic 47 · Infrastructure Network Security

Advanced infrastructure operations · [Official reference](https://www.ieee802.org/1/pages/802.1x.html)

Limit management reachability · Audit device admission controls

1. **ip** · Which source may reach the routed management service?
2. **match** · Match the admission roles.
3. **multi** · Which administrative protocols protect data in transit? Select all that apply.

## Topic 48 · Enterprise Network Troubleshooting

Advanced infrastructure operations · [Official reference](https://man7.org/linux/man-pages/man8/ip-link.8.html)

Correlate route changes with loss · Test a root cause hypothesis

1. **text** · Which path coincides with loss?
2. **number** · How many additional CRC errors occurred?
3. **choice** · Which result most strongly supports a cable fault?

## Topic 49 · Cloud Networking Fundamentals

Cloud and network automation · [Official reference](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)

Separate private and public routing · Trace outbound-only connectivity

1. **cidr** · Which subnet contains the private application?
2. **text** · Which AWS resource connects the public subnet route to the Internet?
3. **choice** · Which resource handles the private example’s outbound translation?

## Topic 50 · Cloud Network Security and Connectivity

Cloud and network automation · [Official reference](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)

Match security controls to their scope · Validate private endpoint resolution

1. **ip** · Which IP proves the client obtained the intended private answer?
2. **choice** · Which control needs explicit stateless return rules?
3. **number** · Which destination port does the sample test?

## Topic 51 · Hybrid Cloud Networking

Cloud and network automation · [Official reference](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html)

Check prefix overlap and propagation · Validate conditional DNS forwarding

1. **cidr** · Which prefix is missing from the cloud return path?
2. **ip** · Which resolver handles the private zone?
3. **choice** · Which address plan supports unambiguous routing here?

## Topic 52 · Network Automation with Python and Bash

Cloud and network automation · [Official reference](https://docs.python.org/3/library/ipaddress.html)

Parse an inventory safely · Return structured health results and an exit status

1. **number** · Which status does the original mismatched sample return?
2. **number** · Which status indicates a missing required key?
3. **exact** · Which Bash expression reads the most recent exit status?

## Topic 53 · Infrastructure as Code and Configuration Management

Cloud and network automation · [Official reference](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)

Read a declarative change plan · Test idempotency and rollback

1. **number** · Which protected ID disappears in the proposal?
2. **number** · Which ID appears in observed state but not approved state?
3. **text** · Which property gives zero changes on a second converged run?

## Topic 54 · Network Observability and Automated Operations

Cloud and network automation · [Official reference](https://prometheus.io/docs/alerting/latest/alertmanager/)

Correlate telemetry and deduplicate alerts · Separate incident creation from remediation approval

1. **number** · How many distinct incidents should this sample create?
2. **exact** · Which fingerprint should update an existing incident?
3. **choice** · Which step can authorize remediation?
4. **multi** · Which inputs support diagnosis? Select all that apply.
5. **order** · Order the response process.

## PRJ-NET-001 · Enterprise Network Deployment

Practical challenge · [Official reference](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Route_Tables.html)

Design a segmented hybrid network · Recover the branch service · Submit an RCA and change record

1. **cidr** · Which prefix must C17 restore for the whole office?
2. **ip** · Which gateway restores return traffic?
3. **choice** · Which supplied observation best explains the outage?
4. **number** · How many minutes passed from C17 to confirmed recovery?
5. **multi** · Which records must the team submit for review? Select all that apply.
