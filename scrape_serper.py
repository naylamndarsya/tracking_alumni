import requests
import time
import sys

# ============ KONFIGURASI ============
SUPABASE_URL = "https://ppcvnanxajlueszgbdmu.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBwY3ZuYW54YWpsdWVzemdiZG11Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzMzNTIyNTUsImV4cCI6MjA4ODkyODI1NX0.dMnBSHRvorviN6KwniXvx58MpcbEjyykNSNZEKev4Ns"

SERPER_API_KEY = "9c6f62afb4a0e52f175beae2a923b3d88d5db496"

HEADERS_SB = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
}

# ============ SERPER SEARCH ============
def serper_search(query):
    url = "https://google.serper.dev/search"

    headers = {
        "X-API-KEY": SERPER_API_KEY.strip(),  # 🔥 antisipasi spasi / newline
        "Content-Type": "application/json"
    }

    try:
        resp = requests.post(
            url,
            headers=headers,
            json={"q": query, "num": 10},
            timeout=15
        )

        # 🔍 DEBUG (penting kalau masih error)
        print(f"    ↳ Status: {resp.status_code}")

        if resp.status_code == 200:
            return resp.json()

        elif resp.status_code == 403:
            print("❌ 403 Unauthorized → API KEY bermasalah")
            print("Response:", resp.text)
            sys.exit(1)  # 🔥 stop total, jangan lanjut spam

        else:
            print(f"⚠️ API error {resp.status_code}: {resp.text[:200]}")
            return None

    except Exception as e:
        print(f"⚠️ Request gagal: {e}")
        return None


# ============ PARSE HASIL ============
def extract_data(data):
    hasil = {
        "Linkedin": None,
        "Instagram": None,
        "Facebook": None,
        "Tiktok": None,
        "Posisi": None
    }

    if not data or "organic" not in data:
        return hasil

    for item in data["organic"]:
        link = item.get("link", "")
        snippet = item.get("snippet", "").lower()

        if not hasil["Linkedin"] and "linkedin.com/in/" in link:
            hasil["Linkedin"] = link.split("?")[0]

        if not hasil["Instagram"] and "instagram.com/" in link and "/p/" not in link:
            hasil["Instagram"] = link.split("?")[0]

        if not hasil["Facebook"] and "facebook.com/" in link and "login" not in link:
            hasil["Facebook"] = link.split("?")[0]

        if not hasil["Tiktok"] and "tiktok.com/@" in link:
            hasil["Tiktok"] = link.split("?")[0]

        if not hasil["Posisi"]:
            if any(k in snippet for k in [
                "bekerja", "manager", "staff", "engineer",
                "dosen", "guru", "karyawan"
            ]):
                hasil["Posisi"] = item.get("snippet", "")[:120]

    return hasil


# ============ SUPABASE ============
def update_alumni(alumni_id, data):
    url = f"{SUPABASE_URL}/rest/v1/alumni?id=eq.{alumni_id}"
    resp = requests.patch(url, headers=HEADERS_SB, json=data)

    if resp.status_code not in (200, 204):
        print(f"❌ Supabase error: {resp.status_code} - {resp.text}")

    return resp.status_code in (200, 204)


def get_alumni(limit=20, offset=0):
    url = f"{SUPABASE_URL}/rest/v1/alumni?select=id,Nama Lulusan,Program Studi&Status=neq.Terlacak&limit={limit}&offset={offset}"
    resp = requests.get(url, headers=HEADERS_SB)

    if resp.status_code != 200:
        print(f"❌ Gagal ambil data: {resp.status_code} - {resp.text}")
        return []

    return resp.json()


# ============ MAIN PROCESS ============
def scrape_batch(limit=10, offset=0, delay=2):
    data = get_alumni(limit, offset)

    if not data:
        print("✅ Tidak ada data")
        return

    print(f"\n🚀 Proses {len(data)} alumni...\n")

    for i, alum in enumerate(data, 1):
        nama = alum.get("Nama Lulusan", "")
        prodi = alum.get("Program Studi", "")

        print(f"[{i}/{len(data)}] {nama}")

        query = f'"{nama}" {prodi}'
        result = serper_search(query)

        extracted = extract_data(result)

        update_data = {"Status": "Terlacak"}

        for key, val in extracted.items():
            if val:
                update_data[key] = val
                print(f"  ✅ {key}: {val[:60]}")

        if update_alumni(alum["id"], update_data):
            print("  💾 Tersimpan")
        else:
            print("  ❌ Gagal simpan")

        time.sleep(delay)

    print("\n✅ Batch selesai")


# ============ RUN ============
if __name__ == "__main__":
    if not SERPER_API_KEY or not SUPABASE_KEY:
        print("❌ Isi API KEY dulu")
        sys.exit(1)

    try:
        for offset in range(0, 200, 20):
            print(f"\n🔄 Batch offset {offset}")
            scrape_batch(limit=20, offset=offset, delay=2)

            print("⏳ Jeda 2 menit...\n")
            time.sleep(120)

    except KeyboardInterrupt:
        print("\n⛔ Dihentikan user")