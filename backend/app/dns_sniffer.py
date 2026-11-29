from scapy.all import AsyncSniffer, DNS, DNSQR, Ether, IP, UDP

class Monitor:
    def __init__(self):
        self.worker = None

    def start(self, iface, callback):
        from threading import Event
        ready = Event()
        def handle(p):
            if IP in p and UDP in p and p[UDP].dport == 53 and DNS in p and p[DNS].qr == 0 and DNSQR in p:
                q = p[DNSQR]
                callback((p[IP].src,p[Ether].src.upper() if Ether in p else "",q.qname.decode(errors="replace").rstrip("."),{1:"A",28:"AAAA",12:"PTR",15:"MX",16:"TXT"}.get(q.qtype,str(q.qtype))))
        worker = AsyncSniffer(iface=iface,store=False,lfilter=lambda p: UDP in p and p[UDP].dport==53,prn=handle,started_callback=ready.set)
        worker.start()
        if not ready.wait(3):
            if worker.running:
                worker.stop()
            raise OSError("La captura DNS no pudo abrir la interfaz")
        self.worker = worker

    def stop(self):
        if self.worker and self.worker.running:
            self.worker.stop()
        self.worker = None
