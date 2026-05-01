// ═══════════════════════════════════════════════════════════
// ALUMNI SERVICE — CRUD + Coverage Calculator
// Semua nama kolom mengacu pada konstanta C di supabaseClient
// ═══════════════════════════════════════════════════════════

const BATCH = 1000;

// ── Fetch semua data (batch agar tidak kena limit) ──────────
async function fetchAll(onProgress) {
  let all = [], from = 0, more = true;
  while (more) {
    const { data, error } = await sb
      .from("alumni")
      .select(SELECT_ALL)
      .order("id", { ascending: true })
      .range(from, from + BATCH - 1);
    if (error) throw error;
    if (data?.length) {
      all = all.concat(data);
      from += BATCH;
      more = data.length === BATCH;
      onProgress?.(all.length);
    } else { more = false; }
  }
  return all;
}

// ── Count total ─────────────────────────────────────────────
async function countAll() {
  const { count, error } = await sb
    .from("alumni").select("id", { count: "exact", head: true });
  return error ? 0 : count;
}

// ── INSERT ──────────────────────────────────────────────────
async function insertAlumni(row) {
  return sb.from("alumni").insert([row]);
}

// ── UPDATE by id ────────────────────────────────────────────
async function updateAlumni(id, row) {
  return sb.from("alumni").update(row).eq("id", id);
}

// ── UPDATE by nama (untuk form update massal) ───────────────
async function updateByNama(nama, row) {
  return sb.from("alumni").update(row).ilike(C.nama, nama);
}

// ── DELETE ──────────────────────────────────────────────────
async function deleteAlumni(id) {
  return sb.from("alumni").delete().eq("id", id);
}


