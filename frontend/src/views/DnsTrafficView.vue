<script setup>
import { computed, ref } from "vue";
import { Radio, LockKeyhole, ChartBar } from "lucide-vue-next";
import { Bar } from "vue-chartjs";
import {
  Chart,
  CategoryScale,
  LinearScale,
  BarElement,
  Tooltip,
} from "chart.js";
import Table from "../components/traffic/DnsMonitorTable.vue";
import { useNetworkStore } from "../stores/useNetworkStore";
Chart.register(CategoryScale, LinearScale, BarElement, Tooltip);
const n = useNetworkStore(),
  search = ref(""),
  ip = ref("");
const names = computed(() =>
  Object.fromEntries(
    n.devices.map((d) => [d.mac_address, d.custom_alias || d.hostname]),
  ),
);
const filtered = computed(() =>
  n.dns.filter(
    (q) =>
      (!ip.value || q.source_ip === ip.value) &&
      q.domain.toLowerCase().includes(search.value.toLowerCase()),
  ),
);
const data = computed(() => {
  const counts = new Map();
  for (const q of filtered.value)
    counts.set(q.domain, (counts.get(q.domain) || 0) + 1);
  const top = [...counts].sort((a, b) => b[1] - a[1]).slice(0, 10);
  return {
    labels: top.map((x) => x[0]),
    datasets: [
      {
        label: "Consultas",
        data: top.map((x) => x[1]),
        backgroundColor: "#10b981",
        borderRadius: 4,
        maxBarThickness: 12,
      },
    ],
  };
});
</script>
<template>
  <div class="heading">
    <div>
      <div class="eyebrow"><span class="shortline"></span>TRÁFICO DE RED</div>
      <h1>Monitor DNS</h1>
      <p>Consultas recientes por equipo y dominio.</p>
    </div>
    <button
      class="secondary"
      :disabled="n.busy"
      @click="n.action('dns/toggle', { enabled: !n.net.dns })"
    >
      <i class="switch" :class="{ on: n.net.dns }"></i>Captura
      {{ n.net.dns ? "activa" : "pausada" }}
    </button>
  </div>
  <div class="notice">
    <LockKeyhole /><span
      >Solo se observan consultas DNS en claro por UDP/53 visibles desde esta
      interfaz. HTTPS cifra el contenido y DoH/DoT cifran las consultas.
      {{
        n.net.mode === "lab"
          ? "En laboratorio, las consultas son simuladas."
          : ""
      }}</span
    >
  </div>
  <section class="panel">
    <div class="panelhead">
      <ChartBar />
      <h2>Dominios más consultados</h2>
    </div>
    <div class="chart">
      <Bar
        :data="data"
        :options="{
          indexAxis: 'y',
          maintainAspectRatio: false,
          scales: { x: { ticks: { precision: 0 } } },
        }"
      />
    </div>
  </section>
  <section class="panel">
    <div class="panelhead">
      <Radio />
      <h2>Consultas recientes</h2>
      <span class="count">{{ filtered.length }}</span>
    </div>
    <div class="tools">
      <input v-model="search" placeholder="Buscar dominio" /><select
        v-model="ip"
        aria-label="Dispositivo"
      >
        <option value="">Todos los equipos</option>
        <option
          v-for="addr in [
            ...new Set([
              ...n.devices.map((d) => d.current_ip),
              ...n.dns.map((q) => q.source_ip),
            ]),
          ]"
          :value="addr"
        >
          {{
            n.devices.find((d) => d.current_ip === addr)?.custom_alias ||
            n.devices.find((d) => d.current_ip === addr)?.hostname
          }}
          · {{ addr }}
        </option>
      </select>
    </div>
    <Table :items="filtered" :names="names" />
  </section>
</template>
