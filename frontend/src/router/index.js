import { createRouter, createWebHistory } from "vue-router";
import Dashboard from "../views/DashboardView.vue";
import Devices from "../views/DevicesView.vue";
import DNS from "../views/DnsTrafficView.vue";
import Audit from "../views/SecurityAuditView.vue";
export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", component: Dashboard, name: "Panel general" },
    { path: "/devices", component: Devices, name: "Dispositivos" },
    { path: "/dns", component: DNS, name: "Tráfico DNS" },
    { path: "/audit", component: Audit, name: "Auditoría" },
    { path: "/:pathMatch(.*)*", redirect: "/" },
  ],
});
