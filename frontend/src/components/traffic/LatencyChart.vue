<script setup>
import { computed } from "vue";
import { Line } from "vue-chartjs";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Filler,
} from "chart.js";
import { time } from "../../services/api";
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Filler,
);
const p = defineProps({ history: Array });
const data = computed(() => {
  const h = [...p.history].reverse();
  return {
    labels: h.map((r) => time(r.recorded_at)),
    datasets: [
      {
        label: "Latencia (ms)",
        data: h.map((r) => r.latency_ms),
        borderColor: "#10b981",
        backgroundColor: "#10b98122",
        fill: true,
        tension: 0.3,
      },
    ],
  };
});
const options = {
  maintainAspectRatio: false,
  scales: { x: { ticks: { maxTicksLimit: 4 } }, y: { beginAtZero: true } },
};
</script>
<template>
  <div style="height: 150px"><Line :data="data" :options="options" /></div>
</template>
