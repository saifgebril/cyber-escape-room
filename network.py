from typing import List, Dict, Any

# Common Ports for reference if descriptions become more vague:
# 21: FTP (File Transfer Protocol)
# 22: SSH (Secure Shell)
# 23: Telnet (Remote terminal access, insecure)
# 25: SMTP (Simple Mail Transfer Protocol)
# 53: DNS (Domain Name System)
# 80: HTTP (Hypertext Transfer Protocol - Web)
# 110: POP3 (Post Office Protocol version 3)
# 143: IMAP (Internet Message Access Protocol)
# 443: HTTPS (HTTP Secure - Secure Web)
# 445: SMB/CIFS (Server Message Block - File Sharing)
# 3306: MySQL (Database)
# 3389: RDP (Remote Desktop Protocol)
# 5900: VNC (Virtual Network Computing - Remote Desktop)

levels = { 
    "1": {
        "rules": [
            {"action": "block", "port": 21, "ip_pattern": None, "description": "Block unauthorized file transfers (port FTP)"},
            {"action": "block", "port": None, "ip_pattern": ".255", "description": "Prevent network-wide broadcasts (IPs ending .255)"},
            {"action": "allow", "port": None, "ip_pattern": "10.0.0.", "description": "Permit internal secure zone traffic (10.0.0.x)"}
        ],
        "connections": [
            "10.0.0.5:80",    
            "192.168.1.100:21", 
            "10.0.0.255:443", 
            "10.0.0.7:21"     
        ],
        "level_name": "Node Alpha - Inner Sanctum Access",
        "story": """You've reached the first major security node (Alpha).
Its protocols are old but strict. Find a weakness to access the Inner Sanctum data stream."""
    },
    "2": {
        "rules": [
            {"action": "block", "port": 23, "ip_pattern": None, "description": "Disable obsolete terminal access (port Telnet)"},
            {"action": "block", "port": None, "ip_pattern": "192.168.1.13", "description": "Isolate quarantined system (192.168.1.13)"},
            {"action": "allow", "port": None, "ip_pattern": "192.168.1.", "description": "Allow traffic from your current compromised subnet (192.168.1.x)"}
        ],
        "connections": [
            "192.168.1.131:80",
            "192.168.1.100:23", 
            "192.168.1.13:22",  
            "10.0.0.1:22"       
        ],
        "level_name": "Node Beta - Quarantine Bypass",
        "story": """Node Beta has newer, more aggressive protocols after a recent breach.
A nearby system (192.168.1.13) is quarantined. Can you establish a connection from your current location?"""
    },
    "3": {
         "rules": [
            {"action": "block", "port": None, "ip_pattern": ".0.", "description": "Block routing through null-zones (IPs with .0. in middle octets)"},
            {"action": "block", "port": None, "ip_pattern": ".0", "description": "Block direct access to sub-network gateways (IPs ending .0)"},
            {"action": "block", "port": 21, "ip_pattern": None, "description": "Deny all FTP transfers"},
            {"action": "block", "port": 22, "ip_pattern": None, "description": "Deny all direct shell access (SSH)"},
            {"action": "allow", "port": None, "ip_pattern": "172.16.", "description": "Only allow access from Admin Control Segment (172.16.x.x)"}
        ],
        "connections": [
            "172.16.0.1:80",   
            "172.16.1.10:443", 
            "172.16.2.0:22",   
            "192.168.4.5:443", 
            "172.16.3.5:21"    
        ],
        "level_name": "Node Gamma - Admin Segment Infiltration",
        "story": """This is Node Gamma, guarding the Admin Control Segment. Protocols are extremely tight.
You must find a way to make it seem like your connection originates from within this privileged segment."""
    },
    "4": {
        "rules": [
            {"action": "allow", "port": None, "ip_pattern": "203.0.113.", "description": "Only allow connections TO public-facing relay servers (203.0.113.x)"},
            {"action": "block", "port": None, "ip_pattern": "203.0.113.25", "description": "Blacklist compromised relay (203.0.113.25)"},
            {"action": "block", "port": 3389, "ip_pattern": None, "description": "Block remote desktop access (RDP)"},
            {"action": "block", "port": 445, "ip_pattern": None, "description": "Block direct file sharing (SMB)"},
            {"action": "block", "port": 80, "ip_pattern": "203.0.113.", "description": "Block insecure web access to relays (HTTP on 203.0.113.x)"}
        ],
        "connections": [
            "203.0.113.18:443", 
            "203.0.113.25:80",  
            "203.0.113.30:3389",
            "203.0.113.42:445",
            "203.0.113.10:80"   
        ],
        "level_name": "Node Delta - External Relay Exploit",
        "story": """Node Delta controls access to external relays. The AI has locked down most services after detecting an intrusion.
Find an open relay that hasn't been blacklisted and uses a secure protocol."""
    },
    "5": {
        "rules": [
            {"action": "allow", "port": None, "ip_pattern": "100.64.", "description": "Only allow traffic from the central Carrier-Grade NAT pool (100.64.x.x)"},
            {"action": "block", "port": None, "ip_pattern": "100.64.128.", "description": "Block access from the quarantined CG-NAT subnet (100.64.128.x)"},
            {"action": "block", "port": 53, "ip_pattern": None, "description": "Prevent DNS exfiltration attempts (port DNS)"},
            {"action": "allow", "port": 443, "ip_pattern": None, "description": "Allow secure web traffic (HTTPS) as a general override (if not blocked by more specific IP rule)"},
            {"action": "block", "port": None, "ip_pattern": ".254", "description": "Block direct connections to assumed gateway interfaces (IPs ending .254)"},
            {"action": "block", "port": 80, "ip_pattern": "100.64.", "description": "Block insecure HTTP within CG-NAT pool"}
        ],
        "connections": [
            "100.64.10.5:443",   
            "100.64.128.10:80",  
            "100.64.200.254:53", 
            "100.64.50.30:80",   
            "192.168.1.1:443"   
        ],
        "level_name": "Node Omega - Mainframe Conduit",
        "story": """The final node, Omega, routes through the facility's core CG-NAT.
The AI has complex rules here. One tiny slip and you're locked out permanently. Find the conduit to the mainframe."""
    }
}

def matches_all_rules(ip: str, port: int, rules: List[Dict[str, Any]]) -> bool:
    for rule in rules: 
        ip_match = False
        ip_pattern = rule.get("ip_pattern")
        port_rule = rule.get("port")

        if ip_pattern: 
            if ip_pattern.startswith(".") and ip_pattern.endswith("."): 
                
                octets = ip.split('.')
                if len(octets) > 2: 
                    if ip_pattern[1:-1] in octets[1:-1]:
                        ip_match = True
               

            elif ip_pattern.startswith(".") and ip.endswith(ip_pattern): 
                ip_match = True
            elif ip_pattern.endswith(".") and ip.startswith(ip_pattern): 
                ip_match = True
            elif ip_pattern == ip:
                 ip_match = True
        
        port_match = (port_rule is None or port_rule == port) 
        
        ip_pattern_exists = ip_pattern is not None
        port_rule_exists = port_rule is not None 

        applies = False 
        if ip_pattern_exists and not port_rule_exists: 
            if ip_match: applies = True
        elif not ip_pattern_exists and port_rule_exists: 
            if port_match: applies = True
        elif ip_pattern_exists and port_rule_exists: 
            if ip_match and port_match: applies = True
        elif not ip_pattern_exists and not port_rule_exists: 
            
            applies = True


        if applies: 
            if rule["action"] == "block":
                return False 
            elif rule["action"] == "allow":
                return True 

    return False 