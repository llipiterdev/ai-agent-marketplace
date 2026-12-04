<script setup>
import { onMounted, ref } from "vue";
import { api } from "@/api";

const vacio = () => ({ nombre: "", descripcion: "", categoria: "", modelo: "", precio: "", endpoint_prueba: "" });
const formulario = ref(vacio());
const agentes = ref([]);
const categorias = ref([]);
const modelos = ref([]);
const mensaje = ref("");
const error = ref("");

async function cargar() {
  agentes.value = (await api("/agentes/mios")).agentes;
}

async function publicar() {
  mensaje.value = "";
  error.value = "";
  try {
    mensaje.value = (await api("/agentes", { metodo: "POST", cuerpo: formulario.value })).mensaje;
    formulario.value = vacio();
    await cargar();
  } catch (e) {
    error.value = e.message;
  }
}

onMounted(async () => {
  try {
    await cargar();
    const datos = await api("/agentes/modelos");
    modelos.value = datos.modelos;
    categorias.value = datos.categorias;
  } catch (e) {
    error.value = e.message;
  }
});
</script>

<template>
  <div class="col-lg-8">
    <h1 class="h3 mb-3">Publicar un agente</h1>
    <form @submit.prevent="publicar">
      <input v-model="formulario.nombre" class="form-control mb-2" placeholder="Nombre" maxlength="80" />
      <textarea v-model="formulario.descripcion" class="form-control mb-2" placeholder="Descripción" rows="3" maxlength="500"></textarea>
      <select v-model="formulario.categoria" class="form-select mb-2" aria-label="Categoría">
        <option value="" disabled>Categoría</option>
        <option v-for="c in categorias" :key="c" :value="c">{{ c }}</option>
      </select>
      <select v-model="formulario.modelo" class="form-select mb-2" aria-label="Modelo">
        <option value="" disabled>Modelo de lenguaje</option>
        <option v-for="m in modelos" :key="m" :value="m">{{ m }}</option>
      </select>
      <input v-model="formulario.precio" type="number" step="0.01" min="0.01" class="form-control mb-2" placeholder="Precio por ejecución (USD)" />
      <input v-model="formulario.endpoint_prueba" class="form-control mb-2" placeholder="Endpoint de prueba (https://...)" maxlength="255" />
      <div v-if="mensaje" class="alert alert-success py-2">{{ mensaje }}</div>
      <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
      <button class="btn btn-dark">Publicar</button>
    </form>

    <h2 class="h5 mt-4">Mis agentes</h2>
    <p v-if="!agentes.length" class="text-secondary">Todavía no ha publicado agentes.</p>
    <ul class="list-group mb-4">
      <li v-for="a in agentes" :key="a.id" class="list-group-item d-flex justify-content-between">
        <span>{{ a.nombre }} · {{ a.precio }} USD</span>
        <span class="badge text-bg-secondary">{{ a.estado }}</span>
      </li>
    </ul>
  </div>
</template>
