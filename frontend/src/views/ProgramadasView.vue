<script setup>
import { onMounted, onUnmounted, ref } from "vue";
import { api } from "@/api";

const vacio = () => ({ agente_id: "", prompt: "", tipo: "recurrente", cada: "hora", umbral: "" });
const formulario = ref(vacio());
const agentes = ref([]);
const programaciones = ref([]);
const intervalos = ref({});
const mensaje = ref("");
const error = ref("");
let reloj = null;

async function cargar() {
  const datos = await api("/programadas");
  programaciones.value = datos.programaciones;
  intervalos.value = datos.intervalos;
}

function describir(p) {
  if (p.tipo === "condicional") return `Cuando el saldo supere ${p.umbral} USD`;
  const nombre = Object.keys(intervalos.value).find((k) => intervalos.value[k] === p.intervalo);
  return `Cada ${nombre}`;
}

async function accion(funcion) {
  mensaje.value = "";
  error.value = "";
  try {
    const datos = await funcion();
    mensaje.value = datos.mensaje;
    await cargar();
    return true;
  } catch (e) {
    error.value = e.message;
    return false;
  }
}

async function crear() {
  if (await accion(() => api("/programadas", { metodo: "POST", cuerpo: formulario.value }))) formulario.value = vacio();
}
const alternar = (p) => accion(() => api(`/programadas/${p.id}/estado`, { metodo: "POST", cuerpo: { activa: !p.activa } }));
const eliminar = (p) => accion(() => api(`/programadas/${p.id}`, { metodo: "DELETE" }));

onMounted(async () => {
  try {
    agentes.value = (await api("/agentes")).agentes;
    await cargar();
  } catch (e) {
    error.value = e.message;
  }
  // Se actualiza sola para ver lo que va haciendo el robot
  reloj = setInterval(() => cargar().catch(() => {}), 5000);
});
onUnmounted(() => clearInterval(reloj));
</script>

<template>
  <h1 class="h3 mb-3">Ejecuciones programadas</h1>
  <form class="col-lg-8" @submit.prevent="crear">
    <select v-model="formulario.agente_id" class="form-select mb-2" aria-label="Agente">
      <option value="" disabled>Agente</option>
      <option v-for="a in agentes" :key="a.id" :value="a.id">{{ a.nombre }} ({{ a.precio }} USD)</option>
    </select>
    <textarea v-model="formulario.prompt" class="form-control mb-2" rows="2" maxlength="2000" placeholder="Prompt de entrada"></textarea>
    <select v-model="formulario.tipo" class="form-select mb-2" aria-label="Tipo">
      <option value="recurrente">Recurrente</option>
      <option value="condicional">Condicional (según el saldo)</option>
    </select>
    <select v-if="formulario.tipo === 'recurrente'" v-model="formulario.cada" class="form-select mb-2" aria-label="Repetir cada">
      <option v-for="(segundos, nombre) in intervalos" :key="nombre" :value="nombre">Cada {{ nombre }}</option>
    </select>
    <input v-else v-model="formulario.umbral" type="number" step="0.01" min="0.01" class="form-control mb-2" placeholder="Ejecutar cuando el saldo supere (USD)" />
    <div v-if="mensaje" class="alert alert-success py-2">{{ mensaje }}</div>
    <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
    <button class="btn btn-dark">Programar</button>
  </form>

  <h2 class="h5 mt-4">Mis programaciones</h2>
  <p v-if="!programaciones.length" class="text-secondary">No tiene ejecuciones programadas.</p>
  <table v-else class="table table-sm">
    <thead><tr><th>Agente</th><th>Condición</th><th>Prompt</th><th>Último resultado</th><th></th></tr></thead>
    <tbody>
      <tr v-for="p in programaciones" :key="p.id">
        <td>{{ p.agente }}</td>
        <td>{{ describir(p) }}</td>
        <td class="small">{{ p.prompt }}</td>
        <td class="small">{{ p.ultimo_resultado || "Sin ejecutar" }}</td>
        <td class="text-end text-nowrap">
          <button class="btn btn-outline-dark btn-sm me-1" @click="alternar(p)">{{ p.activa ? "Pausar" : "Activar" }}</button>
          <button class="btn btn-outline-danger btn-sm" @click="eliminar(p)">Eliminar</button>
        </td>
      </tr>
    </tbody>
  </table>
</template>
