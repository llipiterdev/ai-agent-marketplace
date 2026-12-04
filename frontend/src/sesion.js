// Estado de la sesión en el navegador. Se guarda en localStorage para que
// sobreviva a la recarga de la página.
import { reactive } from "vue";
import { api } from "./api";

function leerGuardado() {
  try {
    return JSON.parse(localStorage.getItem("usuario"));
  } catch {
    return null;
  }
}

export const sesion = reactive({
  usuario: leerGuardado(),

  iniciar(usuario) {
    this.usuario = usuario;
    localStorage.setItem("usuario", JSON.stringify(usuario));
  },

  limpiar() {
    this.usuario = null;
    localStorage.removeItem("usuario");
  },

  async salir() {
    await api("/auth/salir", { metodo: "POST" }).catch(() => {});
    this.limpiar();
  },

  // Pregunta al backend si la sesión guardada sigue siendo válida.
  async verificar() {
    if (!this.usuario) return;
    try {
      this.iniciar((await api("/auth/yo")).usuario);
    } catch (e) {
      if (e.estado === 401) this.limpiar();
    }
  },

  activa() {
    return this.usuario !== null;
  },
});
