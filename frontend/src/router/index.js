import { createRouter, createWebHistory } from "vue-router";
import { sesion } from "@/sesion";
import InicioView from "@/views/InicioView.vue";
import IngresarView from "@/views/IngresarView.vue";
import RegistroView from "@/views/RegistroView.vue";
import PanelView from "@/views/PanelView.vue";
import DirectorioView from "@/views/DirectorioView.vue";
import AdminView from "@/views/AdminView.vue";
import CatalogoView from "@/views/CatalogoView.vue";
import MisAgentesView from "@/views/MisAgentesView.vue";
import HistorialView from "@/views/HistorialView.vue";
import ProgramadasView from "@/views/ProgramadasView.vue";
import TransferenciasView from "@/views/TransferenciasView.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "inicio", component: InicioView },
    { path: "/ingresar", name: "ingresar", component: IngresarView },
    { path: "/registro", name: "registro", component: RegistroView },
    { path: "/directorio", name: "directorio", component: DirectorioView },
    { path: "/panel", name: "panel", component: PanelView, meta: { requiereSesion: true } },
    { path: "/catalogo", name: "catalogo", component: CatalogoView, meta: { requiereSesion: true } },
    { path: "/mis-agentes", name: "mis-agentes", component: MisAgentesView, meta: { requiereSesion: true, roles: ["desarrollador"] } },
    { path: "/historial", name: "historial", component: HistorialView, meta: { requiereSesion: true, roles: ["desarrollador", "empresa"] } },
    { path: "/programadas", name: "programadas", component: ProgramadasView, meta: { requiereSesion: true, roles: ["desarrollador", "empresa"] } },
    { path: "/transferencias", name: "transferencias", component: TransferenciasView, meta: { requiereSesion: true, roles: ["desarrollador", "empresa"] } },
    // El backend vuelve a comprobar el rol en cada petición.
    { path: "/admin", name: "admin", component: AdminView, meta: { requiereSesion: true, roles: ["admin"] } },
  ],
});

router.beforeEach((destino) => {
  if (!destino.meta.requiereSesion) return true;
  if (!sesion.activa()) return { name: "ingresar" };
  if (destino.meta.roles && !destino.meta.roles.includes(sesion.usuario.rol)) return { name: "inicio" };
  return true;
});

export default router;
