"""CAMADA 0 — Configuração e identidade visual (única fonte de verdade)."""
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Paleta aprovada (navy = confiança/competência, âmbar = destaque, off-white = leitura)
NAVY = (16, 34, 58)
AMBER = (242, 181, 68)
OFFWHITE = (245, 241, 234)
WHITE = (255, 255, 255)

FONT_DIRS = ["/usr/share/fonts/opentype/inter/", str(ASSETS / "fonts") + "/",
             "/usr/share/fonts/truetype/dejavu/"]
FONT_FILES = {"black": "Inter-Black.otf", "xbold": "Inter-ExtraBold.otf",
              "bold": "Inter-Bold.otf", "semi": "Inter-SemiBold.otf", "med": "Inter-Medium.otf", "reg": "Inter-Regular.otf"}
FONT_FALLBACK = "DejaVuSans-Bold.ttf"

# Ritmo
TRANSICAO_S = 0.5          # duração da transição entre cenas
FOTO_S = 2.3               # duração padrão por foto
TETO_FOTOS_S = 26.0        # teto do tempo total só de fotos
FOTO_MIN_S = 1.5
CARD_S = 2.8
FECHAMENTO_S = 6.0

ABERTURA_MIN_S = 5.0       # duração mínima da 1ª cena quando há gancho (tempo de leitura)
# Biblioteca editorial discreta: corte limpo (0 s), dissolução curta, continuidade direcional (push suave). Sem giros/zooms.
TRANS_EDITORIAL = [("fade", 0.5), ("corte", 0.0), ("fade", 0.5), ("fade", 0.45), ("corte", 0.0),
                   ("push", 0.7), ("fade", 0.5), ("fade", 0.45), ("corte", 0.0), ("fade", 0.5)]   # nunca >2 iguais seguidas

TRANS_PREMIUM = [("fade", 0.7), ("fade", 0.6), ("push", 0.8), ("fade", 0.7), ("fade", 0.65), ("push", 0.8)]   # dissolvências longas + deslize raro

TRANS_CINEMA = [("dolly", 0.9), ("fade", 0.8), ("luz", 0.9), ("dolly", 0.9), ("deslize", 0.9), ("fade", 0.8)]

TRANSICOES = {
    "dinamico": ["fade", "wipe", "zoomthru", "whip", "iris", "slideup"],
    "suave": ["fade", "zoomthru"],
    "cinema": ["fade", "fade", "zoomthru"],     # dissolvências longas, com um avanço de câmera de vez em quando
}

# Identidade fixa
MARCA_TOPO = "VICTOR BORELLI · CAPTADOR"
REGIAO = "Americana · Santa Bárbara · Nova Odessa"
HANDLE = "@victorborelli.imoveis"
LOGO = ASSETS / "log_logo.png"


@dataclass
class Ctx:
    """Contexto de render (full ou prévia). S = escala sobre o desenho 1080x1920."""
    W: int = 1080
    H: int = 1920
    fps: int = 60
    crf: int = 15
    preset: str = "medium"
    max_side: int = 4000
    trans_s: float = 0.5

    @property
    def S(self):
        return self.W / 1080

    def px(self, n):
        return max(1, int(round(n * self.S)))


def ctx_full():
    return Ctx()


def ctx_previa():
    return Ctx(W=720, H=1280, fps=60, crf=23, preset="veryfast", max_side=2000)
