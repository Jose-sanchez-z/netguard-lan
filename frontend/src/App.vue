<script setup>
import { onMounted } from "vue";
import Sidebar from "./components/layout/Sidebar.vue";
import TopStatusBar from "./components/layout/TopStatusBar.vue";
import Drawer from "./components/devices/DeviceDetailDrawer.vue";
import { useNetworkStore } from "./stores/useNetworkStore";
const n = useNetworkStore();
onMounted(() => {
  n.refresh();
  n.connect();
});
</script>
<template>
  <Sidebar />
  <main>
    <TopStatusBar />
    <div class="content">
      <div v-if="n.error" role="alert" class="error">
        {{ n.error }} <button @click="n.error = ''">Cerrar</button>
      </div>
      <router-view />
    </div>
  </main>
  <Drawer v-if="n.selected" />
</template>
