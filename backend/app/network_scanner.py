import concurrent.futures
import ipaddress
import socket

import psutil
from scapy.all import ARP, DNS, DNSQR, Ether, ICMP, IP, UDP, conf, get_if_hwaddr, sr1, srp
from scapy.layers.netbios import NBNSNodeStatusRequest, NBNSNodeStatusResponse

VENDORS = dict(zip(
    "3C22FB 8C8590 F4F5D8 641CB0 001A11 0026B0 001B21 00E04C 50C7BF 2CFDA1 001422 3CD92B 001E4C 001FA7 001FC5 246F28".split(),
    "Apple Apple Samsung Xiaomi Google Huawei Intel Realtek TP-Link Asus Dell HP Lenovo Sony Nintendo Espressif".split()
))
VENDORS["0012C9"] = "Motorola"
PORTS = {21:'FTP',22:'SSH',23:'Telnet',53:'DNS',80:'HTTP',135:'RPC',139:'NetBIOS',443:'HTTPS',445:'SMB',548:'AFP',3306:'MySQL',3389:'RDP',5173:'Vite',5432:'PostgreSQL',8000:'HTTP alternativo',8080:'HTTP proxy',8443:'HTTPS alternativo',9100:'Impresión'}
HIGH = {21,23,445,3389}
MEDIUM = {135,139,548,3306,5173,5432,8000,8080,9100}

def network():
    iface, ip, gateway = conf.route.route("0.0.0.0")
    name = getattr(iface, "network_name", str(iface))
    for friendly, addrs in psutil.net_if_addrs().items():
        for addr in addrs:
            if addr.family == socket.AF_INET and addr.address == ip and not ip.startswith('127.'):
                lan = ipaddress.ip_network(f"{ip}/{addr.netmask}", strict=False)
                segment = ipaddress.ip_network(f"{ip}/{max(24, lan.prefixlen)}", strict=False)
                return dict(interface=friendly, adapter=name, local_ip=ip, subnet=str(lan), segment=str(segment), gateway=gateway)
    raise OSError("Interfaz IPv4 local no disponible")

def hostname(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except OSError:
        pass
    # Unicast PTR and NetBIOS node status on the discovered host only.
    try:
        ptr = ipaddress.ip_address(ip).reverse_pointer
        answer = sr1(IP(dst=ip)/UDP(sport=5353,dport=5353)/DNS(id=0,qd=DNSQR(qname=ptr,qtype="PTR",unicastresponse=1)),timeout=.35,verbose=False)
        if answer and DNS in answer:
            for rr in answer[DNS].an or []:
                if rr.type == 12:
                    return rr.rdata.decode(errors="replace").rstrip(".")
        reply = sr1(IP(dst=ip)/UDP(sport=137,dport=137)/NBNSNodeStatusRequest(),timeout=.35,verbose=False)
        if reply and NBNSNodeStatusResponse in reply:
            names = reply[NBNSNodeStatusResponse].NODE_NAME
            if names:
                return names[0].NETBIOS_NAME.decode(errors="replace").strip()
    except (OSError, ValueError, AttributeError):
        pass
    return ip

def discover(net):
    answers, _ = srp(Ether(dst="ff:ff:ff:ff:ff:ff")/ARP(pdst=net["segment"]),iface=net["adapter"],timeout=1.6,verbose=False)
    hosts = {a.psrc:(a.hwsrc.upper(), max(.01,(a.time-q.sent_time)*1000)) for q,a in answers if ARP in a and ipaddress.ip_address(a.psrc) in ipaddress.ip_network(net["segment"])}
    if not any(ip != net["local_ip"] for ip in hosts):
        return []
    hosts[net["local_ip"]] = (get_if_hwaddr(net["adapter"]).upper(),0)
    def identify(item):
        ip,(mac,ms) = item
        if ip != net["local_ip"]:
            packet = IP(dst=ip)/ICMP()
            resp = sr1(packet,timeout=.45,verbose=False)
            if resp and resp.haslayer(ICMP) and resp[ICMP].type == 0:
                ms = (resp.time-packet.sent_time)*1000 if packet.sent_time else ms
        vendor = VENDORS.get(mac.replace(":","")[:6],"Desconocido")
        kind = "ROUTER" if ip == net["gateway"] else "PC" if ip == net["local_ip"] else "UNKNOWN"
        return dict(mac_address=mac,current_ip=ip,hostname=hostname(ip),vendor=vendor,device_type=kind,last_latency_ms=round(max(0,ms),2))
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        return list(pool.map(identify,hosts.items()))

def scan_ports(ip, net):
    if ipaddress.ip_address(ip) not in ipaddress.ip_network(net["segment"]):
        raise ValueError("Equipo fuera del segmento activo")
    def probe(port):
        try:
            with socket.create_connection((ip,port),timeout=.35):
                return port
        except OSError:
            return None
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        return [p for p in pool.map(probe,PORTS) if p]
