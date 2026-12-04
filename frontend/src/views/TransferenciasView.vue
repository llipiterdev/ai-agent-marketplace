<script setup>
import { onMounted, ref } from "vue";
import { api } from "@/api";

const email = ref("");
const monto = ref("");
const saldo = ref(null);
const transferencias = ref([]);
const mensaje = ref("");
const error = ref("");

async function cargar() {
  saldo.value = (await api("/mi-cuenta")).saldo;
  transferencias.value = (await api("/transferencias")).transferencias;
}

async function transferir() {
  mensaje.value = "";
  error.value = "";
  if (!confirm(`¿Enviar ${monto.value} USD a ${email.value}?`)) return;
  try {
    mensaje.value = (await api("/transferencias", { metodo: "POST", cuerpo: { email: email.value, monto: monto.value } })).mensaje;
    email.value = "";
    monto.value = "";
    await cargar();
  } catch (e) {
    error.value = e.message;
  }
}

onMounted(() => cargar().catch((e) => (error.value = e.message)));
</script>

<template>
  <div class="col-lg-8">
    <h1 class="h3 mb-3">Transferencias</h1>
    <p v-if="saldo !== null">Saldo disponible: <strong>{{ saldo }} USD</strong></p>
    <form @submit.prevent="transferir">
      <input v-model="email" type="email" class="form-control mb-2" placeholder="Correo del destinatario" />
      <input v-model="monto" type="number" step="0.01" min="0.01" class="form-control mb-2" placeholder="Monto (USD)" />
      <div v-if="mensaje" class="alert alert-success py-2">{{ mensaje }}</div>
      <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
      <button class="btn btn-dark">Transferir</button>
    </form>

    <h2 class="h5 mt-4">Historial</h2>
    <p v-if="!transferencias.length" class="text-secondary">No tiene transferencias.</p>
    <table v-else class="table table-sm">
      <thead><tr><th>Fecha</th><th>Detalle</th><th class="text-end">USD</th></tr></thead>
      <tbody>
        <tr v-for="(t, i) in transferencias" :key="i">
          <td>{{ new Date(t.creado_en).toLocaleString() }}</td>
          <td>{{ t.detalle }}</td>
          <td class="text-end">{{ t.monto }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
