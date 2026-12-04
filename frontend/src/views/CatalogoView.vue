<script setup>
import { computed, onMounted, ref } from "vue";
import { api } from "@/api";

const agentes = ref([]);
const categorias = ref([]);
const categoria = ref("");
const error = ref("");

const filtrados = computed(() => agentes.value.filter((a) => !categoria.value || a.categoria === categoria.value));

onMounted(async () => {
  try {
    const datos = await api("/agentes");
    agentes.value = datos.agentes;
    categorias.value = datos.categorias;
  } catch (e) {
    error.value = e.message;
  }
});
</script>

<template>
  <h1 class="h3 mb-3">Catálogo de agentes</h1>
  <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
  <select v-model="categoria" class="form-select w-auto mb-3" aria-label="Categoría">
    <option value="">Todas las categorías</option>
    <option v-for="c in categorias" :key="c" :value="c">{{ c }}</option>
  </select>
  <p v-if="!filtrados.length" class="text-secondary">No hay agentes disponibles.</p>
  <div class="row g-3">
    <div v-for="a in filtrados" :key="a.id" class="col-md-6">
      <div class="card h-100">
        <div class="card-body">
          <h2 class="h5">{{ a.nombre }} <span class="badge text-bg-secondary">{{ a.categoria }}</span></h2>
          <p>{{ a.descripcion }}</p>
          <p class="small mb-1">Autor: {{ a.autor }} · Modelo: {{ a.modelo }}</p>
          <p class="small mb-1">Endpoint de prueba: <code>{{ a.endpoint_prueba }}</code></p>
          <strong>{{ a.precio }} USD por ejecución</strong>
        </div>
      </div>
    </div>
  </div>
</template>
