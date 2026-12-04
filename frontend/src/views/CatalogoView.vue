<script setup>
import { computed, onMounted, ref } from "vue";
import { api } from "@/api";
import { sesion } from "@/sesion";

const agentes = ref([]);
const categorias = ref([]);
const categoria = ref("");
const error = ref("");
const puedeEjecutar = sesion.usuario.rol !== "admin";
const prompts = ref({});
const resultados = ref({});
const ejecutando = ref(null);

async function ejecutar(agente) {
  if (!confirm(`Se cobrarán ${agente.precio} USD. ¿Continuar?`)) return;
  ejecutando.value = agente.id;
  resultados.value[agente.id] = null;
  try {
    const datos = await api(`/agentes/${agente.id}/ejecutar`, { metodo: "POST", cuerpo: { prompt: prompts.value[agente.id] || "" } });
    resultados.value[agente.id] = { ok: true, texto: datos.resultado };
  } catch (e) {
    resultados.value[agente.id] = { ok: false, texto: e.message };
  }
  ejecutando.value = null;
}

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
          <form v-if="puedeEjecutar" class="mt-2" @submit.prevent="ejecutar(a)">
            <textarea v-model="prompts[a.id]" class="form-control mb-2" rows="2" maxlength="2000" placeholder="Escriba su prompt" :aria-label="`Prompt para ${a.nombre}`"></textarea>
            <button class="btn btn-dark btn-sm" :disabled="ejecutando !== null">
              {{ ejecutando === a.id ? "Ejecutando..." : "Ejecutar" }}
            </button>
          </form>
          <div v-if="resultados[a.id]" class="alert mt-2 mb-0 py-2" :class="resultados[a.id].ok ? 'alert-success' : 'alert-danger'">
            {{ resultados[a.id].texto }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
