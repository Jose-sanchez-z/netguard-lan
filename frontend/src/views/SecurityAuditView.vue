<script setup>
import { ShieldCheck, ScanLine } from "lucide-vue-next";
import { useNetworkStore } from "../stores/useNetworkStore";
const n = useNetworkStore();
const risk = { HIGH: "Alto", MEDIUM: "Medio", LOW: "Bajo" };
const advice = {
  23: "Desactiva Telnet y usa SSH.",
  445: "Protege las carpetas compartidas con contraseña y limita el acceso mediante el firewall.",
  3389: "Restringe RDP a equipos de administración y exige autenticación de red.",
  21: "Sustituye FTP por SFTP.",
  3306: "Limita el acceso a la base de datos a clientes autorizados.",
  5432: "Restringe los clientes permitidos en pg_hba.conf.",
};
</script>
<template>
  <div class="heading">
    <div>
      <div class="eyebrow"><span class="shortline"></span>SEGURIDAD</div>
      <h1>Auditoría de red</h1>
      <p>Servicios TCP expuestos y medidas de mitigación.</p>
    </div>
    <button
      class="primary"
      :disabled="n.busy"
      @click="n.action('network/scan-all-ports')"
    >
      <ScanLine />{{ n.busy ? "Auditando…" : "Auditar toda la red" }}
    </button>
  </div>
  <div class="riskcards">
    <article class="kpi" v-for="(label, k) in risk">
      <label>Riesgo {{ label.toLowerCase() }}</label
      ><strong>{{ n.ports.filter((p) => p.risk_level === k).length }}</strong>
      <footer>Puertos registrados</footer>
    </article>
  </div>
  <section class="panel">
    <div class="panelhead">
      <ShieldCheck />
      <h2>Servicios detectados</h2>
    </div>
    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th>Equipo</th>
            <th>Puerto TCP</th>
            <th>Servicio</th>
            <th>Riesgo</th>
            <th>Mitigación</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in n.ports" :key="p.id">
            <td>
              <button @click="n.open(p.mac_address)">
                {{ p.custom_alias || p.hostname }}
              </button>
            </td>
            <td>
              <code>{{ p.port }}</code>
            </td>
            <td>{{ p.service_name }}</td>
            <td>
              <span class="badge" :class="p.risk_level">{{
                risk[p.risk_level]
              }}</span>
            </td>
            <td class="wrap">
              {{
                advice[p.port] ||
                "Limita el acceso a los equipos que necesitan este servicio y desactívalo si no se utiliza."
              }}
            </td>
          </tr>
        </tbody>
      </table>
      <p class="empty" v-if="!n.ports.length">
        Sin servicios registrados. Audita la red para comprobar los puertos
        abiertos.
      </p>
    </div>
  </section>
</template>
