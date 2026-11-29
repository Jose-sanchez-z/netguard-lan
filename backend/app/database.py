import os
import sqlite3
from contextlib import contextmanager, closing
from datetime import datetime, timezone
from pathlib import Path
from .network_scanner import PORTS, HIGH, MEDIUM

ROOT = Path(os.getenv("NETPULSE_DATA_DIR", Path(__file__).resolve().parents[1] / "database"))
path = ROOT / "netpulse.db"

def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")

@contextmanager
def session():
    with closing(sqlite3.connect(path, timeout=10)) as con:
        con.row_factory = sqlite3.Row
        with con:
            yield con

def init(lab):
    global path
    ROOT.mkdir(parents=True,exist_ok=True)
    path = ROOT / ("laboratorio.db" if lab else "netpulse.db")
    with session() as c:
        c.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS devices(mac_address TEXT PRIMARY KEY,current_ip TEXT,hostname TEXT,vendor TEXT,custom_alias TEXT DEFAULT '',device_type TEXT,is_trusted BOOLEAN DEFAULT 0,is_online BOOLEAN DEFAULT 1,last_latency_ms REAL,first_seen DATETIME,last_seen DATETIME);
        CREATE TABLE IF NOT EXISTS connection_logs(id INTEGER PRIMARY KEY,mac_address TEXT,ip_address TEXT,latency_ms REAL,status TEXT,recorded_at DATETIME);
        CREATE INDEX IF NOT EXISTS logs_mac ON connection_logs(mac_address,id);
        CREATE TABLE IF NOT EXISTS open_ports(id INTEGER PRIMARY KEY,mac_address TEXT,port INTEGER,service_name TEXT,risk_level TEXT,scanned_at DATETIME);
        CREATE TABLE IF NOT EXISTS dns_queries(id INTEGER PRIMARY KEY,source_ip TEXT,mac_address TEXT,domain TEXT,query_type TEXT,queried_at DATETIME);
        CREATE TABLE IF NOT EXISTS security_alerts(id INTEGER PRIMARY KEY,severity TEXT,title TEXT,description TEXT,mac_address TEXT,is_read BOOLEAN DEFAULT 0,created_at DATETIME);
        """)

def rows(sql,args=()):
    with session() as c:
        return [dict(r) for r in c.execute(sql,args)]

def inventory(found):
    stamp = now()
    new = []
    with session() as c:
        c.execute("BEGIN IMMEDIATE")
        old = {r["mac_address"]:r for r in c.execute("SELECT * FROM devices")}
        for d in found:
            mac = d["mac_address"]
            previous = old.pop(mac,None)
            c.execute("""INSERT INTO devices(mac_address,current_ip,hostname,vendor,device_type,last_latency_ms,first_seen,last_seen)
                VALUES(:mac_address,:current_ip,:hostname,:vendor,:device_type,:last_latency_ms,:stamp,:stamp)
                ON CONFLICT(mac_address) DO UPDATE SET current_ip=excluded.current_ip,hostname=excluded.hostname,vendor=excluded.vendor,
                last_latency_ms=excluded.last_latency_ms,last_seen=excluded.last_seen,is_online=1""",{**d,"stamp":stamp})
            c.execute("INSERT INTO connection_logs VALUES(NULL,?,?,?,'ONLINE',?)",(mac,d["current_ip"],d["last_latency_ms"],stamp))
            if not previous:
                new.append(mac)
                c.execute("INSERT INTO security_alerts VALUES(NULL,'WARNING',?,?,?,?,?)",("Nuevo dispositivo detectado en la red",f"{d['hostname']} · {d['current_ip']} · {mac} · {d['vendor']}",mac,0,stamp))
        for mac,d in old.items():
            if d["is_online"]:
                c.execute("UPDATE devices SET is_online=0 WHERE mac_address=?",(mac,))
                c.execute("INSERT INTO connection_logs VALUES(NULL,?,?,NULL,'OFFLINE',?)",(mac,d["current_ip"],stamp))
    return new

def save_ports(mac, ports):
    stamp = now()
    with session() as c:
        c.execute("BEGIN IMMEDIATE")
        prev = {r[0] for r in c.execute("SELECT port FROM open_ports WHERE mac_address=?",(mac,))}
        c.execute("DELETE FROM open_ports WHERE mac_address=?",(mac,))
        for port in ports:
            risk = "HIGH" if port in HIGH else "MEDIUM" if port in MEDIUM else "LOW"
            c.execute("INSERT INTO open_ports VALUES(NULL,?,?,?,?,?)",(mac,port,PORTS[port],risk,stamp))
            if risk == "HIGH" and port not in prev:
                c.execute("INSERT INTO security_alerts VALUES(NULL,'CRITICAL',?,?,?,0,?)",("Puerto de riesgo abierto",f"{PORTS[port]} · TCP {port}",mac,stamp))

def record_dns(data):
    with session() as c:
        c.execute("INSERT INTO dns_queries VALUES(NULL,?,?,?,?,?)",(*data,now()))

def update(mac, data):
    with session() as c:
        for field in ("custom_alias","device_type","is_trusted"):
            if field in data:
                c.execute(f"UPDATE devices SET {field}=? WHERE mac_address=?",(data[field],mac))
        if data.get("is_trusted"):
            c.execute("UPDATE security_alerts SET is_read=1 WHERE mac_address=? AND title='Nuevo dispositivo detectado en la red'",(mac,))
