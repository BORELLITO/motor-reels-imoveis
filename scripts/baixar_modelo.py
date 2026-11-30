#!/usr/bin/env python3
"""Baixa o Depth Anything V2 Small (ONNX, Apache-2.0) para models/. Rode no seu computador (precisa de internet)."""
import sys, urllib.request
from pathlib import Path
URL = "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model_fp16.onnx"
DEST = Path(__file__).resolve().parent.parent / "models" / "depth_anything_v2_small.onnx"
DEST.parent.mkdir(exist_ok=True)
try:
    urllib.request.urlretrieve(URL, DEST)
    print("OK:", DEST, DEST.stat().st_size // 1_000_000, "MB")
except Exception as e:
    sys.exit(f"Falhou ({e}). Baixe manualmente: {URL} -> salve como {DEST}")
