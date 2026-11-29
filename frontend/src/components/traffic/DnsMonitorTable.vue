<script setup>
import { time } from "../../services/api";
defineProps({ items: Array, names: Object });
</script>
<template>
  <div class="scroll">
    <table>
      <thead>
        <tr>
          <th>Hora</th>
          <th>Dispositivo</th>
          <th>Dirección IP</th>
          <th>Dominio</th>
          <th>Tipo</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="q in items" :key="q.id">
          <td>{{ time(q.queried_at) }}</td>
          <td>{{ names[q.mac_address] || "Desconocido" }}</td>
          <td>
            <code>{{ q.source_ip }}</code>
          </td>
          <td>{{ q.domain }}</td>
          <td>{{ q.query_type }}</td>
        </tr>
      </tbody>
    </table>
    <p class="empty" v-if="!items.length">Sin consultas para esta selección.</p>
  </div>
</template>
