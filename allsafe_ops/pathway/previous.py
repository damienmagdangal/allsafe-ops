"""Original homelab course. Keep topic and question numbers stable for saved work."""

import re


def question(prompt, accepted, explanation, hint, choices=()):
    return {
        "prompt": prompt,
        "choices": choices,
        "accepted": accepted,
        "explanation": explanation,
        "hint": hint,
    }


# Each node gives the incoming link, device icon, name and interface details.
BRIDGE = ("", "layers", "Proxmox · vmbr9", "Internal only · no physical NIC")
FIREWALL = (
    "",
    "shield",
    "pfSense · vtnet2",
    "LAB10 · 10.77.10.1/24 | LAB20 · 10.77.20.1/24",
)
TAGGED = ("Tagged · 10 + 20", "layers", "Proxmox · vmbr9", "VLAN-aware · no host IP")
SWITCH = ("enp2s0 · tagged 10 + 20", "network", "Lab switch · port 1", "802.1Q trunk")
WIRED = [
    ("Port 2 · untagged", "terminal", "Laptop · first test", "PVID 10"),
    ("Port 3 · untagged", "terminal", "Laptop · second test", "PVID 20"),
]
WIFI = [
    ("Lab-Staff", "activity", "Staff device", "VLAN 10"),
    ("Lab-Guest", "activity", "Guest device", "VLAN 20"),
]
WIRED_TEXT = (
    "pfSense uses vtnet2 for LAB10 and LAB20. Tagged frames cross vmbr9 and the spare NIC enp2s0 to switch port 1. "
    "Move one untagged laptop between port 2 (VLAN 10) and port 3 (VLAN 20)."
)
RULES = """LAB10 · inbound · first match
1 PASS TCP  LAB10 net → 10.77.20.10:8000
2 BLOCK LOG LAB10 net → any

LAB20 · inbound
1 BLOCK LOG LAB20 net → any

Both labs · DHCP server enabled
No other user rules or existing states."""
TEST = (
    "On A, run `curl --max-time 5 http://10.77.20.10:8000/` and expect HTTP content. "
    "On B, run `curl --max-time 5 http://10.77.10.10:8000/`. Expect a timeout and a matching LAB20 block log."
)

