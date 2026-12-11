/**
 * Controlador principal de la interfaz de MecaDesk (main.js)
 * Conecta el DOM del frontend con las APIs REST de Django (`accounts` y `workshop`),
 * gestionando el estado de sesión y las operaciones CRUD de clientes, vehículos y órdenes.
 */
import { apiRequest, getToken } from "./services/api.js";
import { getCurrentUser, loginUser, logoutUser } from "./services/authService.js";

// Referencias a secciones y elementos de autenticación
const loginSection = document.getElementById("login-section");
const appSection = document.getElementById("app-section");
const loginForm = document.getElementById("login-form");
const loginError = document.getElementById("login-error");
const userInfo = document.getElementById("user-info");
const ordersTbody = document.getElementById("orders-tbody");

// Referencias a formularios y selectores dinámicos del taller
const clienteForm = document.getElementById("cliente-form");
const vehiculoForm = document.getElementById("vehiculo-form");
const ordenForm = document.getElementById("orden-form");
const vehClienteSelect = document.getElementById("veh-cliente");
const ordVehiculoSelect = document.getElementById("ord-vehiculo");

/** Muestra mensajes de confirmación o error en pantalla. */
function setFeedback(el, message, isError = false) {
  el.textContent = message;
  el.className = isError ? "error" : "ok";
}

/** Extrae y formatea errores de validación devueltos por Django REST Framework. */
function formatApiError(err, fallback = "No se pudo completar la operación.") {
  if (!err?.data) return fallback;
  if (typeof err.data === "string") return err.data;
  if (err.data.detail) return err.data.detail;
  const firstKey = Object.keys(err.data)[0];
  if (firstKey && Array.isArray(err.data[firstKey])) {
    return `${firstKey}: ${err.data[firstKey][0]}`;
  }
  return fallback;
}

/** Normaliza respuestas paginadas ({ results: [...] }) o arreglos directos de la API. */
function extractList(data) {
  return Array.isArray(data) ? data : (data?.results || []);
}

/** Obtiene los clientes registrados (GET /workshop/clientes/) y puebla el selector de vehículos. */
async function loadClientesSelect() {
  try {
    const data = await apiRequest("/workshop/clientes/");
    const clientes = extractList(data);
    vehClienteSelect.innerHTML =
      '<option value="">Selecciona un cliente...</option>' +
      clientes
        .map((c) => `<option value="${c.id}">${c.nombre} (${c.identificacion})</option>`)
        .join("");
  } catch (err) {
    console.error("FALLO loadClientesSelect:", err);
    vehClienteSelect.innerHTML = '<option value="">Error al cargar clientes</option>';
  }
}

/** Obtiene los vehículos registrados (GET /workshop/vehiculos/) y puebla el selector de órdenes. */
async function loadVehiculosSelect() {
  try {
    const data = await apiRequest("/workshop/vehiculos/");
    const vehiculos = extractList(data);
    ordVehiculoSelect.innerHTML =
      '<option value="">Selecciona un vehículo...</option>' +
      vehiculos
        .map((v) => `<option value="${v.id}">${v.placa} - ${v.marca} ${v.modelo}</option>`)
        .join("");
  } catch (err) {
    console.error("FALLO loadVehiculosSelect:", err);
    ordVehiculoSelect.innerHTML = '<option value="">Error al cargar vehículos</option>';
  }
}

/** Consulta las órdenes de servicio (GET /workshop/ordenes/) y renderiza la tabla principal. */
async function loadOrders() {
  ordersTbody.innerHTML = "<tr><td colspan='5'>Cargando...</td></tr>";
  try {
    const data = await apiRequest("/workshop/ordenes/");
    const ordenes = extractList(data);
    if (!ordenes.length) {
      ordersTbody.innerHTML = "<tr><td colspan='5'>No hay órdenes registradas.</td></tr>";
      return;
    }
    ordersTbody.innerHTML = ordenes
      .map(
        (o) => `
        <tr>
          <td>${o.id}</td>
          <td>${o.vehiculo_placa}</td>
          <td>${o.diagnostico}</td>
          <td>${o.estado_display}</td>
          <td>$${o.costo_mano_obra}</td>
        </tr>`
      )
      .join("");
  } catch (err) {
    console.error("FALLO loadOrders:", err);
    ordersTbody.innerHTML = "<tr><td colspan='5'>Error al cargar órdenes.</td></tr>";
  }
}

