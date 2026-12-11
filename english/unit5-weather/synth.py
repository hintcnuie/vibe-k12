import json, os, re, sys, time, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(ROOT, "build")
AUD = os.path.join(BUILD, "audio")
os.makedirs(AUD, exist_ok=True)
SCRIPTS = os.path.join(ROOT, "dialogue.json")
DATA = json.load(open(SCRIPTS if os.path.exists(SCRIPTS) else os.path.join(BUILD, "dialogue.json"), encoding="utf-8"))
GW = os.environ.get("TTS_GW", "http://192.168.50.249:8080")

LIMIT = int(os.environ.get("LIMIT", "0") or 0)   # 冒烟测试：只合成前 N 句
man = []
for i, L in enumerate(DATA["lines"][: LIMIT or None]):
    out = os.path.join(AUD, f"{i:03d}.wav")
    voice = DATA["voices"][L["speaker"]]
    speed = 0.90          # 整体放慢到约 90%，照顾小学生
    payload = json.dumps({"text": L["en"], "voice": voice, "speed": speed,
                          "lang": L["lang"]}).encode()
    for attempt in range(3):
        try:
            req = urllib.request.Request(GW + "/tts", data=payload,
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=180) as r:
                wav = r.read()
                dur = float(r.headers.get("x-duration") or 0)
            open(out, "wb").write(wav)
            man.append({"i": i, "wav": out, "dur": dur, "voice": voice, "text": L["en"]})
            print(f"{i:03d} {dur:5.2f}s {voice:22s} {L['en'][:60]}")
            break
        except Exception as e:
            print("retry", i, e); time.sleep(2)
    else:
        sys.exit(f"failed at {i}")

json.dump(man, open(os.path.join(BUILD, "audio.json"), "w"), ensure_ascii=False, indent=1)
print("total speech:", round(sum(m["dur"] for m in man), 1), "s")