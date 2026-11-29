<script setup>
import {
  Radar,
  FlaskConical,
  Layers,
  ArrowUpRight,
  Radio,
} from "lucide-vue-next";
import Kpis from "../components/dashboard/NetworkKpiCards.vue";
import Topology from "../components/dashboard/TopologyMap.vue";
import Alerts from "../components/dashboard/AlertsFeed.vue";
import DeviceTable from "../components/devices/DeviceTable.vue";
import { useNetworkStore } from "../stores/useNetworkStore";
import { time } from "../services/api";
const n = useNetworkStore();
</script>
<template>
  <div class="heading">
    <div>
      <div class="eyebrow"><span class="shortline"></span>MONITOR DE RED</div>
      <h1>Panel general</h1>
      <p>Visibilidad en tiempo real de tu red local.</p>
    </div>
    <button
      class="primary"
      :disabled="n.busy"
      @click="n.action('network/scan')"
    >
      <Radar :class="{ spin: n.busy }" />
      {{ n.busy ? "Procesando…" : "Escanear red ahora" }}
    </button>
  </div>
  <div class="scanbar">
    <span
      v-if="n.net.mode"
      class="mode"
      :title="
        n.net.mode === 'lab'
          ? 'MODO LABORATORIO (SIN PERMISOS ROOT o sin equipos visibles)'
          : 'MODO ESCANEO REAL'
      "
      ><component :is="n.net.mode === 'lab' ? FlaskConical : Radio" />{{
        n.net.mode === "lab" ? "MODO LABORATORIO" : "MODO ESCANEO REAL"
      }}</span
    ><span class="scan-time"
      >Último escaneo <code>{{ time(n.net.last_scan) }}</code></span
    ><button
      class="switchlabel right"
      :disabled="n.busy"
      @click="n.action('network/auto', { enabled: !n.net.auto })"
    >
      <i class="switch" :class="{ on: n.net.auto }"></i>Autoescaneo
      <code>30 s</code>
    </button>
  </div>
  <Kpis />
  <div class="split"><Topology /><Alerts /></div>
  <section class="panel">
    <div class="panelhead">
      <Layers />
      <h2>Dispositivos de la red</h2>
      <span class="count">{{ n.devices.length }}</span
      ><router-link class="textlink right" to="/devices"
        >Ver inventario <ArrowUpRight :size="14"
      /></router-link>
    </div>
    <DeviceTable :items="n.devices.slice(0, 5)" compact />
  </section>
</template>
