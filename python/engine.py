# python/engine.py


import sys
import json
import math
import traceback

# ---- helper mapping chipset -> skor (0-100)
CHIPSET_MAP = {
    # contoh mapping, bisa diperluas
    "helio_g35": 15,
    "helio_g70": 25,
    "helio_g80": 30,
    "snapdragon_662": 20,
    "snapdragon_695": 50,
    "snapdragon_778g": 70,
    "dimensity_810": 45,
    "dimensity_920": 65,
    "snapdragon_8_gen_1": 95,
    "dimensity_8200": 95,
}

# contoh katalog (bisa diubah/load CSV)
CATALOG = [
    {"model": "Redmi A5", "price": 1500000, "ram_gb": 3, "storage_gb": 32, "chipset_score": 15, "battery_mah": 5000, "camera_mp": 8, "display_type": "IPS", "brand": "Xiaomi", "u_fs": False },
    {"model": "Poco M", "price": 2800000, "ram_gb": 6, "storage_gb": 128, "chipset_score": 55, "battery_mah": 5000, "camera_mp": 48, "display_type": "IPS", "brand": "Poco", "u_fs": True },
    {"model": "Flagship Z", "price": 12000000, "ram_gb": 16, "storage_gb": 512, "chipset_score": 100, "battery_mah": 5000, "camera_mp": 108, "display_type": "AMOLED", "brand": "BrandA", "u_fs": True},
    {"model": "MidCool 5K", "price": 3500000, "ram_gb": 8, "storage_gb": 256, "chipset_score": 70, "battery_mah": 5000, "camera_mp": 64, "display_type": "AMOLED", "brand": "BrandB", "u_fs": True},
]

# bobot
WEIGHTS = {"chipset": 0.40, "ram_storage": 0.40, "battery": 0.20}

def score_phone(phone, user):
    chipset = phone.get("chipset_score", 0)
    ram = phone.get("ram_gb", 0)
    storage = phone.get("storage_gb", 0)
    battery = phone.get("battery_mah", 0)
    ufs = phone.get("u_fs", False)

    chipset_norm = max(0, min(100, chipset))
    ram_norm = max(0, min(100, (ram - 2) / (16 - 2) * 100))
    storage_factor = math.log1p(storage) * (1.3 if ufs else 1.0)
    storage_norm = max(0, min(100, storage_factor / math.log1p(512) * 100))
    ram_storage_score = (ram_norm * 0.6) + (storage_norm * 0.4)
    battery_norm = max(0, min(100, (battery - 3000) / (7000 - 3000) * 100))

    base_score = (chipset_norm * WEIGHTS["chipset"] +
                  ram_storage_score * WEIGHTS["ram_storage"] +
                  battery_norm * WEIGHTS["battery"])

    # Adjust by needs
    needs = user.get("needs","").lower()
    if "fotografi" in needs:
        base_score += min(20, phone.get("camera_mp",0)/108*100*0.15)
    if "videografi" in needs:
        base_score += (chipset_norm * 0.10 + min(20, phone.get("camera_mp",0)/108*100*0.10))
    if "gaming" in needs:
        gd = user.get("gaming_duration", 1)
        if gd >= 2:
            base_score += 0.2 * (phone.get("chipset_score",0))
        else:
            base_score += 0.08 * (phone.get("chipset_score",0))

    # penalties
    penalty = 0
    if phone.get("price",0) >= 4000000 and phone.get("display_type","").upper() != "AMOLED":
        penalty += 25
    if phone.get("price",0) >= 4000000 and phone.get("chipset_score",0) < 50:
        penalty += 30
    if phone.get("brand","").lower() in ["infinix","tecno","itel"] and user.get("need_duration_years",1) >= 2:
        penalty += 30

    final = max(0, min(100, base_score - penalty))
    return round(final, 2)

def determine_segment(budget):
    if budget <= 2_000_000:
        return "Entry-Level"
    if budget <= 4_000_000:
        return "Mid-Range"
    return "Flagship"

def recommend(user):
    # Defensive defaults for missing keys
    if "needs" not in user:
        user["needs"] = ""
    if "gaming_duration" not in user:
        user["gaming_duration"] = 1
    if "need_duration_years" not in user:
        user["need_duration_years"] = 1
    if "budget" not in user:
        user["budget"] = 0

    budget = user.get("budget",0)
    needs = user.get("needs","")
    segment = determine_segment(budget)
    # simple rule base recommendations
    if segment == "Entry-Level":
        rec = {"ram":"2-4GB","storage":"32-64GB","chipset":["Helio G35","Snapdragon 662"]}
    elif segment == "Mid-Range":
        rec = {"ram":"6-8GB","storage":"128-256GB","chipset":["Snapdragon 695","Dimensity 810"]}
    else:
        rec = {"ram":"12-16GB","storage":"256-512GB","chipset":["Snapdragon 8 Gen 1","Dimensity 8200"]}

    # sample candidate scoring from catalog
    candidates = []
    for p in CATALOG:
        # filter price: only recommend phones within budget*1.2 (toleransi)
        if p.get("price",0) > budget * 1.2 and budget < 3000000:
            continue
        s = score_phone(p, user)
        candidates.append({**p, "score": s})

    # sort best
    candidates = sorted(candidates, key=lambda x: (-x["score"], x["price"]))
    return {"kategori": segment, "rekomendasi": rec, "candidates": candidates[:5], "catatan": f"Kebutuhan: {needs}"}

def main():
    try:
        raw = sys.stdin.read()
        if not raw:
            # fallback: try argv
            if len(sys.argv) >= 2:
                raw = sys.argv[1]
            else:
                raw = "{}"
        data = json.loads(raw)
    except Exception as e:
        sys.stderr.write(f"Error parsing input JSON: {e}\\n{traceback.format_exc()}\\n")
        data = {}

    try:
        out = recommend(data)
        print(json.dumps(out))
    except Exception as e:
        sys.stderr.write(f"Error during recommendation: {e}\\n{traceback.format_exc()}\\n")
        print(json.dumps({"error": "Internal error in recommendation"}))

if __name__ == "__main__":
    main()
