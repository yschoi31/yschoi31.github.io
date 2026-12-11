// Supabase Edge Function "guestbook-admin".
// 1) notify: called by a DB trigger on each new guestbook row -> emails the owner with a manage link.
// 2) get / publish / reply / delete: called from /contact/manage/ with an HMAC token from that email.
// Secrets (Edge Functions -> Secrets): RESEND_API_KEY, OWNER_EMAIL, ADMIN_SECRET. Optional: SITE_URL, OWNER_NAME.
// Turn OFF "Verify JWT" for this function.
import { createClient } from "npm:@supabase/supabase-js@2";

const SITE = (Deno.env.get("SITE_URL") ?? "https://yschoi31.github.io").replace(/\/+$/, "");
const OWNER_EMAIL = Deno.env.get("OWNER_EMAIL") ?? "";
const OWNER_NAME = Deno.env.get("OWNER_NAME") ?? "Yuseon Choi";
const RESEND = Deno.env.get("RESEND_API_KEY") ?? "";
const SECRET = Deno.env.get("ADMIN_SECRET") ?? "";
const MAX_MAILS_PER_HOUR = 20;

function serviceKey(): string {
  const legacy = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  if (legacy) return legacy;
  try {
    const keys = JSON.parse(Deno.env.get("SUPABASE_SECRET_KEYS") ?? "{}");
    return keys.default ?? Object.values(keys)[0] ?? "";
  } catch { return ""; }
}
const db = createClient(Deno.env.get("SUPABASE_URL")!, serviceKey(), { auth: { persistSession: false } });

const CORS = {
  "Access-Control-Allow-Origin": SITE,
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Access-Control-Allow-Headers": "content-type",
};
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...CORS, "Content-Type": "application/json" } });

async function sign(id: number): Promise<string> {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(SECRET), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const mac = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(`guestbook:${id}`));
  return Array.from(new Uint8Array(mac)).map((b) => b.toString(16).padStart(2, "0")).join("");
}
async function verify(id: number, t: string): Promise<boolean> {
  if (!SECRET || !t) return false;
  const want = await sign(id);
  if (want.length !== t.length) return false;
  let diff = 0;
  for (let i = 0; i < want.length; i++) diff |= want.charCodeAt(i) ^ t.charCodeAt(i);
  return diff === 0;
}
const esc = (s: string) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]!));

async function notify(id: number) {
  const { data: row, error: dbErr } = await db.from("guestbook").select("*").eq("id", id).maybeSingle();
  if (dbErr) return json({ ok: false, error: "db: " + dbErr.message }, 500);
  if (!row || row.notified || row.is_owner) return json({ ok: true, skipped: true });

  const since = new Date(Date.now() - 3600_000).toISOString();
  const { count } = await db.from("guestbook").select("id", { count: "exact", head: true }).eq("notified", true).gte("created_at", since);
  if ((count ?? 0) > MAX_MAILS_PER_HOUR) return json({ ok: true, throttled: true });

  let parent = null;
  if (row.parent_id) parent = (await db.from("guestbook").select("name,message").eq("id", row.parent_id).maybeSingle()).data;

  const link = `${SITE}/contact/manage/?id=${id}&t=${await sign(id)}`;
  const who = `${esc(row.name)}${row.email ? ` &lt;${esc(row.email)}&gt;` : ""}`;
  const html = `
<div style="font-family:Arial,sans-serif;font-size:14px;color:#333;max-width:560px">
  <p style="margin:0 0 8px"><b>${who}</b> ${parent ? "replied" : "left a comment"} on your guestbook.</p>
  ${parent ? `<div style="border-left:3px solid #d9d9d9;padding:4px 10px;color:#7f7f7f;margin:0 0 8px">${esc(parent.name)}: ${esc(parent.message)}</div>` : ""}
  <div style="background:#f2f2f2;padding:10px 12px;border-radius:4px;white-space:pre-line">${esc(row.message)}</div>
  <p style="margin:16px 0"><a href="${link}" style="background:#0a6bd8;color:#fff;padding:8px 16px;border-radius:4px;text-decoration:none">Review &amp; reply</a></p>
  ${row.email ? `<p style="color:#7f7f7f;font-size:12px">Reply to this email to answer privately.</p>` : ""}
</div>`;

  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${RESEND}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      from: "Guestbook <onboarding@resend.dev>",
      to: [OWNER_EMAIL],
      subject: `[Guestbook] ${row.name}: ${row.message.slice(0, 50)}`,
      html,
      ...(row.email ? { reply_to: row.email } : {}),
    }),
  });
  if (!r.ok) return json({ ok: false, error: "resend: " + (await r.text()).slice(0, 300) }, 502);
  await db.from("guestbook").update({ notified: true }).eq("id", id);
  return json({ ok: true });
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
  if (req.method !== "POST") return json({ error: "method" }, 405);
  let body: Record<string, unknown>;
  try { body = await req.json(); } catch { return json({ error: "bad json" }, 400); }

  if (body.action === "health") {
    const { count, error } = await db.from("guestbook").select("id", { count: "exact", head: true });
    return json({
      db: error ? "error: " + error.message : `ok (${count} rows)`,
      service_key: serviceKey() ? "set" : "missing",
      resend_key: RESEND ? (RESEND.startsWith("re_") ? "set" : "set (unexpected format)") : "missing",
      owner_email: OWNER_EMAIL ? "set" : "missing",
      admin_secret: SECRET ? "set" : "missing",
    });
  }

  const id = Number(body.id);
  if (!Number.isInteger(id) || id <= 0) return json({ error: "bad id" }, 400);
  if (body.action === "notify") return notify(id);
  if (!(await verify(id, String(body.t ?? "")))) return json({ error: "unauthorized" }, 401);

  const { data: row } = await db.from("guestbook").select("*").eq("id", id).maybeSingle();
  if (!row) return json({ error: "not found" }, 404);

  switch (body.action) {
    case "get": {
      let parent = null;
      if (row.parent_id) parent = (await db.from("guestbook").select("name,message").eq("id", row.parent_id).maybeSingle()).data;
      const { data: replies } = await db.from("guestbook").select("name,message,approved,is_owner,created_at").eq("parent_id", id).order("created_at");
      return json({ row, parent, replies: replies ?? [] });
    }
    case "publish": {
      await db.from("guestbook").update({ approved: true }).eq("id", id);
      return json({ ok: true });
    }
    case "reply": {
      const msg = String(body.message ?? "").trim();
      if (!msg || msg.length > 2000) return json({ error: "empty" }, 400);
      await db.from("guestbook").update({ approved: true }).eq("id", id);
      const { error } = await db.from("guestbook").insert({
        parent_id: id, name: OWNER_NAME, message: msg, approved: true, is_owner: true, notified: true,
      });
      return json({ ok: !error });
    }
    case "delete": {
      await db.from("guestbook").delete().eq("id", id);
      return json({ ok: true });
    }
  }
  return json({ error: "bad action" }, 400);
});
