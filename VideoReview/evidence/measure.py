"""Measure a rendered video (output only, never source). Usage: python measure.py VIDEO.mp4
Needs ffmpeg on PATH, numpy, opencv-python."""
import json, subprocess, sys
import cv2, numpy as np

path = sys.argv[1]
cap = cv2.VideoCapture(path)
fps = cap.get(cv2.CAP_PROP_FPS)
prev = prev_hist = None
diffs, cuts, i = [], [], 0
while True:
    ok, frame = cap.read()
    if not ok:
        break
    small = cv2.resize(frame, (180, 320))
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hist = cv2.calcHist([cv2.cvtColor(small, cv2.COLOR_BGR2HSV)], [0, 1], None, [16, 8], [0, 180, 0, 256])
    cv2.normalize(hist, hist, 1, 0, cv2.NORM_L1)
    if prev is not None:
        # rows 200-250 hold the captions; skip them so word swaps do not count as motion
        diffs.append(float(np.abs(np.delete(gray, np.s_[200:250], 0) - np.delete(prev, np.s_[200:250], 0)).mean()))
        if cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA) > 0.4 and (not cuts or i / fps - cuts[-1] > 0.4):
            cuts.append(i / fps)
    prev, prev_hist, i = gray, hist, i + 1

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32)
win = 800  # 50 ms
rms_db = 20 * np.log10(np.sqrt((audio[: len(audio) // win * win].reshape(-1, win) ** 2).mean(1)) + 1e-9)

d = np.array(diffs)
print(json.dumps({
    "duration_s": round(i / fps, 1),
    "hard_cuts": len(cuts),
    "mean_frame_change": round(float(d.mean()), 2),
    "near_still_pct": round(float((d < 1.0).mean() * 100), 1),
    "audio_floor_db_p5": round(float(np.percentile(rms_db, 5)), 1),
}, indent=1))
