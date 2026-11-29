import asyncio
import logging
import os
from contextlib import asynccontextmanager, suppress
from typing import Literal
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from . import database as db, network_scanner as scanner, simulator
from .dns_sniffer import Monitor

router = APIRouter()
status = dict(mode="lab", auto=True, dns=False, last_scan=None)
clients = set()
monitor = Monitor()
lock = asyncio.Lock()
dns_lock = asyncio.Lock()
log = logging.getLogger("uvicorn.error")

async def emit(event, **data):
    for ws in tuple(clients):
        try:
            await asyncio.wait_for(ws.send_json(dict(event=event,**data)),2)
        except (OSError,RuntimeError,TimeoutError):
            clients.discard(ws)

async def save_scan(found):
    new = db.inventory(found)
    status["last_scan"] = db.now()
    for mac in new:
        await emit("device.new",mac=mac)
    await emit("scan.complete")

@router.post("/api/network/scan")
async def scan():
    async with lock:
        found = simulator.devices() if status["mode"]=="lab" else await asyncio.to_thread(scanner.discover,status)
        await save_scan(found)
    return status

async def periodic():
    ticks = 0
    while True:
        await asyncio.sleep(5)
        ticks += 1
        try:
            if status["mode"]=="lab" and status["dns"]:
                await dns_event(simulator.query())
            if ticks % 6 == 0 and status["auto"]:
                await scan()
        except Exception:
            log.exception("Error en el ciclo de monitorización")

@asynccontextmanager
async def lifespan(app):
    db.init(False)
    found = []
    if os.getenv("NETPULSE_MODE","auto") != "lab":
        try:
            net = await asyncio.to_thread(scanner.network)
            found = await asyncio.to_thread(scanner.discover,net)
        except Exception as exc:
            log.warning("Descubrimiento no disponible: %s",exc)
    lab = not found
    status.update(simulator.NETWORK if lab else net)
    status.update(mode="lab" if lab else "real",auto=True,dns=lab)
    db.init(lab)
    await save_scan(found or simulator.devices())
    if lab and not db.rows("SELECT id FROM dns_queries LIMIT 1"):
        for _ in range(20):
            db.record_dns(simulator.query())
    task = asyncio.create_task(periodic())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
        monitor.stop()

@router.get("/api/network/status")
def network_status():
    return status

class Switch(BaseModel):
    enabled: bool

@router.post("/api/network/auto")
async def auto(body: Switch):
    status["auto"] = body.enabled
    await emit("settings")
    return status

@router.get("/api/devices")
def devices():
    return db.rows("SELECT * FROM devices ORDER BY is_online DESC,first_seen, rowid")

def find(mac):
    rows = db.rows("SELECT * FROM devices WHERE mac_address=?",(mac.upper(),))
    if not rows:
        raise HTTPException(404,"Equipo desconocido")
    return rows[0]

@router.get("/api/devices/{mac}")
def detail(mac:str):
    d = find(mac)
    args = (d["mac_address"],)
    return dict(**d,history=db.rows("SELECT * FROM connection_logs WHERE mac_address=? ORDER BY id DESC LIMIT 200",args),ports=db.rows("SELECT * FROM open_ports WHERE mac_address=? ORDER BY port",args))

class Edit(BaseModel):
    custom_alias: str | None = Field(None,max_length=80)
    device_type: Literal["ROUTER","PC","MOBILE","IOT","UNKNOWN"] | None = None
    is_trusted: bool | None = None

@router.patch("/api/devices/{mac}")
async def patch(mac:str,body:Edit):
    d = find(mac)
    db.update(d["mac_address"],body.model_dump(exclude_none=True))
    await emit("device.updated")
    return detail(mac)

async def probe(d):
    if not d["is_online"]:
        raise HTTPException(409,"El equipo está desconectado")
    ip = d["current_ip"]
    ports = simulator.ports(ip) if status["mode"]=="lab" else await asyncio.to_thread(scanner.scan_ports,ip,status)
    db.save_ports(d["mac_address"],ports)

@router.post("/api/devices/{mac}/scan-ports")
async def one(mac:str):
    async with lock:
        await probe(find(mac))
    await emit("ports.updated")
    return detail(mac)

@router.post("/api/network/scan-all-ports")
async def all_ports():
    async with lock:
        for d in devices():
            if d["is_online"]:
                await probe(d)
    await emit("ports.updated")
    return audit()

@router.get("/api/ports")
def audit():
    return db.rows("SELECT p.*,d.hostname,d.custom_alias,d.current_ip FROM open_ports p JOIN devices d USING(mac_address) ORDER BY CASE risk_level WHEN 'HIGH' THEN 0 WHEN 'MEDIUM' THEN 1 ELSE 2 END,port")

async def dns_event(data):
    if status["dns"]:
        db.record_dns(data)
        await emit("dns.query")

@router.post("/api/dns/toggle")
async def toggle(body:Switch):
    async with dns_lock:
        if body.enabled != status["dns"] and status["mode"] == "real":
            loop = asyncio.get_running_loop()
            try:
                if body.enabled:
                    await asyncio.to_thread(monitor.start,status["adapter"],lambda data:loop.call_soon_threadsafe(asyncio.create_task,dns_event(data)))
                else:
                    await asyncio.to_thread(monitor.stop)
            except OSError as exc:
                raise HTTPException(503,str(exc)) from exc
        status["dns"] = body.enabled
    await emit("settings")
    return status

@router.get("/api/dns")
def queries():
    return db.rows("SELECT * FROM dns_queries ORDER BY id DESC LIMIT 500")

@router.get("/api/alerts")
def alerts():
    return db.rows("SELECT * FROM security_alerts ORDER BY id DESC")

@router.post("/api/alerts/read-all")
async def read():
    with db.session() as c:
        c.execute("UPDATE security_alerts SET is_read=1 WHERE is_read=0")
    await emit("alerts.updated")
    return {"ok":True}

@router.websocket("/ws/live")
async def live(ws:WebSocket):
    await ws.accept()
    clients.add(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        clients.discard(ws)
