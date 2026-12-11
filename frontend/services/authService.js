/**
 * Módulo de autenticación (authService.js)
 * Gestiona el inicio de sesión, cierre de sesión y obtención del perfil
 * del usuario autenticado contra la app `accounts` del backend en Django.
 */
import { apiRequest, clearSession, setToken } from "./api.js";

/**
 * Envía las credenciales al endpoint de login, almacena el token
 * de sesión y guarda los datos básicos del usuario en localStorage.
 */
export async function loginUser(username, password) {
  const data = await apiRequest("/accounts/login/", {
    method: "POST",
    body: { username, password },
  });
  setToken(data.token);
  localStorage.setItem("mecadesk_user", JSON.stringify(data.user));
  return data.user;
}

/**
 * Invalida el token en el servidor y limpia la sesión local
 * incluso si la petición de red falla.
 */
export async function logoutUser() {
  try {
    await apiRequest("/accounts/logout/", { method: "POST" });
  } finally {
    clearSession();
  }
}

/**
 * Consulta la información del usuario actualmente autenticado
 * utilizando el token activo en las cabeceras HTTP.
 */
export async function getCurrentUser() {
  return await apiRequest("/accounts/me/");
}