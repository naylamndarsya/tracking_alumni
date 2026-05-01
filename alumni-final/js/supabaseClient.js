// ═══════════════════════════════════════════════════
// SUPABASE CONFIG
// Project: ppcvnanxajlueszgbdmu
// ═══════════════════════════════════════════════════
const SUPABASE_URL = "https://ppcvnanxajlueszgbdmu.supabase.co";
const SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBwY3ZuYW54YWpsdWVzemdiZG11Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzMzNTIyNTUsImV4cCI6MjA4ODkyODI1NX0.dMnBSHRvorviN6KwniXvx58MpcbEjyykNSNZEKev4Ns";

const sb = window.supabase.createClient(SUPABASE_URL, SUPABASE_KEY);

// ── KOLOM SUPABASE (PERSIS sama dengan nama di DB) ──────────
// Gunakan konstanta ini agar tidak typo di mana-mana
const C = {
  id:         "id",
  nama:       "Nama Lulusan",
  nim:        "NIM",
  tahunMasuk: "Tahun Masuk",
  tglLulus:   "Tanggal Lulus",
  fakultas:   "Fakultas",
  prodi:      "Program Studi",
  tempat:     "Tempat_Bekerja",
  posisi:     "Posisi",
  alamat:     "Alamat_Bekerja",
  sosmedKerja:"Sosial_Media_Tempat_Bekerja",
  status:     "Status",
  linkedin:   "Linkedin",
  instagram:  "Instagram",
  facebook:   "Facebook",
  tiktok:     "Tiktok",
  email:      "Email",
  noHp:       "No_HP",
  jenis:      "Jenis_Pekerjaan",
};

// SELECT string — semua kolom, pakai double-quote karena ada spasi
const SELECT_ALL = `id,"Nama Lulusan","NIM","Tahun Masuk","Tanggal Lulus","Fakultas","Program Studi","Tempat_Bekerja","Posisi","Alamat_Bekerja","Sosial_Media_Tempat_Bekerja","Status","Linkedin","Instagram","Facebook","Tiktok","Email","No_HP","Jenis_Pekerjaan"`;

// ── ROLE SYSTEM ─────────────────────────────────────
const ADMIN_EMAIL = "admin@gmail.com";
async function getUser()  { const { data:{user} } = await sb.auth.getUser(); return user; }
function  isAdmin(u)      { return u?.email === ADMIN_EMAIL; }
