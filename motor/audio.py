"""CAMADA 6 — Áudio OPCIONAL: só com --musica arquivo.mp3 (padrão = vídeo mudo)."""
import subprocess
from . import config as C


def preparar(duracao, saida, musica=None):
    if not musica:
        raise ValueError("informe o arquivo: --musica arq.mp3 (padrão do motor é vídeo mudo)")
    src = str(musica)
    fade = min(1.6, duracao / 4)
    af = f"afade=t=in:d=0.4,afade=t=out:st={duracao - fade:.2f}:d={fade:.2f},loudnorm=I=-14:TP=-1.5:LRA=11"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", src,
           "-t", f"{duracao:.3f}", "-af", af, "-c:a", "aac", "-b:a", "192k", str(saida)]
    subprocess.run(cmd, check=True)
    return saida
