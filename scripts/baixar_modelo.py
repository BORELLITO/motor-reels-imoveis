#!/usr/bin/env python3
"""Baixa o Depth Anything V2 Small (ONNX fp16, Apache-2.0) para models/ e confere o SHA-256. Rode no seu computador."""
import hashlib, sys, urllib.request
from pathlib import Path
URL = "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model_fp16.onnx"
SHA256 = "2df6223f206b5164e21f664ace61dabeb9bb6a49b8b5a3e00510b4807d0f5b04"
DEST = Path(__file__).resolve().parent.parent / "models" / "depth_anything_v2_small.onnx"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


if __name__ == "__main__":
    DEST.parent.mkdir(exist_ok=True)
    if not DEST.exists():
        try:
            urllib.request.urlretrieve(URL, DEST)
        except Exception as e:
            sys.exit(f"Falhou ({e}). Baixe manualmente: {URL} -> salve como {DEST}")
    ok = sha(DEST) == SHA256
    print(("OK" if ok else "ALERTA: checksum diferente do esperado"), DEST, DEST.stat().st_size // 1_000_000, "MB")
    sys.exit(0 if ok else 1)
