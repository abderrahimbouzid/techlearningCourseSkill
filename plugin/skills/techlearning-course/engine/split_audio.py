"""Split one narration recording (e.g. a Google AI Studio WAV) into per-scene MP3 clips at the pauses.

  python split_audio.py <narration_<name>.json> <prefix> <recording.wav> <audio_<name> dir>
  -> <audio dir>/<prefix>/01.mp3, 02.mp3 ...   one per scene of that video (needs ffmpeg + ffprobe)

Generate each video's narration as ONE recording with a blank line between scenes: the longest
pauses closest to where each scene should end (by word count) become the cut points.
"""
import json, os, re, shutil, subprocess, sys

scripts_path, prefix, wav, audio_dir = sys.argv[1:5]
scripts = json.load(open(scripts_path, encoding="utf-8"))[prefix]

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav],
                           capture_output=True, text=True).stdout)
log = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=noise=-38dB:d=0.25", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
sil = [(s, e) for s, e in zip(starts, ends) if 0.5 < s and e < dur - 0.3]

words = [len(s.split()) for s in scripts]
tot, acc, cuts = sum(words), 0, []
for w in words[:-1]:
    acc += w
    target = dur * acc / tot
    free = [p for p in sil if p not in cuts]
    near = [p for p in free if abs((p[0] + p[1]) / 2 - target) < dur * 0.12] or \
        sorted(free, key=lambda p: abs((p[0] + p[1]) / 2 - target))[:1]
    if not near:
        cuts.append((target, target))
        continue
    cuts.append(max(near, key=lambda p: (p[1] - p[0]) - abs((p[0] + p[1]) / 2 - target) * 0.05))
cuts.sort()
points = [0.0] + [(s + e) / 2 for s, e in cuts] + [dur]

out = os.path.join(audio_dir, prefix)
shutil.rmtree(out, ignore_errors=True)
os.makedirs(out)
for i in range(len(scripts)):
    a, b = points[i], points[i + 1]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", wav,
                    "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                           "silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5",
                    "-ar", "24000", "-ac", "1", "-b:a", "40k", os.path.join(out, f"{i + 1:02d}.mp3")], check=True)
    print(f"{prefix} scene {i + 1}: {a:6.2f} -> {b:6.2f}  ({b - a:5.2f}s, {words[i]} words)")
print(f"pauses found: {len(sil)}, total {dur:.1f}s. Scene lengths should roughly follow the word counts.")
