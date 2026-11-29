<script setup>
import { ref, watch, onMounted, onUnmounted } from "vue";
import { X, ScanLine } from "lucide-vue-next";
import { useNetworkStore } from "../../stores/useNetworkStore";
import { date } from "../../services/api";
import LatencyChart from "../traffic/LatencyChart.vue";
import Ports from "./PortBadgeList.vue";
const n = useNetworkStore(),
  alias = ref(""),
  kind = ref(""),
  trusted = ref(false),
  msg = ref("");
watch(
  () => n.selected?.mac_address,
  () => {
    const d = n.selected;
    if (d) {
      alias.value = d.custom_alias;
      kind.value = d.device_type;
      trusted.value = !!d.is_trusted;
      msg.value = "";
    }
  },
  { immediate: true },
);
function key(e) {
  if (e.key === "Escape") n.selected = null;
}
onMounted(() => window.addEventListener("keydown", key));
onUnmounted(() => window.removeEventListener("keydown", key));
async function save() {
  const mac = n.selected.mac_address;
  const d = await n.action(
    "devices/" + mac,
    {
      custom_alias: alias.value,
      device_type: kind.value,
      is_trusted: trusted.value,
    },
    "PATCH",
  );
  if (d && n.selected?.mac_address === mac) {
    n.selected = d;
    msg.value = "Cambios guardados";
  }
}
async function scan() {
  const mac = n.selected.mac_address;
  const d = await n.action("devices/" + mac + "/scan-ports");
  if (d && n.selected?.mac_address === mac) {
    n.selected = d;
    msg.value = "Auditoría finalizada";
  }
}
</script>
<template>
  <div class="overlay" @click.self="n.selected = null">
    <aside
      class="drawer"
      role="dialog"
      aria-modal="true"
      aria-label="Detalle de dispositivo"
    >
      <button
        class="iconbtn close"
        @click="n.selected = null"
        aria-label="Cerrar"
      >
        <X />
      </button>
      <div class="eyebrow">DETALLE DE DISPOSITIVO</div>
      <h2>{{ n.selected.custom_alias || n.selected.hostname }}</h2>
      <code>{{ n.selected.current_ip }} · {{ n.selected.mac_address }}</code>
      <form @submit.prevent="save">
        <label
          >Alias personalizado<input
            v-model="alias"
            maxlength="80"
            :placeholder="n.selected.hostname" /></label
        ><label
          >Tipo de equipo<select v-model="kind">
            <option
              v-for="(name, k) in {
                PC: 'PC',
                MOBILE: 'Móvil',
                IOT: 'IoT',
                ROUTER: 'Router',
                UNKNOWN: 'Desconocido',
              }"
              :value="k"
            >
              {{ name }}
            </option>
          </select></label
        ><label class="check"
          ><input type="checkbox" v-model="trusted" />Dispositivo
          confiable</label
        ><button class="primary" :disabled="n.busy">Guardar cambios</button>
      </form>
      <p role="status">{{ msg }}</p>
      <h3>Puertos abiertos</h3>
      <Ports :ports="n.selected.ports" /><button
        class="secondary"
        :disabled="n.busy || !n.selected.is_online"
        @click="scan"
      >
        <ScanLine :size="16" />Auditar equipo
      </button>
      <h3>Latencia histórica</h3>
      <LatencyChart :history="n.selected.history" />
      <h3>Historial de conexión</h3>
      <p>Primera conexión · {{ date(n.selected.first_seen) }}</p>
      <p>Última conexión · {{ date(n.selected.last_seen) }}</p>
      <div class="history" v-for="r in n.selected.history" :key="r.id">
        <small>{{ date(r.recorded_at) }}</small
        ><code>{{ r.ip_address }}</code
        >{{ r.status }}
      </div>
    </aside>
  </div>
</template>
