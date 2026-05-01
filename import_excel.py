"""
╔══════════════════════════════════════════════════════════════╗
║  IMPORT EXCEL → SUPABASE — AlumniTrack Project 4            ║
╠══════════════════════════════════════════════════════════════╣
║  Mapping Excel → Supabase (nama kolom PERSIS):              ║
║    Nama Lulusan  → "Nama Lulusan"                           ║
║    NIM           → "NIM"                                    ║
║    Tahun Masuk   → "Tahun Masuk"                            ║
║    Tanggal Lulus → "Tanggal Lulus"                          ║
║    Fakultas      → "Fakultas"                               ║
║    Program Studi → "Program Studi"                          ║
║    (default)     → "Status" = 'Belum terlacak'              ║
╠══════════════════════════════════════════════════════════════╣
║  Cara pakai:                                                 ║
║    pip install openpyxl requests                             ║
║    python import_excel.py                                    ║
╚══════════════════════════════════════════════════════════════╝
"""

import openpyxl, requests, json, time, os, sys

SUPABASE_URL = "https://ppcvnanxajlueszgbdmu.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBwY3ZuYW54YWpsdWVzemdiZG11Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzMzNTIyNTUsImV4cCI6MjA4ODkyODI1NX0.dMnBSHRvorviN6KwniXvx58MpcbEjyykNSNZEKev4Ns"
EXCEL_FILE   = "Alumni_2000-2025.xlsx"
TABLE        = "alumni"
BATCH_SIZE   = 500

HEADERS = {
    "apikey":        SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type":  "application/json",
    "Prefer":        "return=minimal",
}


def cek_koneksi():
    try:
        r = requests.get(f"{SUPABASE_URL}/rest/v1/{TABLE}?select=id&limit=1", headers=HEADERS, timeout=10)
        if r.status_code == 200:
            print("  ✅ Koneksi ke Supabase OK")
            return True
        print(f"  ❌ Error {r.status_code}: {r.text[:200]}")
        return False
    except Exception as e:
        print(f"  ❌ Tidak bisa terhubung: {e}")
        return False


def ambil_nim_existing():
    print("  Mengambil NIM yang sudah ada…")
    existing, offset, limit = set(), 0, 1000
    while True:
        r = requests.get(
            f'{SUPABASE_URL}/rest/v1/{TABLE}?select="NIM"&limit={limit}&offset={offset}',
            headers=HEADERS, timeout=30
        )
        data = r.json()
        if not data: break
        for row in data:
            v = row.get("NIM")
            if v: existing.add(str(v).strip())
        if len(data) < limit: break
        offset += limit
    print(f"  → {len(existing):,} NIM sudah ada")
    return existing


def baca_excel(path):
    print(f"  Membaca {path}…")
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb.active
    rows, skip = [], 0

    for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True)):
        nama_lulusan, nim, tahun_masuk, tanggal_lulus, fakultas, program_studi = row

        if not nama_lulusan or not str(nama_lulusan).strip():
            skip += 1
            continue

        # Nama kolom HARUS sama persis dengan kolom di Supabase
        rows.append({
            "Nama Lulusan":  str(nama_lulusan).strip(),
            "NIM":           str(nim).strip() if nim else None,
            "Tahun Masuk":   int(tahun_masuk) if tahun_masuk else None,
            "Tanggal Lulus": str(tanggal_lulus).strip() if tanggal_lulus else None,
            "Fakultas":      str(fakultas).strip() if fakultas else None,
            "Program Studi": str(program_studi).strip() if program_studi else None,
            "Status":        "Belum terlacak",
        })

        if (i + 1) % 20000 == 0:
            print(f"    Dibaca: {i+1:,} baris…")

    wb.close()
    print(f"  → {len(rows):,} baris valid | {skip:,} baris kosong dilewati")
    return rows


def upload_batch(batch):
    h = {**HEADERS, "Prefer": "resolution=merge-duplicates,return=minimal"}
    r = requests.post(
        f"{SUPABASE_URL}/rest/v1/{TABLE}",
        headers=h, data=json.dumps(batch), timeout=60
    )
    return (True, len(batch)) if r.status_code in (200, 201) else (False, r.text[:300])


