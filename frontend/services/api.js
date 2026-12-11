/**
 * Cliente HTTP centralizado para las APIs REST de MecaDesk (api.js)
 * Gestiona la URL base del backend, el almacenamiento local del token
 * de autenticación y el envío automático de cabeceras de seguridad.
 */
const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

/** Recupera el token de autenticación almacenado en el navegador. */
export function getToken() {
  return localStorage.getItem("mecadesk_token");
}

/** Guarda el token de sesión emitido por Django REST Framework. */
export function setToken(token) {
  localStorage.setItem("mecadesk_token", token);
}

/** Elimina el token y los datos del usuario al cerrar sesión. */
export function clearSession() {
  localStorage.removeItem("mecadesk_token");
  localStorage.removeItem("mecadesk_user");
}

/**
 * Realiza peticiones HTTP (GET, POST, PUT, DELETE) contra el backend.
 * Inyecta automáticamente la cabecera `Authorization: Token <token>` cuando existe sesión activa
 * y estandariza el manejo de respuestas JSON y errores HTTP.
 */
export async function apiRequest(endpoint, { method = "GET", body = null } = {}) {
  const token = getToken();
  const headers = {
    "Content-Type": "application/json",
  };

  // Adjunta el token de autenticación si el usuario inició sesión
  if (token) {
    headers["Authorization"] = `Token ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : null,
  });

  // Respuestas sin contenido (ej. DELETE o logout exitoso)
  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => ({}));

  // Lanza el código de estado y el detalle del error de validación del backend
  if (!response.ok) {
    throw { status: response.status, data };
  }

  return data;
}