/** Sincroniza en paralelo clientes, vehículos y órdenes tras iniciar sesión. */
async function refreshWorkshopData() {
  await Promise.all([loadClientesSelect(), loadVehiculosSelect(), loadOrders()]);
}

/** Muestra el panel principal de la aplicación y carga los datos del taller. */
async function showApp(user) {
  loginSection.classList.add("hidden");
  appSection.classList.remove("hidden");
  userInfo.textContent = `Usuario: ${user.username} | Rol: ${user.role_display}`;
  await refreshWorkshopData();
}

/** Alterna la vista hacia el formulario de inicio de sesión. */
function showLogin() {
  appSection.classList.add("hidden");
  loginSection.classList.remove("hidden");
}

// Evento de envío del formulario de autenticación
loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  loginError.textContent = "";
  const username = document.getElementById("username").value.trim();
  const password = document.getElementById("password").value;

  try {
    const user = await loginUser(username, password);
    await showApp(user);
  } catch (err) {
    loginError.textContent = err?.data?.non_field_errors?.[0] || "Error de autenticación.";
  }
});

// Evento de creación de nuevo cliente (POST /workshop/clientes/)
clienteForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const msgEl = document.getElementById("cli-msg");
  msgEl.textContent = "";
  try {
    await apiRequest("/workshop/clientes/", {
      method: "POST",
      body: {
        nombre: document.getElementById("cli-nombre").value.trim(),
        identificacion: document.getElementById("cli-identificacion").value.trim(),
        telefono: document.getElementById("cli-telefono").value.trim() || null,
        email: document.getElementById("cli-email").value.trim() || null,
      },
    });
    clienteForm.reset();
    setFeedback(msgEl, "Cliente registrado.");
    await loadClientesSelect();
  } catch (err) {
    setFeedback(msgEl, formatApiError(err), true);
  }
});

// Evento de registro de nuevo vehículo asociado a un cliente (POST /workshop/vehiculos/)
vehiculoForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const msgEl = document.getElementById("veh-msg");
  msgEl.textContent = "";
  try {
    await apiRequest("/workshop/vehiculos/", {
      method: "POST",
      body: {
        cliente: Number(vehClienteSelect.value),
        placa: document.getElementById("veh-placa").value.trim().toUpperCase(),
        marca: document.getElementById("veh-marca").value.trim(),
        modelo: document.getElementById("veh-modelo").value.trim(),
        anio: Number(document.getElementById("veh-anio").value),
      },
    });
    vehiculoForm.reset();
    setFeedback(msgEl, "Vehículo registrado.");
    await loadVehiculosSelect();
  } catch (err) {
    setFeedback(msgEl, formatApiError(err), true);
  }
});

// Evento de creación de orden de servicio (POST /workshop/ordenes/)
ordenForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const msgEl = document.getElementById("ord-msg");
  msgEl.textContent = "";
  try {
    await apiRequest("/workshop/ordenes/", {
      method: "POST",
      body: {
        vehiculo: Number(ordVehiculoSelect.value),
        diagnostico: document.getElementById("ord-diagnostico").value.trim(),
        estado: document.getElementById("ord-estado").value,
        costo_mano_obra: document.getElementById("ord-costo").value,
      },
    });
    ordenForm.reset();
    document.getElementById("ord-costo").value = "0.00";
    setFeedback(msgEl, "Orden creada.");
    await loadOrders();
  } catch (err) {
    setFeedback(msgEl, formatApiError(err), true);
  }
});

// Cierre de sesión y recarga manual de órdenes
document.getElementById("logout-btn").addEventListener("click", async () => {
  await logoutUser();
  showLogin();
});

document.getElementById("reload-orders-btn").addEventListener("click", loadOrders);

// Inicialización: verifica si existe un token válido al cargar la página
(async () => {
  if (!getToken()) return showLogin();
  try {
    const user = await getCurrentUser();
    await showApp(user);
  } catch {
    showLogin();
  }
})();