TOPICS = [
    {
        "title": "Discover the current network",
        "lesson": (
            "A physical NIC connects the Lenovo M70q to a cable. A Linux bridge connects ports like a switch. "
            "A pfSense interface connects to a bridge through a virtual NIC. Match MAC addresses to trace each connection. "
            "A running VM does not prove that it routes home traffic. Check the client’s next hop and the pfSense states."
        ),
        "path": [
            ("", "network", "Huawei · home Wi-Fi", "LAN 192.168.3.1 · home gateway"),
            (
                "eno1 · untagged",
                "layers",
                "Proxmox · vmbr0",
                "Management · enp2s0 unused",
            ),
            (
                "net0 · untagged",
                "shield",
                "VM 100 · pfSense",
                "WAN vtnet0 · LAN vtnet1",
            ),
            ("net1 · untagged", "layers", "vmbr1 · internal", "No physical NIC"),
        ],
        "ends": [("Untagged", "terminal", "Test client", "192.168.50.8/24")],
        "description": (
            "In this example, home clients use Huawei. VM 100 reaches Huawei through vtnet0, vmbr0 and eno1. "
            "The test client uses vtnet1 through vmbr1. Your bridge names and routes can differ."
        ),
        "evidence": """ip -br link + bridge link (summary)
eno1 UP    master vmbr0
enp2s0 DOWN
qm config 100
net0: virtio=02:00:00:00:00:01,bridge=vmbr0
net1: virtio=02:00:00:00:00:02,bridge=vmbr1
pfSense console + ifconfig
WAN vtnet0 192.168.3.2/24 MAC …:01
LAN vtnet1 192.168.50.1/24 MAC …:02
Home default via 192.168.3.1
Test default via 192.168.50.1
Test first hop 192.168.50.1
pfSense state LAN → WAN from 192.168.50.8""",
        "mode": "Read-only",
        "steps": [
            "On Proxmox, run `ip -br link`, `ip -br addr`, `ip route`, `bridge link` and `bridge vlan show`. Record both Ethernet ports.",
            "Run `cat /etc/network/interfaces` and `qm config 100`. Match bridge ports, VLAN tags and MAC addresses. Trace cables without unplugging them. Leave management, home Wi-Fi and active pfSense interfaces unchanged throughout the lab.",
            "Read the pfSense console banner. In its shell, use `ifconfig` and `netstat -rn`. Match MAC addresses to WAN and LAN.",
            "On each client, read `ip route` or `ipconfig /all`. Compare each gateway with Huawei and pfSense.",
            "Read an existing traceroute for a known destination. Compare the first hop with Diagnostics > States in pfSense. Record which clients use VM 100. Mark missing evidence as unknown.",
        ],
        "verify": "Trace a home path and a test path. If any role remains unclear, leave VM 100 untouched.",
        "rollback": "No configuration changed. Exit the console shell.",
        "checklist": [
            "I mapped physical and virtual NICs by MAC address.",
            "I recorded each gateway and the evidence for VM 100’s role.",
        ],
        "questions": [
            question(
                "Which bridge connects net1 in the sample qm output?",
                ["vmbr1"],
                "The net1 entry lists bridge=vmbr1.",
                "Read the bridge field on the second virtual NIC.",
            ),
            question(
                "Which pfSense interface matches the MAC address ending in 02?",
                ["vtnet1", "LAN", "LAN vtnet1"],
                "The console maps that MAC address to LAN on vtnet1.",
                "Match the last byte in both lists.",
            ),
            question(
                "Which device acts as the sample home client’s default gateway?",
                ["Huawei"],
                "The home default route points to 192.168.3.1.",
                "Compare the home route with each LAN address.",
                ["VM 100", "Huawei", "The Proxmox host"],
            ),
            question(
                "Which traffic does the sample state confirm that VM 100 forwards?",
                ["Test client traffic to WAN"],
                "The state shows the test client crossing from LAN to WAN.",
                "Find the source address in the state.",
                [
                    "All home Wi-Fi traffic",
                    "All management traffic",
                    "Test client traffic to WAN",
                ],
            ),
            question(
                "Which command reads the VM 100 configuration without changing it?",
                ["qm config 100"],
                "qm config displays the VM hardware settings.",
                "Look above the net0 entry.",
            ),
        ],
    },
    {
        "title": "Networking fundamentals",
        "lesson": (
            "A /24 prefix puts addresses with the same first three octets in one IPv4 subnet. "
            "Clients on the same link use ARP to reach local peers. They send remote traffic to a gateway. "
            "DHCP leases addresses and supplies settings. DNS resolves names. Outbound NAT can replace a private source address at the WAN."
        ),
        "path": [
            ("", "network", "Internet · example server", "203.0.113.8"),
            (
                "WAN · routed",
                "shield",
                "Huawei · NAT",
                "LAN 192.168.3.1 · DHCP + DNS proxy",
            ),
            ("eno1 · untagged", "layers", "M70q · vmbr0", "Home LAN · 192.168.3.0/24"),
        ],
        "ends": [
            ("Untagged", "terminal", "A · .21", "DHCP client"),
            ("Untagged", "server", "B · .42", "files.home.arpa"),
        ],
        "description": "A and B share vmbr0. Local frames stay on that bridge. Remote traffic crosses eno1 to Huawei and leaves its WAN.",
        "evidence": """A: 192.168.3.21/24
Gateway and DNS: 192.168.3.1
DHCP pool: 192.168.3.20–39
files.home.arpa → 192.168.3.42
WAN source after NAT: 198.51.100.2""",
        "mode": "Read-only · sample exercise",
        "steps": [
            "Draw the /24 subnet boundary. Mark the DHCP pool and the fixed address for B.",
            "Trace A’s DNS request to Huawei. Then trace A’s file request to B using the DNS reply.",
            "Trace a packet to 203.0.113.8. Write its next hop and source address before and after NAT.",
        ],
        "verify": "The file request stays local. The remote packet uses 192.168.3.1 and leaves with source 198.51.100.2.",
        "rollback": "Keep the diagram. This exercise changes no device.",
        "checklist": [
            "I marked the subnet and DHCP pool.",
            "I traced both paths and recorded the WAN source.",
        ],
        "questions": [
            question(
                "What is A’s network address in CIDR notation?",
                ["192.168.3.0/24"],
                "The final octet is the host part of this /24.",
                "Set the host bits to zero and include the prefix.",
            ),
            question(
                "Which destination requires A to send the packet to a router?",
                ["203.0.113.8"],
                "That address lies outside 192.168.3.0/24.",
                "Compare the first three octets.",
                ["192.168.3.42", "203.0.113.8", "192.168.3.22"],
            ),
            question(
                "Which service leases A its address?",
                ["DHCP", "Dynamic Host Configuration Protocol"],
                "DHCP supplies a lease from the pool.",
                "Look for the pool that includes .21.",
            ),
            question(
                "Which service maps files.home.arpa to B’s address?",
                ["DNS", "Domain Name System"],
                "DNS returns 192.168.3.42 for that name.",
                "Which service answers name lookups?",
            ),
            question(
                "What source IPv4 address does the example server see after NAT?",
                ["198.51.100.2"],
                "Huawei replaces the private source with its WAN address.",
                "Read the WAN source in the example.",
            ),
        ],
    },
    {
        "title": "Proxmox virtual networking",
        "lesson": (
            "A Linux bridge can forward Ethernet frames between two guests without a physical uplink. "
            "The bridge needs no host IP for this task. A single lab NIC per guest keeps other paths out of the test."
        ),
        "path": [BRIDGE],
        "ends": [
            ("Untagged", "terminal", "Guest A", "10.77.10.10/24"),
            ("Untagged", "terminal", "Guest B", "10.77.10.20/24"),
        ],
        "description": "Guest A and Guest B connect only to vmbr9. Both links carry untagged frames. No cable or router joins this bridge.",
        "evidence": """vmbr9: bridge-ports none
A: 10.77.10.10/24 dev eth0
B: 10.77.10.20/24 dev eth0
A$ ping -c 3 10.77.10.20
3 transmitted, 3 received""",
        "mode": "Configuration change · isolated guests",
        "steps": [
            "Save the Proxmox network configuration. Check for pending changes. Stop if any exist. Confirm local console access.",
            "Choose an unused bridge name and unused subnets. In the node’s System > Network page, select Create > Linux Bridge.",
            "Name it vmbr9. Leave bridge ports, IP addresses and gateway empty. Review the diff. Apply only this change.",
            "Create two temporary Linux VMs or containers from local images. Choose images with ping, curl and Python 3. Give each one NIC on vmbr9. Leave VLAN Tag empty.",
            "Use the guest consoles to set the example addresses with prefix /24. Leave gateways empty. Allow ICMP echo between the guests.",
        ],
        "verify": "From A, run `ping -c 3 10.77.10.20`. Repeat from B to 10.77.10.10. Check `ip neigh` for the peer MAC address.",
        "rollback": "Keep this lab for Topic 4 or stop and remove only the temporary guests. Remove vmbr9 after you detach all lab NICs.",
        "checklist": [
            "I verified that vmbr9 has no physical port or host address.",
            "I confirmed replies in both directions.",
        ],
        "questions": [
            question(
                "Which physical bridge port should you select for vmbr9?",
                ["None"],
                "An empty port list keeps the lab internal.",
                "Check bridge-ports in the sample.",
                ["eno1", "enp2s0", "None"],
            ),
            question(
                "Which IPv4 address should A ping to test B?",
                ["10.77.10.20"],
                "B owns 10.77.10.20.",
                "Read the B line without the prefix.",
            ),
            question(
                "Why can A reach B without a gateway?",
                ["They share a subnet and bridge"],
                "ARP lets A send frames directly to B.",
                "Compare the prefix and link on each guest.",
                [
                    "They share a subnet and bridge",
                    "NAT joins the guests",
                    "DNS forwards the frames",
                ],
            ),
            question(
                "How many replies did A receive in the sample?",
                ["3", "three"],
                "The ping summary reports three received packets.",
                "Find the received count.",
            ),
            question(
                "Which command shows the peer’s cached MAC address?",
                ["ip neigh", "ip neighbour", "ip neighbor", "ip neigh show"],
                "The neighbor table maps local IP addresses to link addresses.",
                "Use the second command in Verify.",
            ),
        ],
    },
    {
        "title": "VLANs and 802.1Q",
        "lesson": (
            "A VLAN separates a Layer 2 broadcast domain. An 802.1Q tag identifies the VLAN on a shared link. "
            "A Proxmox guest NIC with a VLAN Tag acts like an access port. The bridge handles the tag. "
            "The guest sends untagged frames. Keep both IP addresses unchanged to isolate the effect of VLAN membership."
        ),
        "path": [
            ("", "layers", "vmbr9 · VLAN-aware", "VLANs 10 and 20 · no physical NIC")
        ],
        "ends": [
            ("Untagged", "terminal", "A · tag 10", "10.77.10.10/24"),
            ("Untagged", "terminal", "B · tag 10 → 20", "10.77.10.20/24"),
        ],
        "description": "Both guests start on VLAN 10. Move only B to VLAN 20 on vmbr9. No router connects these VLANs yet.",
        "evidence": """A$ ping -c 3 10.77.10.20
A tag 10, B tag 10 → 3 replies
A tag 10, B tag 20 → 0 replies
A tag 10, B tag 10 → 3 replies""",
        "mode": "Configuration change · vmbr9 only",
        "steps": [
            "Start with the working Topic 3 lab. Save both NIC settings. Stop the temporary guests.",
            "Edit only vmbr9. Enable VLAN aware and include VLAN IDs 10 and 20. Check the pending changes before you apply them.",
            "Set VLAN Tag to 10 on both Proxmox guest NICs. Start both guests. Repeat the ping from A.",
            "Stop B. Change only its Proxmox VLAN Tag to 20. Restart B. Keep both /24 addresses. Repeat the ping.",
            "Run `bridge vlan show` on the host. Match the guest ports to their VLAN IDs. Check that both links are up.",
        ],
        "verify": "Expect replies on VLAN 10 and no replies across VLANs. Restore B to VLAN 10 and confirm replies return.",
        "rollback": "To return to Topic 3, clear both guest tags. Restore the previous vmbr9 settings and repeat the baseline test.",
        "checklist": [
            "I recorded the working baseline and the failed cross-VLAN ping.",
            "I restored the original membership and confirmed replies.",
        ],
        "questions": [
            question(
                "Which IEEE standard defines the VLAN tags in this lab?",
                ["802.1Q", "IEEE 802.1Q"],
                "802.1Q defines the tag that carries the VLAN ID.",
                "Look at the topic title.",
            ),
            question(
                "Which VLAN ID do both guests use in the first successful test?",
                ["10", "VLAN 10"],
                "Both Proxmox NICs start with tag 10.",
                "Read the first pair of tags.",
            ),
            question(
                "What changes in the second test?",
                ["B’s VLAN membership"],
                "B moves to VLAN 20 while its IP address stays fixed.",
                "Compare the first two rows.",
                ["A’s IP address", "B’s VLAN membership", "The home router"],
            ),
            question(
                "Who applies the VLAN classification on A’s access link?",
                ["The Proxmox bridge"],
                "The bridge assigns untagged guest frames to VLAN 10.",
                "Find the device that holds the VLAN Tag setting.",
                ["The guest application", "Huawei", "The Proxmox bridge"],
            ),
            question(
                "Which observation best confirms that VLAN membership caused the loss?",
                ["Replies return after restoring tag 10"],
                "Reversing that one change restores the original result.",
                "Look for a controlled repeat.",
                [
                    "Replies return after restoring tag 10",
                    "Both guests have names",
                    "The gateway is blank",
                ],
            ),
        ],
    },
    {
        "title": "pfSense VLAN routing and firewall rules",
        "lesson": (
            "A router needs a separate subnet for each VLAN. pfSense uses a VLAN interface as each subnet’s gateway. "
            "It checks new connections on the incoming interface. The first matching interface rule controls the connection. "
            "A state permits reply traffic. Test a new connection in the reverse direction to check the block."
        ),
        "path": [
            FIREWALL,
            (
                "Tagged · 10 + 20",
                "layers",
                "vmbr9 · VLAN-aware",
                "Internal only · no physical NIC",
            ),
        ],
        "ends": [
            ("Untagged · 10", "terminal", "A · LAB10", "10.77.10.10/24"),
            ("Untagged · 20", "server", "B · LAB20", "10.77.20.10/24"),
        ],
        "description": (
            "A and B use access links on vmbr9. The new pfSense NIC carries both tags. "
            "A can open TCP port 8000 on B. B cannot start a new connection to A."
        ),
        "evidence": RULES,
        "mode": "Configuration change · isolated lab only",
        "steps": [
            "Review Topic 1. Back up pfSense and VM hardware settings. Check that both subnets are unused. Keep a local console open.",
            "Use VM 100 only if you can isolate the lab without disrupting active traffic. Otherwise use a separate test pfSense VM. Keep its administration link private.",
            "Check existing LAN rules, floating rules, interface groups, NAT and routes. A broad LAN pass can admit home traffic. Use the test VM if either network could reach the other.",
            "On VM 100 or the test VM, add a new VirtIO NIC on vmbr9. Leave VLAN Tag empty. Allow trunk IDs 10 and 20. Match the new MAC to its pfSense name.",
            "In Interfaces > Assignments > VLANs, create tags 10 and 20 on that new parent (example vtnet2). Leave the parent unnumbered. Assign and enable both VLANs.",
            "Set static IPv4 on LAB10 to 10.77.10.1/24 and LAB20 to 10.77.20.1/24. Leave upstream gateways empty.",
            "Under Services > DHCP Server, enable a scope on each lab interface. Use 10.77.10.100–149 and 10.77.20.100–149. Use each interface address as its gateway.",
            "Under Firewall > Rules, apply the example rules on the lab tabs only. Enable logging on both blocks. Keep automatic DHCP rules. Add no WAN pass or NAT rule.",
            "Set A’s Proxmox tag to 10 and B’s to 20. Switch both to DHCP. Renew and confirm the subnet, gateway and lease on each guest.",
            "For repeatable tests, set the static addresses in the diagram and the matching .1 gateways. Use only the lab NICs.",
            "On each guest, run `python3 -m http.server 8000` from an empty directory. Allow lab TCP 8000 on each guest. Test `curl http://127.0.0.1:8000/` locally first.",
        ],
        "verify": TEST,
        "rollback": (
            "Stop both servers with Ctrl+C. Undo guest firewall changes. Disable lab DHCP. Remove only lab rules, assignments and VLANs. "
            "Detach only the new NIC. Restore Topic 4 guest settings. Check management access and home Wi-Fi."
        ),
        "checklist": [
            "Both DHCP leases match their VLANs.",
            "A reached B on TCP 8000.",
            "A fresh B-to-A connection matched the LAB20 block log.",
            "Home services still work.",
        ],
        "questions": [
            question(
                "Which parent interface carries both tags in the example?",
                ["vtnet2"],
                "The new trunk uses vtnet2.",
                "Check the top node of the diagram.",
            ),
            question(
                "Which gateway should B use on VLAN 20?",
                ["10.77.20.1", "10.77.20.1/24"],
                "LAB20 owns 10.77.20.1 on B’s subnet.",
                "Find the pfSense address in B’s /24.",
            ),
            question(
                "Which lease belongs to the LAB10 DHCP pool?",
                ["10.77.10.110"],
                "The LAB10 range runs from .100 through .149.",
                "Check the third and fourth octets.",
                ["10.77.20.110", "10.77.10.10", "10.77.10.110"],
            ),
            question(
                "Which new connection matches the sample pass rule?",
                ["A to B on TCP 8000"],
                "The LAB10 pass names B and TCP port 8000.",
                "Check the incoming interface, destination and port.",
                ["B to A on TCP 8000", "A to B on TCP 8000", "A to B on TCP 22"],
            ),
            question(
                "Which interface should log a new blocked connection from B to A?",
                ["LAB20", "LAB 20"],
                "B starts the connection on LAB20.",
                "Follow the first packet from B to its gateway.",
            ),
        ],
    },
    {
        "title": "Managed switching",
        "lesson": (
            "A trunk carries multiple VLANs with 802.1Q tags. An access port sends untagged frames to a normal laptop. "
            "The port VLAN ID (PVID) assigns incoming untagged frames to a VLAN. Configure both port membership and PVID. "
            "Changing only the PVID does not set the outgoing tag."
        ),
        "path": [FIREWALL, TAGGED, SWITCH],
        "ends": WIRED,
        "description": WIRED_TEXT,
        "evidence": """Port 1 · tagged 10,20
Port 2 · untagged 10 · PVID 10
Port 3 · untagged 20 · PVID 20
Laptop on 2 → 10.77.10.108/24
Laptop on 3 → 10.77.20.112/24""",
        "mode": "Configuration change · spare NIC and lab switch",
        "steps": [
            "Repeat Topic 5 first. Save switch and Proxmox settings. Use a dedicated lab switch. Keep a separate way to manage it. Leave home cables disconnected from the lab switch.",
            "Verify enp2s0 is physically spare. Check bridge membership, bonds, routes and addresses. Stop if it carries traffic or its role is unknown.",
            "Add only the spare NIC as a bridge port on vmbr9. Keep VLAN awareness enabled. Permit tagged VLANs 10 and 20 on the uplink. Leave host addressing empty.",
            "Enable 802.1Q on the lab switch. Create VLANs 10 and 20. Set port 1 to Tagged for both. Set ports 2 and 3 as shown. Exclude each from the opposite lab VLAN.",
            "Check default VLAN membership. Keep the switch away from home and management networks. Never use a fixed default VLAN as a security boundary.",
            "Connect enp2s0 to port 1. Use an isolated laptop without network sharing. Disable laptop Wi-Fi. Connect the laptop to port 2 with DHCP and no client VLAN tag. Renew its lease. Repeat on port 3.",
        ],
        "verify": "Run `ip addr` and `ip route` or `ipconfig /all`. Expect a 10.77.10.x lease on port 2 and 10.77.20.x on port 3. Check both leases in pfSense.",
        "rollback": "Unplug the lab trunk. Restore the switch settings. Remove only the spare port from vmbr9. Restore laptop Wi-Fi and repeat the virtual tests.",
        "checklist": [
            "I checked trunk membership and both PVIDs.",
            "The laptop received the correct subnet and gateway on both ports.",
        ],
        "questions": [
            question(
                "Which switch port carries both tagged VLANs?",
                ["1", "port 1"],
                "Port 1 connects to the spare NIC.",
                "Find the port with two VLAN IDs.",
            ),
            question(
                "Which VLAN receives an untagged frame that enters port 3?",
                ["20", "VLAN 20"],
                "Port 3 has PVID 20.",
                "Read the incoming port’s PVID.",
            ),
            question(
                "How does port 2 send VLAN 10 frames to the laptop?",
                ["Untagged"],
                "The access port removes the tag on egress.",
                "Read port 2’s outgoing membership.",
                ["Tagged with 20", "Untagged", "Tagged with 10"],
            ),
            question(
                "Which physical NIC connects vmbr9 to the example switch?",
                ["enp2s0"],
                "The example uses enp2s0 after verifying it is spare.",
                "Check the link above port 1.",
            ),
            question(
                "Which lease should the laptop get on port 3?",
                ["10.77.20.112/24"],
                "Port 3 maps the laptop to LAB20.",
                "Match the third octet with the PVID in this example.",
                ["10.77.10.108/24", "192.168.3.21/24", "10.77.20.112/24"],
            ),
        ],
    },
    {
        "title": "Wi-Fi segmentation",
        "lesson": (
            "An SSID names a Wi-Fi network. A compatible access point maps each SSID to a VLAN on its wired uplink. "
            "Different names alone do not isolate clients. pfSense filters routed traffic. "
            "For isolation between clients on the same SSID, check the access point’s client isolation feature separately."
        ),
        "path": [
            FIREWALL,
            TAGGED,
            SWITCH,
            (
                "Port 4 · tagged 10 + 20",
                "activity",
                "Lab access point",
                "SSID-to-VLAN mapping",
            ),
        ],
        "ends": WIFI,
        "description": (
            "Lab-Staff uses VLAN 10. Lab-Guest uses VLAN 20. Switch ports 4 and 1 carry both tags. "
            "Traffic crosses enp2s0 and vmbr9 to vtnet2. Huawei home Wi-Fi stays separate."
        ),
        "evidence": """Lab-Staff → 10.77.10.115/24
Lab-Guest → 10.77.20.123/24
A on VLAN 10 · local HTTP 8000 OK
Guest → A:8000 timeout
LAB20 BLOCK TCP 10.77.20.123 → 10.77.10.10:8000
Staff → B:8000 HTTP 200""",
        "mode": "Read-only sample or configuration change on a lab access point",
        "steps": [
            "Check the access point manual for per-SSID VLAN IDs. Leave the Huawei home SSID unchanged.",
            "Without support, use the sample only. Trace each lease through ports 4 and 1. Predict the guest result from Topic 5. Compare the timeout with the block log.",
            "With a dedicated compatible access point, save its settings. Preserve its separate management path. Set switch port 4 to Tagged for 10 and 20.",
            "Connect the lab access point to port 4. Create secured Lab-Staff and Lab-Guest SSIDs. Map them to 10 and 20 respectively. Use bridge mode without local DHCP or NAT.",
            "Join each SSID in turn. Renew DHCP. Repeat the staff test to B and the guest test to A with Topic 5’s HTTP servers.",
        ],
        "verify": "Check each gateway and subnet. Confirm staff can reach B. Match the guest’s failed request to a LAB20 log entry. A timeout alone is inconclusive.",
        "rollback": "For the sample, change nothing. For hardware, forget the test SSIDs. Disconnect the lab access point and restore its settings and port 4.",
        "checklist": [
            "I checked both SSID mappings and leases.",
            "I matched the guest request to a firewall log.",
            "I recorded whether I used sample or live results.",
        ],
        "questions": [
            question(
                "Which VLAN ID maps to Lab-Guest?",
                ["20", "VLAN 20"],
                "The guest SSID maps to LAB20.",
                "Trace the guest branch to its VLAN.",
            ),
            question(
                "Which port carries both VLANs to the access point?",
                ["4", "port 4"],
                "Port 4 is the tagged access point uplink.",
                "Read the link above the access point.",
            ),
            question(
                "What confirms that pfSense blocked the sample guest request?",
                ["The matching LAB20 log"],
                "The log matches the source, destination and port.",
                "A timeout also occurs when a server is down.",
                ["The SSID name", "The timeout alone", "The matching LAB20 log"],
            ),
            question(
                "Which IPv4 address did Lab-Staff receive?",
                ["10.77.10.115", "10.77.10.115/24"],
                "The staff lease belongs to the VLAN 10 subnet.",
                "Read the staff lease in the sample.",
            ),
            question(
                "Which feature can separate two clients on the same guest SSID?",
                ["Client isolation"],
                "Peers on the same link can bypass the router.",
                "Look for a control on the access point.",
                ["Client isolation", "Outbound NAT", "A longer SSID"],
            ),
        ],
    },
    {
        "title": "Troubleshooting",
        "lesson": (
            "Follow a frame from the access port to pfSense. Check VLAN membership before DHCP. "
            "Check the lease and route before the application. Compare the firewall log with the intended rule order. "
            "Change one setting at a time. The four cases below are independent."
        ),
        "path": [FIREWALL, TAGGED, SWITCH],
        "ends": WIRED,
        "description": WIRED_TEXT
        + " This diagram shows the intended settings before each fault.",
        "evidence": """A · Port 3 expects VLAN 20
Switch: port 3 untagged 20, PVID 10

B · Port 3 PVID 20
Switch: port 1 tagged 10 only
pfSense LAB20: no DHCP Discover

C · Port 1 tagged 10,20
LAB20: DHCP Discover received
DHCP log: no free leases

D · A has 10.77.10.10/24
LAB10 inbound · first match
1 BLOCK LOG LAB10 net → any
2 PASS TCP LAB10 net → 10.77.20.10:8000
Log: rule 1 blocked A → B:8000""",
        "mode": "Read-only diagnosis · optional lab changes",
        "steps": [
            "Save the working Topic 6 settings. For each sample, mark the first incorrect setting. Predict the result of one correction.",
            "A: Compare ingress PVID with egress membership. Restore PVID 20 on port 3. Renew the laptop lease.",
            "B: Trace VLAN 20 across port 1. Add its missing tagged membership. Check for DHCP Discover on LAB20.",
            "C: Check the lease table. Free an expired test allocation or extend the pool into verified unused space within LAB20. Renew the lease.",
            "D: Compare the log with the first matching rule. Move the specific TCP pass above the broad block on LAB10. Start a fresh connection.",
            "For a live exercise, reproduce only A or B on isolated lab ports. Restore the baseline between tests. Use sample logs for C and D.",
        ],
        "verify": "For A through C, expect a LAB20 lease and gateway 10.77.20.1. For D, repeat both Topic 5 tests. Confirm the reverse block still works.",
        "rollback": "Restore the saved PVID, tagged membership, DHCP range and rule order. Renew the test lease and repeat both path checks.",
        "checklist": [
            "I identified each fault from its output.",
            "I recorded one correction and one repeat test for each case.",
        ],
        "questions": [
            question(
                "What PVID should port 3 use in case A?",
                ["20", "VLAN 20", "PVID 20"],
                "Untagged input must enter VLAN 20.",
                "Compare the access VLAN with the PVID.",
            ),
            question(
                "Which membership is missing in case B?",
                ["Tagged VLAN 20 on port 1"],
                "The trunk carries only VLAN 10.",
                "Trace the missing Discover from port 3 to port 1.",
                [
                    "Untagged VLAN 10 on port 3",
                    "Tagged VLAN 20 on port 1",
                    "Untagged VLAN 20 on port 1",
                ],
            ),
            question(
                "Why does DHCP fail in case C?",
                ["The pool has no free leases"],
                "The Discover reached pfSense, but the pool is exhausted.",
                "Read the DHCP server message.",
                [
                    "The trunk dropped the Discover",
                    "The pool has no free leases",
                    "DNS is offline",
                ],
            ),
            question(
                "Which rule number blocks A’s request in case D?",
                ["1", "rule 1"],
                "The broad block matches first.",
                "Read the log below the rules.",
            ),
            question(
                "Which change restores the intended policy in case D?",
                ["Move the specific pass above the block"],
                "The pass permits only the test service. The block still covers other traffic.",
                "Preserve the block for unrelated connections.",
                [
                    "Disable both rules",
                    "Pass all traffic",
                    "Move the specific pass above the block",
                ],
            ),
        ],
    },
    {
        "title": "Allsafe Ops capstone",
        "lesson": (
            "Network Operations · CHG-NET-009. Extend the isolated virtual lab to a wired test device. "
            "Add lab Wi-Fi only when the access point supports VLAN mapping. "
            "Keep existing services available. Document both successful and blocked paths so another analyst can repeat the tests."
        ),
        "path": [FIREWALL, TAGGED, SWITCH],
        "ends": [
            ("Port 2 · untagged", "terminal", "Laptop · PVID 10", "Test TCP 8000 to B"),
            (
                "Port 4 · tagged 10 + 20",
                "activity",
                "Optional lab AP",
                "Staff 10 · Guest 20",
            ),
        ],
        "description": (
            "The laptop uses port 2 on VLAN 10. Optional staff and guest SSIDs use a trunk on port 4. "
            "Both VLANs cross port 1, enp2s0 and vmbr9 to vtnet2. Virtual servers A and B remain on vmbr9, on access VLANs 10 and 20."
        ),
        "evidence": """CHG-NET-009 · example evidence
A 10.77.10.10 • B 10.77.20.10
Laptop 10.77.10.108 → B:8000 HTTP 200
B → A:8000 timeout + LAB20 block
Lab-Guest → A:8000 LAB20 block
Management and home Wi-Fi unchanged

"""
        + RULES,
        "mode": "Configuration change · Network Operations ticket",
        "steps": [
            "Create a private work note for CHG-NET-009. Record scope, prechecks, saved settings and the rollback trigger. Use the Analyst Workboard or your own notes.",
            "Run Topic 5’s virtual tests. Stop if either result differs. Confirm local console access and a spare physical NIC.",
            "Follow Topic 6 to extend vmbr9 to the lab switch. Connect a laptop to port 2. Check its lease and request http://10.77.20.10:8000/.",
            "Repeat the reverse test from B to A. Record the block log. If supported, add Topic 7’s SSIDs and test both paths. Otherwise record Wi-Fi as deferred.",
            "Record source, destination, VLAN, protocol, port, expected result, actual result, timestamp and log reference for each path. Label sample evidence separately.",
            "Document rollback steps and repeat tests. If equipment is missing, submit a plan in your notes. Mark untested paths as pending.",
        ],
        "verify": "Confirm the permitted HTTP response and logged reverse block. Verify management access and home Wi-Fi. Record any gaps before closing your note.",
        "rollback": "If a home service changes or isolation fails, disconnect the new trunk immediately. Reverse Topics 7 and 6. Repeat Topic 5 and check home services.",
        "checklist": [
            "I documented prechecks and the rollback trigger.",
            "I recorded permitted and blocked paths with results.",
            "I recorded Wi-Fi results or a reason to defer.",
            "I verified rollback and home services.",
        ],
        "questions": [
            question(
                "Which ticket ID belongs in the capstone note?",
                ["CHG-NET-009"],
                "CHG-NET-009 identifies this Network Operations change.",
                "Check the example evidence header.",
            ),
            question(
                "Which sample proves the wired device reached the permitted service?",
                ["Laptop to B on TCP 8000 returned HTTP 200"],
                "The HTTP response confirms the application path.",
                "Find an application response from B.",
                [
                    "The laptop received DHCP",
                    "Laptop to B on TCP 8000 returned HTTP 200",
                    "Home Wi-Fi stayed online",
                ],
            ),
            question(
                "Which interface logged the blocked reverse test from B?",
                ["LAB20", "LAB 20"],
                "The new connection entered pfSense on LAB20.",
                "Read the B-to-A result.",
            ),
            question(
                "How should you record Wi-Fi when the access point cannot map SSIDs to VLANs?",
                ["Deferred with the reason"],
                "The change record must distinguish untested paths from verified results.",
                "Check the conditional Wi-Fi step.",
                [
                    "Passed using the sample",
                    "Failed without a test",
                    "Deferred with the reason",
                ],
            ),
            question(
                "What is the first rollback action if home access changes after you connect the switch?",
                ["Disconnect the new lab trunk"],
                "Disconnecting the new link isolates the physical extension.",
                "Reverse the new physical connection first.",
                [
                    "Disconnect the new lab trunk",
                    "Reset Huawei",
                    "Remove the management bridge",
                ],
            ),
        ],
    },
]


def extended_lab(number):
    """Reuse the original lab without publishing its assessment or changing saved work."""
    source = TOPICS[number - 1]
    references = {
        "1": "Topic 18",
        "3": "Topic 18",
        "4": "Topic 22",
        "5": "Topic 26 (virtual lab)",
        "6": "Topic 26 (managed switch lab)",
    }

    def updated(text):
        return re.sub(r"Topic ([13456])\b", lambda m: references[m[1]], text)

    lab = {
        key: updated(source[key])
        for key in (
            "title",
            "mode",
            "lesson",
            "description",
            "evidence",
            "verify",
            "rollback",
        )
    }
    lab["steps"] = [updated(step) for step in source["steps"]]
    if number == 5:
        lab["steps"][-2] = (
            "Set A to 10.77.10.10/24 and B to 10.77.20.10/24. "
            "Use the matching .1 gateways. Use only the lab NICs."
        )
    return lab
