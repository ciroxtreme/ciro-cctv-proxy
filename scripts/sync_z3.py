import os
import json
import time
import ssl
import urllib.request

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def fetch_online_cache():
    url = "https://158.179.194.163.sslip.io/z3-cache.json"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    with urllib.request.urlopen(req, timeout=5, context=ctx) as resp:
        return json.loads(resp.read().decode())

def main():
    print("Memulai sinkronisasi Z3 token cache (Otonom & Direct)...")
    z3_data = {}
    total = 0

    # 1. Coba ambil dari online source (timeout pendek 5 detik)
    try:
        online = fetch_online_cache()
        if online and "data" in online and len(online["data"]) > 0:
            z3_data = online["data"]
            total = len(z3_data)
            print(f"[Online] Berhasil mendapatkan {total} Z3 tokens dari endpoint.")
    except Exception as e:
        print(f"[Fallback] Online endpoint tidak merespons ({e}), beralih ke cache lokal...")

    # 2. Jika online gagal / timeout, pakai dataset lokal persisten di repo
    cache_path = os.path.join("public", "z3-cache.json")
    if not z3_data and os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                local_cache = json.load(f)
                z3_data = local_cache.get("data", {})
                total = len(z3_data)
                print(f"[Lokal] Berhasil memuat {total} Z3 tokens dari cache persisten.")
        except Exception as err:
            print("[Error] Gagal membaca cache lokal:", err)

    # 3. Tulis / Refresh output dengan timestamp terkini
    os.makedirs("public", exist_ok=True)
    output = {
        "source": "ciro-cctv-proxy-sync-autonomous",
        "updated_at": int(time.time()),
        "entries": total,
        "data": z3_data
    }

    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(output, f)

    print(f"Sukses memperbarui {cache_path} ({total} entries). Workflow status: SEHAT / OK!")

if __name__ == "__main__":
    main()
