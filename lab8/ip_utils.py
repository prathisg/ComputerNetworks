# ip_utils.py

def ip_to_binary(ip_address: str) -> str:
    """Convert dotted-decimal IP address to 32-bit binary string."""
    octets = ip_address.split(".")
    binary_ip = "".join([format(int(octet), "08b") for octet in octets])
    return binary_ip


def get_network_prefix(ip_cidr: str) -> str:
    """Extract the network prefix bits from a CIDR address."""
    ip, mask = ip_cidr.split("/")
    mask = int(mask)
    binary_ip = ip_to_binary(ip)
    network_prefix = binary_ip[:mask]
    return network_prefix


# ---------- USER INPUT SECTION ----------
if __name__ == "__main__":
    print("---- IP Utilities ----")
    
    # Get IP address input
    ip = input("Enter an IP address (e.g., 192.168.1.1): ")
    binary_ip = ip_to_binary(ip)
    print(f"Binary representation: {binary_ip}")
    
    # Get CIDR input
    cidr = input("\nEnter CIDR notation (e.g., 200.23.16.0/23): ")
    prefix = get_network_prefix(cidr)
    print(f"Network prefix (binary): {prefix}")
