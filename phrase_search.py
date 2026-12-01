"""Look for contiguous words in ASR output and compare with the café interview cue sheet."""
import argparse
import json
from pathlib import Path
import re
import unicodedata


def tokens(text):
    clean = unicodedata.normalize("NFKC", text).lower().replace("’", "'")
    return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)*", clean)


def locations(index, phrase):
    query = tokens(phrase)
    if not query:
        raise ValueError("Please supply a phrase containing words.")
    for i in range(len(index) - len(query) + 1):
        if [entry[0] for entry in index[i:i+len(query)]] == query:
            yield index[i][1], index[i+len(query)-1][1]


def search(words, sheet, phrase):
    index = [(t, w) for w in words for t in tokens(w["text"])]
    hits = []
    for first, last in locations(index, phrase):
        middle = (first["start"] + last["end"]) / 2 * sheet["sample_rate"]
        answer = next((a["id"] for a in sheet["answers"]
                       if a["start_sample"] <= middle < a["end_sample"]), None)
        hits.append({"start": first["start"], "end": last["end"], "answer": answer})
    script_hits = [a["id"] for a in sheet["answers"]
                   if any(locations([(t, a["id"]) for t in tokens(a["text"])], phrase))]
    return {"phrase": phrase, "script_answers": script_hits, "asr_matches": hits}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asr", type=Path)
    parser.add_argument("cues", type=Path)
    parser.add_argument("phrases", nargs="+")
    args = parser.parse_args()
    words = json.loads(args.asr.read_text(encoding="utf-8"))["words"]
    cues = json.loads(args.cues.read_text(encoding="utf-8"))
    print(json.dumps([search(words, cues, p) for p in args.phrases], indent=2))
