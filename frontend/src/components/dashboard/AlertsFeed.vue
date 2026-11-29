<script setup>
import { Bell, CheckCheck, TriangleAlert, ShieldAlert } from "lucide-vue-next";
import { useNetworkStore } from "../../stores/useNetworkStore";
import { time } from "../../services/api";
const n = useNetworkStore();
</script>
<template>
  <section class="panel">
    <div class="panelhead">
      <Bell />
      <h2>Alertas recientes</h2>
      <span class="count">{{ n.unread.length }}</span
      ><button
        class="iconbtn right"
        title="Marcar todas como leídas"
        aria-label="Marcar todas como leídas"
        :disabled="!n.unread.length || n.busy"
        @click="n.action('alerts/read-all')"
      >
        <CheckCheck :size="16" />
      </button>
    </div>
    <div class="feed">
      <button
        v-for="a in n.alerts"
        :key="a.id"
        @click="n.open(a.mac_address)"
        :class="{ read: a.is_read }"
      >
        <span class="alerticon" :class="{ red: a.severity === 'CRITICAL' }"
          ><component
            :is="a.severity === 'CRITICAL' ? ShieldAlert : TriangleAlert"
            :size="15"
        /></span>
        <div>
          <strong>{{
            a.severity === "CRITICAL" ? a.title : "Nuevo dispositivo detectado"
          }}</strong>
          <p>{{ a.description.split(" · ").slice(0, 2).join(" · ") }}</p>
          <small>{{ time(a.created_at) }}</small>
        </div>
      </button>
      <p v-if="!n.alerts.length" class="empty">Sin alertas registradas.</p>
    </div>
  </section>
</template>
