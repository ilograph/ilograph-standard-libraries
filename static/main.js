// small client helpers (currently index.html uses inline scripts).
// Kept for future extension.

export async function postJson(url, data){
  const r = await fetch(url, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(data)})
  return r.json()
}
