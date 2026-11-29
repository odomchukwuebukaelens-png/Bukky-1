"""Parse beat script files (@directive + narration blocks) into beats.json."""
import json, re, sys, glob

def parse(paths):
    beats = []
    for p in paths:
        blocks = re.split(r"\n\s*\n", open(p, encoding="utf-8").read().strip())
        for b in blocks:
            lines = [l for l in b.strip().split("\n") if l.strip()]
            if not lines:
                continue
            head, text = lines[0], " ".join(l.strip() for l in lines[1:])
            m = re.match(r"@(\w+)\s*(.*)", head)
            if not m or not text:
                raise ValueError(f"bad block in {p}: {b[:80]}")
            params = {}
            for part in m.group(2).split(" | "):
                if "=" in part:
                    k, v = part.split("=", 1)
                    params[k.strip()] = v.strip()
            beats.append({"id": len(beats), "type": m.group(1), "params": params, "text": text})
    return beats

if __name__ == "__main__":
    out = sys.argv[1]
    beats = parse(sorted(sys.argv[2:]))
    json.dump(beats, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    words = sum(len(b["text"].split()) for b in beats)
    from collections import Counter
    print(len(beats), "beats,", words, "words,", sum(len(b["text"]) for b in beats), "chars")
    print(Counter(b["type"] for b in beats))
