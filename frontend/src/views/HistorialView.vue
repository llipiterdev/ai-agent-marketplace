<script setup>
import { onMounted, ref } from "vue";
import { api } from "@/api";

const ejecuciones = ref([]);
const error = ref("");

onMounted(async () => {
  try {
    ejecuciones.value = (await api("/ejecuciones")).ejecuciones;
  } catch (e) {
    error.value = e.message;
  }
});
</script>

<template>
  <h1 class="h3 mb-3">Historial de ejecuciones</h1>
  <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
  <p v-if="!ejecuciones.length" class="text-secondary">Todavía no ha ejecutado agentes.</p>
  <table v-else class="table table-sm">
    <thead>
      <tr><th>Fecha</th><th>Agente</th><th>Origen</th><th>Estado</th><th class="text-end">USD</th><th>Resultado</th></tr>
    </thead>
    <tbody>
      <tr v-for="e in ejecuciones" :key="e.id">
        <td>{{ new Date(e.creado_en).toLocaleString() }}</td>
        <td>{{ e.agente }}</td>
        <td>{{ e.origen }}</td>
        <td>{{ e.estado }}</td>
        <td class="text-end">{{ e.costo }}</td>
        <td class="small">{{ e.resumen }}</td>
      </tr>
    </tbody>
  </table>
</template>
