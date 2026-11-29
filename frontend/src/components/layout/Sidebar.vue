<script setup>
import {
  Activity,
  LayoutDashboard,
  MonitorSmartphone,
  Radio,
  ShieldCheck,
  Network,
} from "lucide-vue-next";
import { useNetworkStore } from "../../stores/useNetworkStore";
const n = useNetworkStore();
const links = [
  ["/", "Panel general", LayoutDashboard],
  ["/devices", "Dispositivos", MonitorSmartphone],
  ["/dns", "Tráfico DNS", Radio],
  ["/audit", "Auditoría", ShieldCheck],
];
</script>
<template>
  <aside class="side">
    <div class="brand">
      <span class="logo"><Activity :size="23" :stroke-width="2.7" /></span
      ><span>NetPulse <small>LAN</small></span>
    </div>
    <div class="navlabel">ESPACIO DE TRABAJO</div>
    <nav>
      <router-link
        v-for="[path, title, icon] in links"
        :key="path"
        :to="path"
        :aria-label="title"
        :title="title"
        ><component :is="icon" :size="18" /><span>{{ title }}</span
        ><small v-if="path === '/devices'">{{
          n.devices.length
        }}</small></router-link
      >
    </nav>
    <div class="sidefoot">
      <Network :size="17" /><span
        >Entorno local<small>NetPulse LAN v1.0</small></span
      >
    </div>
  </aside>
</template>
