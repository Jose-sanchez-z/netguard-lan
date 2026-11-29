<script setup>
import { computed, ref } from "vue";
import { Search, Layers } from "lucide-vue-next";
import DeviceTable from "../components/devices/DeviceTable.vue";
import { useNetworkStore } from "../stores/useNetworkStore";
const n = useNetworkStore(),
  filter = ref("Todos"),
  q = ref("");
const filtered = computed(() =>
  n.devices.filter(
    (d) =>
      (filter.value === "Todos" ||
        (filter.value === "En línea"
          ? d.is_online
          : filter.value === "Desconectados"
            ? !d.is_online
            : !d.is_trusted)) &&
      [d.current_ip, d.mac_address, d.custom_alias, d.hostname, d.vendor]
        .join(" ")
        .toLowerCase()
        .includes(q.value.toLowerCase()),
  ),
);
</script>
<template>
  <div class="heading">
    <div>
      <div class="eyebrow"><span class="shortline"></span>INVENTARIO</div>
      <h1>Dispositivos</h1>
      <p>Equipos descubiertos y su historial de conexión.</p>
    </div>
  </div>
  <section class="panel">
    <div class="panelhead">
      <Layers />
      <h2>Inventario de red</h2>
      <span class="count">{{ filtered.length }}</span>
    </div>
    <div class="tools">
      <label class="search"
        ><Search /><input
          v-model="q"
          placeholder="Buscar IP, MAC, alias o fabricante" /></label
      ><select v-model="filter" aria-label="Estado del equipo">
        <option
          v-for="t in ['Todos', 'En línea', 'Desconectados', 'No confiables']"
        >
          {{ t }}
        </option>
      </select>
    </div>
    <DeviceTable :items="filtered" />
  </section>
</template>
