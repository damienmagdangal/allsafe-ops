"""Each exercise has a starting clue and a more specific check."""

HINTS = {
    1: (
        "Start with physical distance.",
        "The headset stays near the phone. The tunnel crosses a provider network.",
    ),
    2: (
        "Trace power separately from data.",
        "Mark clients that fail together if one outlet loses power.",
    ),
    3: (
        "Identify the first function that fails.",
        "Separate physical signaling, network forwarding and TLS identity checks.",
    ),
    4: (
        "Read administrative status before changing hardware.",
        "If both ports are enabled, compare wavelength, fiber type and supported optics.",
    ),
    5: (
        "The server keeps its MAC address.",
        "A source frame on port 4 updates the switch entry. Compare the ARP cache separately.",
    ),
    6: (
        "Compare the first octet with the special ranges.",
        "172.16 through 172.31 fall inside the private /12.",
    ),
    7: (
        "Eight subnets need three extra prefix bits.",
        "Use /27 blocks of 32. The third begins at .64. Exclude both endpoints.",
    ),
    8: (
        "Count explicit groups on both sides of ::.",
        "Insert four zero groups. Pad each group to four hexadecimal digits.",
    ),
    9: (
        "Consider a voice frame that arrives after playback.",
        "Compare the cost of waiting for retransmission with a small gap in audio.",
    ),
    10: (
        "Draw two separate connections.",
        "Use an internal HTTPS listener and the actual private Jellyfin listener. Never expose the management UI.",
    ),
    11: (
        "Check the server’s reservation rules and existing leases.",
        "Choose a free address in the same prefix. Exclude the gateway and .100 through .102.",
    ),
    12: (
        "Reverse the order of the IPv4 octets.",
        "Append in-addr.arpa. to 9.30.10.10 and request a PTR record.",
    ),
    13: (
        "Try 10.77.8.0/24 direct 0 in the model.",
        "Look up .254. Direct delivery should win over a default route.",
    ),
    14: (
        "Trace the first device that owns the external address.",
        "Can the household change the upstream provider mapping?",
    ),
    15: (
        "Check the active manager for this NIC.",
        "A networkd unit can own a device that ifupdown does not manage.",
    ),
    16: (
        "Compare both address families and local listeners.",
        "Repeat the DNS, default-route and localhost checks from Windows and WSL.",
    ),
    17: (
        "Preserve the successful DNS answer.",
        "Include time, resolved address, failed port, scope and a working comparison client.",
    ),
    18: (
        "Give each guest one NIC and the bridge no uplink.",
        "Trace the VM tap and LXC veth to the same bridge. Confirm no physical member.",
    ),
    19: (
        "Count uplink and monitoring ports separately.",
        "The original four connections plus two monitoring ports exceed five.",
    ),
    20: (
        "Start with ingress classification.",
        "Check each egress membership. Only VLAN 40 members receive the broadcast.",
    ),
    21: (
        "Both ends must agree on tags.",
        "Set the simulator trunk to 1 - 30,50. Check that untagged service traffic fails.",
    ),
    22: (
        "Keep the parent interface unnumbered.",
        "Permit only tags 10 and 20. Check both VLAN interfaces in the guest.",
    ),
    23: (
        "Match MAC addresses before assigning roles.",
        "Compare the saved virtual hardware with the console. Leave active WAN and LAN unchanged.",
    ),
    24: (
        "Use the proposed VLAN 50 prefix.",
        "Reserve .1 for the gateway and exclude static devices. Keep the default deny.",
    ),
    25: (
        "Use an exact source address instead of /24.",
        "Try .8 and .9 with the same destination, protocol and port.",
    ),
    26: (
        "Use the extended 10.77 addresses and TCP 8000.",
        "Check a fresh reverse connection. A reply on an existing connection is different.",
    ),
    27: (
        "Choose one internal zone owner.",
        "Check the local override at the owner and the forwarded answer from Pi-hole.",
    ),
    28: (
        "Keep the client, test position and workload fixed.",
        "Measure retries and utilization at both times before changing channel width.",
    ),
    29: (
        "Compare SSID, VLAN and DHCP lease as a group.",
        "Identify the zone that lacks its own SSID in the smaller design.",
    ),
    30: (
        "List local and remote prefixes from both perspectives.",
        "Reverse source and destination to verify the peer’s route back.",
    ),
    31: (
        "The SYN consumes one sequence number.",
        "The trainer starts at 40. Look for the next expected byte in SYN ACK.",
    ),
    32: (
        "Separate an interface counter from a service probe.",
        "Plot error increases beside probe_success. Include a panel for failed scrapes.",
    ),
    33: (
        "Compare the oldest retained entry with your policy.",
        "Check clock synchronization and compare two records of one event in UTC.",
    ),
    34: (
        "Select the backend by hostname.",
        "Check both certificate names and map each proxy host to its own private service.",
    ),
    35: (
        "Identify who owns the filesystem.",
        "SMB serves shared files. An iSCSI initiator manages a block device.",
    ),
    36: (
        "Vary only offered load.",
        "Try 25%, 50% and 75% of the test limit. Keep packet size and duration constant.",
    ),
    37: (
        "Separate cables, switches and power sources.",
        "Calculate surviving capacity without counting the failed uplink.",
    ),
    38: (
        "Compare the remaining bridge IDs.",
        "SW2 has the lower priority value among the remaining switches.",
    ),
    39: (
        "Consider the bond hash inputs.",
        "Different flows can select different links. Two flows can also hash to the same member.",
    ),
    40: (
        "Add a host route for 10.60.2.7.",
        "Compare .7 and .8. Only the exact match uses the /32.",
    ),
    41: (
        "Separate the BGP session from route import.",
        "Check whether the prefix is received but denied by a prefix list.",
    ),
    42: (
        "Find common power and switch dependencies.",
        "Place each peer on a different simulated feed. Test loss of each feed separately.",
    ),
    43: (
        "Identify where session data lives.",
        "A cookie can keep a client on one backend. Consider session loss if that backend fails.",
    ),
    44: (
        "Multiply capacity by 0.9.",
        "Compare 36 Mb/s with loaded voice delay and define an acceptable increase over idle.",
    ),
    45: (
        "Check the first matching source rule.",
        "If 10.88.0.2/32 selects table 100, inspect that table before the main route.",
    ),
    46: (
        "Identify the DNS service and its endpoint Pods.",
        "Consider both UDP and TCP 53 and the actual namespace and Pod selectors.",
    ),
    47: (
        "Identify the device owner and business need.",
        "Limit the exception to a printer segment and specify a review date.",
    ),
    48: (
        "Show which components were held constant.",
        "Report both cable tests, port identifiers and counter deltas to the switching team.",
    ),
    49: (
        "Find the subnet containing the private interface.",
        "Model an explicit Azure NAT Gateway association for outbound Internet access.",
    ),
    50: (
        "Reverse the client and server port roles.",
        "Return traffic targets the client’s ephemeral port. Check the actual OS range.",
    ),
    51: (
        "Use the same prefix through two gateways.",
        "Give the backup a higher metric. Remove the primary row and repeat the lookup.",
    ),
    52: (
        "Distinguish an absent value from zero latency.",
        "Return a separate error when the field is missing. Never assume missing means healthy.",
    ),
    53: (
        "Compare approved and proposed VLAN sets.",
        "Fail review if the set of removed IDs contains management VLAN 10.",
    ),
    54: (
        "Choose a maximum attempt count and backoff.",
        "Keep the original event ID. Escalate after the final failed delivery.",
    ),
    55: (
        "Hold one correction constant in each run.",
        "Compare ping service, dig files and curl files before and after each fix.",
    ),
    56: (
        "Compare the IoT client’s PVID with its assigned zone.",
        "Restore 40 on that port alone. Recheck leases in all six rows.",
    ),
    57: (
        "Add a second next hop for the office /16.",
        "Record the first failure, fallback selection, health recovery and final approval.",
    ),
}
