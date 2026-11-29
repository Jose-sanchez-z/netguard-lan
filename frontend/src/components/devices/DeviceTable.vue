<script setup>
import {
  Router,
  Monitor,
  Smartphone,
  Cpu,
  Box,
  Copy,
  ScanLine,
} from "lucide-vue-next";
import { useNetworkStore } from "../../stores/useNetworkStore";
import { time } from "../../services/api";
defineProps({ items: Array, compact: Boolean });
const n = useNetworkStore();
const icons = {
  ROUTER: Router,
  PC: Monitor,
  MOBILE: Smartphone,
  IOT: Cpu,
  UNKNOWN: Box,
};
async function copy(value) {
  try {
    await navigator.clipboard.writeText(value);
  } catch {
    n.error = "No se pudo copiar la MAC al portapapeles.";
  }
}
</script>
<template>
  <div class="scroll">
    <table>
      <thead>
        <tr>
          <th>Dispositivo</th>
          <th>Dirección IP</th>
          <th v-if="!compact">Dirección MAC</th>
          <th>Fabricante</th>
          <th>Estado</th>
          <th>Latencia</th>
          <th v-if="!compact">Última vez visto</th>
          <th v-if="!compact">Auditar</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="d in items" :key="d.mac_address">
          <td>
            <button class="device" @click="n.open(d.mac_address)">
              <span class="devicon"
                ><component :is="icons[d.device_type]" :size="17" /></span
              >{{ d.custom_alias || d.hostname }}
            </button>
          </td>
          <td>
            <code>{{ d.current_ip }}</code>
          </td>
          <td v-if="!compact">
            <button class="copy" @click="copy(d.mac_address)">
              <code>{{ d.mac_address }}</code
              ><Copy :size="12" />
            </button>
          </td>
          <td>{{ d.vendor }}</td>
          <td>
            <span class="state" :class="{ offline: !d.is_online }"
              ><i class="dot" :class="{ off: !d.is_online }"></i
              >{{ d.is_online ? "En línea" : "Desconectado" }}</span
            >
          </td>
          <td>
            <code>{{ d.is_online ? d.last_latency_ms + " ms" : "—" }}</code>
          </td>
          <td v-if="!compact">{{ time(d.last_seen) }}</td>
          <td v-if="!compact">
            <button
              class="iconbtn"
              aria-label="Auditar puertos"
              :disabled="!d.is_online || n.busy"
              @click="
                n
                  .action('devices/' + d.mac_address + '/scan-ports')
                  .then((r) => {
                    if (r) n.selected = r;
                  })
              "
            >
              <ScanLine :size="16" />
            </button>
          </td>
        </tr>
      </tbody>
    </table>
    <p class="empty" v-if="!items.length">Sin dispositivos que coincidan.</p>
  </div>
</template>
