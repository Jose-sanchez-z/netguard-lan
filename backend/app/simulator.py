from random import choice, uniform
from .network_scanner import VENDORS

NETWORK = dict(interface="LAN virtual", local_ip="192.168.1.12",subnet="192.168.1.0/24",segment="192.168.1.0/24",gateway="192.168.1.1")
SAMPLES = [
    ("50C7BF",1,"Router principal","ROUTER",2,[53,80,443]),
    ("3C22FB",12,"MacBook Pro","PC",8,[22]),
    ("8C8590",24,"iPhone 15","MOBILE",14,[]),
    ("001FA7",35,"Smart TV","IOT",22,[8000]),
    ("001B21",42,"PC escritorio","PC",6,[445,3389]),
    ("246F28",56,"Sensor IoT","IOT",38,[80]),
    ("F4F5D8",67,"Galaxy S23","MOBILE",16,[]),
    ("001FC5",78,"Nintendo Switch","IOT",19,[])
]

def devices():
    rows = []
    for prefix,end,name,kind,ms,_ in SAMPLES:
        mac = ":".join([prefix[:2],prefix[2:4],prefix[4:],"A2","C0",f"{end:02X}"])
        rows.append(dict(mac_address=mac,current_ip=f"192.168.1.{end}",hostname=name,vendor=VENDORS[prefix],device_type=kind,last_latency_ms=round(ms*uniform(.85,1.15),1)))
    return rows

def ports(ip):
    return next(row[-1] for row in SAMPLES if int(ip.split(".")[-1]) == row[1])

def query():
    d = choice(devices())
    return (d['current_ip'],d['mac_address'],choice(["api.github.com","youtube.com","time.apple.com","connectivitycheck.gstatic.com","pool.ntp.org","spotify.com"]),choice(["A","AAAA"]))
