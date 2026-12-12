import json

#note, this was done with temporary files on my machine, so I'm including the code for reference but you would have to 
#adjust the addresses. The original files all got copy-pasted into temp.json, but I'm including them in their original
#names inside their related song folders

with open("C:\\Users\\SHBar\\temp.json", "r", encoding="utf-8") as f: 
    data = json.load(f)

output = []

for segment in data["segments"]:
    words = []

    for word in segment["words"]:
        words.append({
            "text": word["word"],
            "start": int(word["start"] * 1000),
            "end": int(word["end"] * 1000)
        })

    if not words:
        continue

    output.append({
        "line_start": words[0]["start"],
        "line_end": words[-1]["end"],
        "words": words
    })

with open("C:\\Users\\SHBar\\output.json", "w", encoding="utf-8") as out:
    json.dump(output, out, indent=2)

print("Done: output.json")