def fix_nim_kosong(rows):
    """Update NIM yang null berdasarkan nama."""
    print("\n🔧 Mengupdate NIM yang kosong…")
    r = requests.get(
        f'{SUPABASE_URL}/rest/v1/{TABLE}?"NIM"=is.null&select=id,"Nama Lulusan","Tahun Masuk"&limit=10000',
        headers=HEADERS, timeout=60
    )
    kosong = r.json() if r.status_code == 200 else []
    print(f"  Ditemukan {len(kosong):,} baris dengan NIM kosong")
    if not kosong:
        print("  ✅ Semua NIM sudah terisi!"); return

    # Buat lookup: (nama_lower, tahun) → NIM
    lookup = {}
    for row in rows:
        if row.get("NIM"):
            key = (str(row["Nama Lulusan"]).lower().strip(), row.get("Tahun Masuk"))
            lookup[key] = row["NIM"]

    updated = 0
    for item in kosong:
        nama = str(item.get("Nama Lulusan","")).lower().strip()
        tahun = item.get("Tahun Masuk")
        nim = lookup.get((nama, tahun)) or lookup.get((nama, None))
        if not nim:
            # Coba cari hanya nama
            for k, v in lookup.items():
                if k[0] == nama:
                    nim = v; break
        if nim:
            ru = requests.patch(
                f'{SUPABASE_URL}/rest/v1/{TABLE}?id=eq.{item["id"]}',
                headers={**HEADERS,"Prefer":"return=minimal"},
                data=json.dumps({"NIM": nim}), timeout=15
            )
            if ru.status_code in (200, 204): updated += 1

    print(f"  ✅ NIM diupdate: {updated:,}")
    print(f"  ⚠️  Tidak cocok : {len(kosong)-updated:,}")


def main():
    print("=" * 58)
    print("  IMPORT EXCEL → SUPABASE — AlumniTrack")
    print("=" * 58)
    print()

    if not os.path.exists(EXCEL_FILE):
        print(f"❌ File '{EXCEL_FILE}' tidak ditemukan!")
        print("   Letakkan file Excel di folder yang sama dengan script ini.")
        sys.exit(1)

    print("🔌 Cek koneksi Supabase…")
    if not cek_koneksi(): sys.exit(1)
    print()

    print("📂 Membaca Excel…")
    rows = baca_excel(EXCEL_FILE)
    print()

    print("📋 PILIH MODE:")
    print("  [1] Upsert (recommended) — update jika NIM sama, tambah jika baru")
    print("  [2] Insert only          — skip jika NIM sudah ada")
    print("  [3] Fix NIM kosong saja  — update kolom NIM yang null")
    print("  [4] Replace all          — HAPUS SEMUA, import ulang ⚠️")
    print()
    mode = input("Pilih [1/2/3/4] (default:1): ").strip() or "1"

    if mode == "3":
        fix_nim_kosong(rows)
        print("\n🎉 Selesai!")
        return

    if mode == "4":
        k = input("⚠️  Ini HAPUS SEMUA DATA! Ketik 'HAPUS' untuk lanjut: ")
        if k != "HAPUS": print("Dibatalkan."); return
        print("🗑️  Menghapus semua data…")
        requests.delete(f"{SUPABASE_URL}/rest/v1/{TABLE}?id=gte.0", headers=HEADERS, timeout=60)

    elif mode == "2":
        existing = ambil_nim_existing()
        before = len(rows)
        rows = [r for r in rows if r.get("NIM") not in existing]
        print(f"  ⏩ Skip {before-len(rows):,} | Upload {len(rows):,} baru")

    batches = [rows[i:i+BATCH_SIZE] for i in range(0, len(rows), BATCH_SIZE)]
    total = len(batches)
    print()
    print(f"🚀 Upload {len(rows):,} baris dalam {total:,} batch…")
    print()

    ok_total, fail_total, fail_log = 0, 0, []

    for i, batch in enumerate(batches):
        num = i + 1
        pct = (num / total) * 100
        bar = "█" * int(28*num/total) + "░" * (28 - int(28*num/total))
        print(f"  [{bar}] {pct:5.1f}%  Batch {num}/{total}  ({ok_total:,} ✅)", end="\r", flush=True)

        ok, result = upload_batch(batch)
        if ok: ok_total += result
        else: fail_total += len(batch); fail_log.append({"batch":num,"err":result})

        time.sleep(0.12)

    print()
    print()

    if mode in ("1","2") and input("🔧 Fix NIM kosong juga? [y/N]: ").strip().lower() == 'y':
        fix_nim_kosong(rows)

    print()
    print("=" * 58)
    print("  SELESAI!")
    print("=" * 58)
    print(f"  ✅ Berhasil: {ok_total:,} baris")
    print(f"  ❌ Gagal   : {fail_total:,} baris")
    if fail_log:
        print("\n  Batch gagal:")
        for f in fail_log[:5]: print(f"    Batch {f['batch']}: {f['err']}")
    print()
    print(f"  🔗 https://supabase.com/dashboard/project/ppcvnanxajlueszgbdmu/editor")


if __name__ == "__main__":
    main()
