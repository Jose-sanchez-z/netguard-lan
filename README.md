# NETPULSE LAN

Monitor local de redes IPv4 con inventario persistente, mapa interactivo, latencia histórica, auditoría TCP bajo demanda y registro de consultas DNS. El backend usa FastAPI, Scapy, psutil y SQLite. La interfaz usa Vue 3, Pinia, Vite, Tailwind CSS y Chart.js.

## Inicio en Windows 10

Instala Python 3.11 o posterior, Node.js 22 LTS o posterior con npm y, para descubrimiento real de capa 2, [Npcap](https://npcap.com/#download). Abre PowerShell en la raíz del repositorio. Si Npcap está configurado para restringir la captura a administradores, inicia la terminal del backend como administrador.

En la primera terminal ejecuta:

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

En una segunda terminal, desde la raíz:

```powershell
cd frontend
npm ci
npm run dev
```

Abre **http://localhost:5173**. Vite indica el puerto efectivo si el predeterminado está ocupado. El navegador accede a la API y al WebSocket a través del proxy de Vite. La documentación interactiva de FastAPI está en **http://127.0.0.1:8000/docs**.

## Inicio en Ubuntu Server

Necesitas Python 3.11+ con soporte para entornos virtuales y Node.js 22+ con npm. En Ubuntu 24.04 puedes preparar las dependencias de Python y captura con:

```bash
sudo apt update
sudo apt install python3 python3-venv libpcap0.8t64
python3 --version
node --version
```

Desde la raíz del repositorio, instala las dependencias en un entorno virtual. Para el descubrimiento y la captura reales, inicia el backend con permisos de raw sockets:

```bash
cd backend
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
sudo .venv/bin/uvicorn main:app --host 127.0.0.1
```

Si ya tienes permisos de captura, puedes usar `.venv/bin/uvicorn main:app --reload` para desarrollo. En una **segunda terminal**, desde la raíz:

```bash
cd frontend
npm ci
npm run dev
```

En un servidor sin escritorio, abre un túnel desde tu PC con `ssh -L 5173:127.0.0.1:5173 usuario@servidor` y visita **http://127.0.0.1:5173** en tu navegador. El escaneo observa la red del servidor. En VirtualBox selecciona **Configuración → Red → Adaptador puente** y elige la interfaz física conectada a la LAN. El modo NAT suele mostrar únicamente el segmento virtual.

## Modos de ejecución

Al arrancar, el backend identifica la interfaz asociada a la ruta por defecto y realiza un descubrimiento ARP. Si la subred es mayor que un /24, recorre el /24 que contiene la IP local. Usa ICMP para la latencia cuando el equipo responde y conserva la medición ARP como alternativa. La fase ARP tiene una ventana de respuesta de 1,6 segundos. La duración total también depende del número de equipos y de la resolución de nombres.

Si el descubrimiento inicial falla o no ve otros equipos, el panel indica **MODO LABORATORIO**. Este modo genera ocho dispositivos, consultas y respuestas de auditoría simuladas. Para forzarlo, inicia el backend sin privilegios con uno de estos comandos desde `backend/`:

```bash
# Linux
NETPULSE_MODE=lab .venv/bin/uvicorn main:app --reload
```

```powershell
# Windows PowerShell
$env:NETPULSE_MODE = "lab"
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Para volver al descubrimiento automático, elimina la variable o asígnale `auto` y reinicia el backend. Cada instancia debe usar un solo proceso Uvicorn para mantener un único ciclo de escaneo y captura.

## Uso

- **Panel general.** Consulta los equipos en línea, la subred, la latencia media y las alertas pendientes. Selecciona un nodo para abrir su ficha. Puedes iniciar un escaneo o pausar el ciclo automático de 30 segundos.
- **Dispositivos.** Busca por IP, MAC, alias o fabricante y filtra por conexión o confianza. En la ficha puedes cambiar el alias, elegir un icono, revisar la latencia e inspeccionar los cambios de IP. Marcar el equipo como confiable da por leídas sus alertas de descubrimiento.
- **Tráfico DNS.** Activa la captura para registrar consultas UDP/53 visibles en la interfaz. Filtra por dispositivo y dominio. La tabla y los diez dominios más frecuentes usan las últimas 500 consultas. En una LAN conmutada, la interfaz suele ver solo parte del tráfico de otros equipos. DoH y DoT cifran las consultas y HTTPS cifra el contenido.
- **Auditoría.** Audita los servicios de un equipo del inventario o de todos los equipos en línea. NETPULSE comprueba los 18 puertos enumerados en la especificación y muestra el servicio, el riesgo asignado y su mitigación. Los resultados describen la última auditoría completada de cada equipo.

## Datos y comprobaciones

El backend crea automáticamente `backend/database/netpulse.db` para la red real y `backend/database/laboratorio.db` para la simulación. Las bases conservan alias, confianza, historial de conexiones, últimas auditorías, DNS y alertas entre reinicios. Puedes elegir otro directorio escribible con `NETPULSE_DATA_DIR`. Usa el mismo usuario y directorio de datos entre ejecuciones de un mismo modo.

Con ambos servicios activos, abre el panel, selecciona un dispositivo y edita su alias. Al recargar debe conservar el cambio. Desde **Auditoría**, ejecuta una auditoría y abre el detalle del equipo desde el resultado. En laboratorio, el PC de escritorio expone SMB y RDP simulados.

Para comprobar el empaquetado de producción:

```bash
cd frontend
npm ci
npm run build
```

El resultado se escribe en `frontend/dist/`. Para servirlo con otro servidor HTTP, configura la navegación de Vue Router para devolver `index.html` en las rutas de la interfaz y reenvía `/api/` y `/ws/` al backend, incluyendo la actualización de conexión WebSocket. Los comandos de desarrollo mantienen ambos servicios en loopback. La aplicación está diseñada para uso local y carece de autenticación multiusuario.
