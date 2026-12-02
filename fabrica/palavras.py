"""Tempo de cada palavra de um áudio (faster-whisper, word_timestamps). Saída: <audio>_palavras.json

python -m fabrica.palavras vozes/cresci_ep1.wav
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


def palavras(caminho, modelo="small"):
    from faster_whisper import WhisperModel
    m = WhisperModel(modelo, device="cpu", compute_type="int8")
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(caminho), "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = m.transcribe(audio, language="pt", beam_size=5, word_timestamps=True, vad_filter=False)
    return [{"w": w.word.strip(), "a": round(w.start, 3), "b": round(w.end, 3)} for s in segs for w in s.words]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    out = p.with_name(p.stem + "_palavras.json")
    out.write_text(json.dumps(palavras(p), ensure_ascii=False))
    print(out)
