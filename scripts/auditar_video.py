"""CLI da auditoria pós-render: python scripts/auditar_video.py video.mp4 [fps]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from motor.auditoria import auditar

if __name__ == "__main__":
    fps = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    ok, rel = auditar(sys.argv[1], fps=fps)
    print("\n".join(rel)); sys.exit(0 if ok else 1)
