<script setup>
import { MonitorSmartphone, Network, Activity, Bell } from "lucide-vue-next";
import { useNetworkStore } from "../../stores/useNetworkStore";
const n = useNetworkStore();
</script>
<template>
  <div class="kpis">
    <article class="kpi mint">
      <label><MonitorSmartphone />Dispositivos en línea</label
      ><strong
        >{{ n.online.length }} <small>/ {{ n.devices.length }}</small></strong
      >
      <footer><i class="dot"></i> Equipos conectados</footer>
    </article>
    <article class="kpi cyan">
      <label><Network />Subred activa</label
      ><strong class="subnet">{{ n.net.subnet || "—" }}</strong>
      <footer>
        Gateway <code>{{ n.net.gateway || "—" }}</code>
      </footer>
    </article>
    <article class="kpi cyan">
      <label><Activity />Latencia media</label
      ><strong>{{ n.avg }} <small>ms</small></strong>
      <footer>
        <i class="dot" :class="{ amber: n.avg > 30 }"></i
        >{{ n.avg > 30 ? "Latencia elevada" : "Promedio de la red" }}
      </footer>
    </article>
    <article class="kpi gold">
      <label><Bell />Alertas sin leer</label
      ><strong>{{ n.unread.length }}</strong>
      <footer>
        <i class="dot amber"></i
        >{{ n.unread.length ? "Pendientes de revisión" : "Todo revisado" }}
      </footer>
    </article>
  </div>
</template>
