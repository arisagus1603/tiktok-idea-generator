from flask import Flask, render_template, request, jsonify
import random

app = Flask(__name__)

FORMAT_POOL = [
    "POV", "Storytime", "Tutorial cepat", "Before-After", "Checklist",
    "Myth vs Fact", "Review jujur", "Reaksi/duet", "Behind the scenes",
    "3 tips", "Kesalahan umum", "Q&A", "Challenge 7 hari"
]

HOOK_POOL = [
    "Stop scroll dulu—ini penting kalau kamu {audience}!",
    "Gue baru sadar… {problem} itu penyebab utama!",
    "Kalau kamu masih {mistake}, pantes hasilnya gitu-gitu aja.",
    "Yang bikin {goal} cepat bukan {wrong}, tapi ini…",
    "90% orang {niche} salah di bagian ini.",
    "Ini cara paling simpel buat {goal} tanpa ribet."
]

ANGLE_POOL = [
    "Kesalahan umum",
    "Rahasia/tips singkat",
    "Step-by-step 3 langkah",
    "Perbandingan sebelum vs sesudah",
    "Mitos vs fakta",
    "Template yang bisa ditiru",
    "Checklist harian",
    "Studi kasus/cerita real"
]

CTA_POOL = [
    "Komen 'MAU' biar gue buatin versi buat kamu.",
    "Ketik niche kamu di komen, gue bikinin 10 ide tambahan.",
    "Save dulu—nanti kamu butuh.",
    "Follow biar nggak ketinggalan part 2.",
    "DM kalau mau aku buatin skrip + hook lengkap."
]

HASHTAG_BASE = [
    "#fyp", "#tiktoktips", "#kontentiktok", "#contentcreator", "#belajartiktok"
]

NICHE_PRESETS = {
    "parfum": {
        "problems": ["wangi cepat hilang", "parfum terlalu menyengat", "bingung pilih untuk harian", "over-spray bikin pusing"],
        "goals": ["wangi tahan lama", "pilih parfum yang cocok", "naikin penjualan", "bikin konten viral"],
        "audiences": ["cowok", "cewek", "anak kantor", "mahasiswa", "pemula parfum"],
        "mistakes": ["semprot di baju doang", "asal pilih notes", "nggak pakai lotion dulu", "salah titik semprot"]
    },
    "anggrek": {
        "problems": ["akar busuk", "nggak mau berbunga", "daun kuning", "media tanam terlalu padat"],
        "goals": ["akar sehat", "cepat berbunga", "tanaman subur", "naikin orderan"],
        "audiences": ["pemula", "kolektor", "ibu rumah tangga", "pecinta tanaman"],
        "mistakes": ["kebanyakan air", "media terlalu rapat", "kurang cahaya", "salah pupuk"]
    },
    "skincare": {
        "problems": ["jerawat nggak kelar-kelar", "skin barrier rusak", "kusam", "breakout setelah coba produk baru"],
        "goals": ["kulit lebih sehat", "jerawat reda", "glowing", "bikin konten edukasi"],
        "audiences": ["remaja", "dewasa", "pemula skincare", "kulit sensitif"],
        "mistakes": ["kebanyakan layering", "skip sunscreen", "asal ikut tren", "nggak patch test"]
    },
    "pancing": {
        "problems": ["ikan nggak makan umpan", "strike jarang", "spot bagus tapi zonk", "umpan cepat habis"],
        "goals": ["strike lebih sering", "umpan lebih efektif", "naikin penjualan", "bikin konten mancing rame"],
        "audiences": ["pemula mancing", "mancing galatama", "hobiis", "angler"],
        "mistakes": ["umpan kebanyakan air", "nggak cocok aroma", "salah timing", "nggak perhatikan arus"]
    }
}

def pick_or_fallback(niche: str):
    key = niche.strip().lower()
    if key in NICHE_PRESETS:
        return NICHE_PRESETS[key]
    # fallback umum kalau niche tidak ada
    return {
        "problems": ["bingung mulai dari mana", "hasil nggak konsisten", "nggak ada ide konten", "engagement rendah"],
        "goals": ["lebih konsisten", "naikin views", "naikin penjualan", "bikin konten rapi"],
        "audiences": ["pemula", "orang sibuk", "yang lagi belajar", "yang pengin hasil cepat"],
        "mistakes": ["nggak punya struktur", "asal upload", "nggak riset", "nggak evaluasi"]
    }

def generate_ideas(niche: str, count: int, audience: str, goal: str, tone: str):
    data = pick_or_fallback(niche)
    ideas = []

    for i in range(count):
        fmt = random.choice(FORMAT_POOL)
        hook = random.choice(HOOK_POOL)
        angle = random.choice(ANGLE_POOL)
        cta = random.choice(CTA_POOL)

        problem = random.choice(data["problems"])
        mistake = random.choice(data["mistakes"])
        goal_pick = goal if goal else random.choice(data["goals"])
        aud_pick = audience if audience else random.choice(data["audiences"])
        wrong = random.choice(["cara mahal", "alat ribet", "teknik aneh", "ikut-ikutan doang"])

        hook_filled = hook.format(
            niche=niche,
            audience=aud_pick,
            problem=problem,
            mistake=mistake,
            goal=goal_pick,
            wrong=wrong
        )

        title = f"{fmt} ({angle}) — {niche.title()}"
        outline = [
            f"HOOK: {hook_filled}",
            f"ISI: Jelasin singkat: {problem} terjadi karena {mistake}.",
            f"VALUE: Kasih 3 poin praktis buat capai {goal_pick}.",
            f"CTA: {cta}"
        ]

        hashtags = HASHTAG_BASE + [f"#{niche.replace(' ', '')}"]
        if tone:
            hashtags.append(f"#{tone.replace(' ', '')}")

        ideas.append({
            "no": i + 1,
            "judul": title,
            "format": fmt,
            "tone": tone if tone else "netral",
            "target": aud_pick,
            "goal": goal_pick,
            "script": "\n".join(outline),
            "hashtags": " ".join(hashtags[:8])
        })

    return ideas

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/generate", methods=["POST"])
def api_generate():
    payload = request.get_json(force=True)
    niche = payload.get("niche", "").strip()
    if not niche:
        return jsonify({"error": "Niche wajib diisi."}), 400

    count = int(payload.get("count", 20))
    count = max(1, min(count, 50))  # batasi 1-50
    audience = payload.get("audience", "").strip()
    goal = payload.get("goal", "").strip()
    tone = payload.get("tone", "").strip()

    ideas = generate_ideas(niche, count, audience, goal, tone)
    return jsonify({"ideas": ideas})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
