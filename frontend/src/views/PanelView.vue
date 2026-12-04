<script setup>
import { onMounted, ref } from "vue";
import { api } from "@/api";
import { sesion } from "@/sesion";

const cuenta = ref(null);
const nombre = ref("");
const mensaje = ref("");
const resultado = ref(null);
const error = ref("");
const resumen = ref(null);
const apiKeyNueva = ref("");
const esUsuario = sesion.usuario.rol !== "admin";

async function cargarResumen() {
  if (esUsuario) resumen.value = await api("/mi-cuenta");
}

async function generarApiKey() {
  if (!confirm("La API key anterior dejará de funcionar. ¿Continuar?")) return;
  error.value = "";
  try {
    apiKeyNueva.value = (await api("/mi-cuenta/api-key", { metodo: "POST" })).api_key;
    await cargarResumen();
  } catch (e) {
    error.value = e.message;
  }
}

onMounted(async () => {
  try {
    cuenta.value = (await api(`/cuentas/${sesion.usuario.id}`)).cuenta;
    nombre.value = cuenta.value.nombre;
    await cargarResumen();
  } catch (e) {
    error.value = e.message;
  }
});

async function guardarPerfil() {
  mensaje.value = "";
  error.value = "";
  try {
    cuenta.value = (await api(`/cuentas/${sesion.usuario.id}`, { metodo: "PUT", cuerpo: { nombre: nombre.value } })).cuenta;
    sesion.iniciar({ ...sesion.usuario, nombre: cuenta.value.nombre });
    mensaje.value = "Perfil actualizado.";
  } catch (e) {
    error.value = e.message;
  }
}

async function probarApiExterna() {
  error.value = "";
  resultado.value = null;
  try {
    resultado.value = await api("/ejemplo/api-externa");
  } catch (e) {
    error.value = e.message;
  }
}
</script>

<template>
  <div class="col-lg-8">
    <h1 class="h3">Panel</h1>
    <p v-if="cuenta">Bienvenido, {{ cuenta.nombre }}. Rol: <strong>{{ cuenta.rol }}</strong>.</p>

    <template v-if="resumen">
      <h2 class="h5 mt-4">Saldo: {{ resumen.saldo }} USD</h2>

      <h2 class="h5 mt-4">Referidos</h2>
      <p>Su código es <strong>{{ resumen.codigo_referido }}</strong>. Cuentas referidas activas: {{ resumen.referidos }}.</p>

      <h2 class="h5 mt-4">API key</h2>
      <p>{{ resumen.api_key_prefijo ? `Llave actual: ${resumen.api_key_prefijo}…` : "Todavía no tiene una llave." }}</p>
      <button class="btn btn-outline-dark btn-sm" @click="generarApiKey">Generar nueva API key</button>
      <div v-if="apiKeyNueva" class="alert alert-warning mt-2">
        Copie su llave, no se volverá a mostrar:<br /><code>{{ apiKeyNueva }}</code>
      </div>

      <h2 class="h5 mt-4">Movimientos</h2>
      <table class="table table-sm">
        <thead><tr><th>Fecha</th><th>Detalle</th><th class="text-end">USD</th></tr></thead>
        <tbody>
          <tr v-for="(m, i) in resumen.movimientos" :key="i">
            <td>{{ new Date(m.creado_en).toLocaleString() }}</td>
            <td>{{ m.detalle }}</td>
            <td class="text-end">{{ m.monto }}</td>
          </tr>
        </tbody>
      </table>
    </template>

    <h2 class="h5 mt-4">Mi perfil</h2>
    <form class="d-flex gap-2 mb-3" @submit.prevent="guardarPerfil">
      <input v-model="nombre" class="form-control" />
      <button class="btn btn-dark">Guardar</button>
    </form>
    <div v-if="mensaje" class="alert alert-success py-2">{{ mensaje }}</div>

    <h2 class="h5 mt-4">API externa</h2>
    <button class="btn btn-outline-dark btn-sm" @click="probarApiExterna">Probar la API externa (simulada)</button>
    <div v-if="error" class="alert alert-danger py-2 mt-3">{{ error }}</div>
    <pre v-if="resultado" class="bg-light border rounded p-3 mt-3 small">{{ JSON.stringify(resultado, null, 2) }}</pre>
  </div>
</template>
