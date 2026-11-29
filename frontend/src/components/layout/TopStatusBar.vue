<script setup>
import { ref, onMounted, onUnmounted } from "vue";
import { PanelsTopLeft, ChevronRight, Clock3 } from "lucide-vue-next";
import { useNetworkStore } from "../../stores/useNetworkStore";
const n = useNetworkStore(),
  clock = ref("");
let id;
function tick() {
  clock.value = new Date().toLocaleTimeString("es-CO", { hour12: false });
}
onMounted(() => {
  tick();
  id = setInterval(tick, 1000);
});
onUnmounted(() => clearInterval(id));
</script>
<template>
  <header class="bar">
    <PanelsTopLeft :size="16" /><span>Consola</span
    ><ChevronRight :size="12" /><b>{{ $route.name }}</b>
    <div class="bar-end">
      <span class="mode" v-if="$route.path !== '/' && n.net.mode === 'lab'"
        >LABORATORIO</span
      ><i class="dot" :class="{ off: !n.live }"></i
      >{{ n.live ? "Sistema en línea" : "Conectando"
      }}<span class="clock"><Clock3 :size="13" />{{ clock }}</span>
    </div>
  </header>
</template>
