export async function api(path, method = "GET", data) {
  const response = await fetch("/api/" + path, {
    method,
    headers: data ? { "Content-Type": "application/json" } : {},
    body: data ? JSON.stringify(data) : undefined,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw Error(
      typeof error.detail === "string"
        ? error.detail
        : "Error de conexión (" + response.status + ")",
    );
  }
  return response.json();
}
export const time = (value) =>
  value ? new Date(value).toLocaleTimeString("es-CO", { hour12: false }) : "—";
export const date = (value) =>
  value ? new Date(value).toLocaleString("es-CO", { hour12: false }) : "—";
