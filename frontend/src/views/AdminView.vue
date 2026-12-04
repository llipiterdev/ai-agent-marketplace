<script setup>
import { onMounted, ref } from "vue";
import { api } from "@/api";

const solicitudes = ref([]);
const agentes = ref([]);
const mensaje = ref("");
const error = ref("");

async function cargar() {
  try {
    solicitudes.value = (await api("/admin/solicitudes")).solicitudes;
    agentes.value = (await api("/agentes/pendientes")).agentes;
  } catch (e) {
    error.value = e.message;
  }
}

async function resolver(id, accion) {
  mensaje.value = "";
  error.value = "";
  try {
    mensaje.value = (await api(`/admin/solicitudes/${id}/${accion}`, { metodo: "POST" })).mensaje;
  } catch (e) {
    error.value = e.message;
  }
  await cargar();
}

async function resolverAgente(id, accion) {
  mensaje.value = "";
  error.value = "";
  try {
    mensaje.value = (await api(`/agentes/${id}/${accion}`, { metodo: "POST" })).mensaje;
  } catch (e) {
    error.value = e.message;
  }
  await cargar();
}

onMounted(cargar);
</script>

<template>
  <h1 class="h3 mb-3">Solicitudes de activación</h1>
  <div v-if="mensaje" class="alert alert-success py-2">{{ mensaje }}</div>
  <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
  <p v-if="!solicitudes.length" class="text-secondary">No hay solicitudes pendientes.</p>
  <div v-for="s in solicitudes" :key="s.id" class="card mb-3">
    <div class="card-body">
      <h2 class="h5">{{ s.nombre }} <span class="badge text-bg-secondary">{{ s.rol }}</span></h2>
      <p class="mb-1">{{ s.email }}</p>
      <p class="mb-1">{{ s.descripcion || "Sin descripción" }}</p>
      <p v-if="s.referido_por" class="small text-secondary">Referido por {{ s.referido_por }}</p>
      <button class="btn btn-success btn-sm me-2" @click="resolver(s.id, 'aprobar')">Aprobar</button>
      <button class="btn btn-outline-danger btn-sm" @click="resolver(s.id, 'rechazar')">Rechazar</button>
    </div>
  </div>

  <h1 class="h3 mt-4 mb-3">Agentes por aprobar</h1>
  <p v-if="!agentes.length" class="text-secondary">No hay agentes pendientes.</p>
  <div v-for="a in agentes" :key="a.id" class="card mb-3">
    <div class="card-body">
      <h2 class="h5">{{ a.nombre }} <span class="badge text-bg-secondary">{{ a.categoria }}</span></h2>
      <p class="mb-1">{{ a.descripcion }}</p>
      <p class="small mb-1">Autor: {{ a.autor }} · {{ a.modelo }} · {{ a.precio }} USD</p>
      <p class="small">Endpoint de prueba: <code>{{ a.endpoint_prueba }}</code></p>
      <button class="btn btn-success btn-sm me-2" @click="resolverAgente(a.id, 'aprobar')">Aprobar</button>
      <button class="btn btn-outline-danger btn-sm" @click="resolverAgente(a.id, 'rechazar')">Rechazar</button>
    </div>
  </div>
</template>
