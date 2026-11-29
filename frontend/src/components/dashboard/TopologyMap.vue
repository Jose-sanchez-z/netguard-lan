<script setup>
import { computed, ref } from "vue";
import {
  Workflow,
  Router,
  Monitor,
  Smartphone,
  Tv,
  Gamepad2,
  Cpu,
  Maximize,
  Minus,
  Plus,
  Radio,
} from "lucide-vue-next";
import { useNetworkStore } from "../../stores/useNetworkStore";
const n = useNetworkStore(),
  zoom = ref(1),
  expanded = ref(false);
const gateway = computed(() =>
  n.devices.find((d) => d.current_ip === n.net.gateway),
);
const nodes = computed(() => {
  const all = n.devices.filter((d) => d !== gateway.value);
  return all.map((d, i) => {
    const a = -Math.PI / 2 + (2 * Math.PI * i) / all.length;
    return { d, x: 320 + Math.sin(a) * 218, y: 151 + Math.cos(a) * 95 };
  });
});
function icon(d) {
  if (d.hostname.includes("TV")) return Tv;
  if (d.hostname.includes("Switch")) return Gamepad2;
  return (
    { PC: Monitor, MOBILE: Smartphone, IOT: Cpu, ROUTER: Router }[
      d.device_type
    ] || Radio
  );
}
function color(d) {
  return !d.is_online
    ? "#64748b"
    : d.last_latency_ms > 30
      ? "#f59e0b"
      : "#10b981";
}
</script>
<template>
  <section class="panel topology" :class="{ expanded }">
    <div class="panelhead">
      <Workflow />
      <h2>Topología de red</h2>
      <span class="livepill"
        ><i class="dot"></i>{{ n.live ? "En vivo" : "Sin conexión" }}</span
      ><button
        class="iconbtn right"
        aria-label="Alternar vista ampliada"
        @click="expanded = !expanded"
      >
        <Maximize :size="15" />
      </button>
    </div>
    <div class="map">
      <span class="maptag">IPv4 <b>/</b> LAN</span
      ><svg
        role="group"
        aria-label="Mapa de dispositivos"
        :viewBox="'0 0 640 306'"
      >
        <g
          :transform="
            'translate(320 151) scale(' + zoom + ') translate(-320 -151)'
          "
        >
          <circle
            v-for="r in [59, 98, 140]"
            :key="r"
            cx="320"
            cy="151"
            :r="r"
            fill="none"
            stroke="#263338"
            stroke-dasharray="3 6"
          />
          <g v-for="o in nodes" :key="o.d.mac_address">
            <line
              x1="320"
              y1="151"
              :x2="o.x"
              :y2="o.y"
              :stroke="color(o.d)"
              opacity=".5"
              :stroke-dasharray="o.d.is_online ? '' : '4 5'"
            />
            <circle v-if="o.d.is_online" r="2" :fill="color(o.d)">
              <animateMotion
                :path="'M320 151 L' + o.x + ' ' + o.y"
                dur="4s"
                repeatCount="indefinite"
              />
            </circle>
          </g>
          <g
            v-for="o in nodes"
            :key="o.d.mac_address"
            class="node"
            role="button"
            tabindex="0"
            @click="n.open(o.d.mac_address)"
            @keydown.enter="n.open(o.d.mac_address)"
            :transform="'translate(' + o.x + ' ' + o.y + ')'"
          >
            <rect
              x="-19"
              y="-19"
              width="38"
              height="38"
              rx="10"
              fill="#142127"
              stroke="#31504d"
            />
            <component
              :is="icon(o.d)"
              x="-10"
              y="-10"
              :size="20"
              color="#c3ded6"
            />
            <circle
              cx="16"
              cy="-15"
              r="4"
              :fill="color(o.d)"
              stroke="#0e171a"
              stroke-width="2"
            />
            <text y="34">{{ o.d.custom_alias || o.d.hostname }}</text>
            <text class="ip" y="47">{{ o.d.current_ip }}</text>
          </g>
          <g
            transform="translate(320 151)"
            class="node"
            tabindex="0"
            role="button"
            @click="gateway && n.open(gateway.mac_address)"
            @keydown.enter="gateway && n.open(gateway.mac_address)"
          >
            <circle r="38" fill="#10b981" opacity=".07" />
            <rect
              x="-25"
              y="-25"
              width="50"
              height="50"
              rx="13"
              fill="#10342d"
              stroke="#10b981"
            />
            <Router x="-14" y="-14" :size="28" color="#43e8ad" />
            <text y="41">{{ gateway?.custom_alias || "Gateway" }}</text>
            <text class="ip" y="54">{{ n.net.gateway }}</text>
          </g>
        </g>
      </svg>
      <div class="zooms">
        <button
          aria-label="Reducir zoom"
          @click="zoom = Math.max(0.6, zoom - 0.2)"
        >
          <Minus /></button
        ><button
          aria-label="Ampliar zoom"
          @click="zoom = Math.min(2, zoom + 0.2)"
        >
          <Plus />
        </button>
      </div>
    </div>
    <div class="legend">
      <span><i class="dot"></i>En línea</span
      ><span><i class="dot amber"></i>Latencia alta</span
      ><span><i class="dot off"></i>Desconectado</span>
    </div>
  </section>
</template>
