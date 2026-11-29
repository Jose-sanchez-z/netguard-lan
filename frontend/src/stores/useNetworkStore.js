import { defineStore } from "pinia";
import { api } from "../services/api";
let timer,
  socket,
  generation = 0;
export const useNetworkStore = defineStore("network", {
  state: () => ({
    net: {},
    devices: [],
    dns: [],
    alerts: [],
    ports: [],
    selected: null,
    live: false,
    busy: false,
    error: "",
  }),
  getters: {
    online: (s) => s.devices.filter((d) => d.is_online),
    unread: (s) => s.alerts.filter((a) => !a.is_read),
    avg() {
      return this.online.length
        ? (
            this.online.reduce((n, d) => n + d.last_latency_ms, 0) /
            this.online.length
          ).toFixed(1)
        : "—";
    },
  },
  actions: {
    async refresh() {
      const seq = ++generation;
      try {
        const [net, devices, dns, alerts, ports] = await Promise.all(
          ["network/status", "devices", "dns", "alerts", "ports"].map((p) =>
            api(p),
          ),
        );
        if (seq === generation)
          Object.assign(this, { net, devices, dns, alerts, ports });
      } catch (e) {
        this.error = e.message;
      }
    },
    connect() {
      socket = new WebSocket(
        (location.protocol === "https:" ? "wss://" : "ws://") +
          location.host +
          "/ws/live",
      );
      socket.onopen = () => {
        this.live = true;
        this.refresh();
      };
      socket.onmessage = () => {
        clearTimeout(timer);
        timer = setTimeout(() => {
          this.refresh();
          if (this.selected) this.open(this.selected.mac_address);
        }, 100);
      };
      socket.onclose = () => {
        this.live = false;
        setTimeout(() => this.connect(), 2500);
      };
    },
    async action(path, data, method = "POST") {
      if (this.busy) return;
      this.busy = true;
      this.error = "";
      try {
        const result = await api(path, method, data);
        await this.refresh();
        return result;
      } catch (e) {
        this.error = e.message;
      } finally {
        this.busy = false;
      }
    },
    async open(mac) {
      const prev = this.selected;
      try {
        const d = await api("devices/" + mac);
        if (this.selected === prev) this.selected = d;
      } catch (e) {
        this.error = e.message;
      }
    },
  },
});
