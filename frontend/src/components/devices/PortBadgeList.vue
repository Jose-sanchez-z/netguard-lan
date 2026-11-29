<script setup>
defineProps({ ports: Array });
</script>
<template>
  <div class="badges">
    <span v-for="p in ports" :key="p.port" class="badge" :class="p.risk_level"
      >{{ p.port }} / {{ p.service_name }}</span
    ><small v-if="!ports.length">Sin puertos abiertos registrados.</small>
  </div>
</template>
