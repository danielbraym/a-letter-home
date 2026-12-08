/* Cloudflare Pages Function (reference, NOT deployed).  POST /api/contact
   Only used if Daniel chooses Cloudflare Pages. Needs, in HIS Cloudflare account:
     RESEND_API_KEY (Resend free tier) and CONTACT_TO (destination address).
   Without them it answers 503 and the page falls back to mailto. */
export async function onRequestPost({ request, env }) {
  const f = Object.fromEntries(await request.formData());
  if (f["bot-field"]) return json(400, { ok: false });
  if (!f.name || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email || "") || !f.message || !f.consent) return json(400, { ok: false, error: "invalid" });
  if (!env.RESEND_API_KEY || !env.CONTACT_TO) return json(503, { ok: false, error: "not configured" });
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST", headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ from: "A Letter Home <site@aletterhomegen.com>", to: env.CONTACT_TO, reply_to: f.email,
      subject: `A Letter Home · ${f["form-name"] || "contact"} · ${f.name}`,
      text: `Name: ${f.name}\nEmail: ${f.email}\nBranch: ${f.branch || "-"}\nLang: ${f.lang}\n\n${f.message}` })
  });
  return json(r.ok ? 200 : 502, { ok: r.ok });
}
const json = (s, o) => new Response(JSON.stringify(o), { status: s, headers: { "Content-Type": "application/json" } });
