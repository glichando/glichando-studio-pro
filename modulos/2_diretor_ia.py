import whisper
from moviepy.editor import VideoFileClip

_MODELO_WHISPER = None


def _carregar_whisper():
    global _MODELO_WHISPER
    if _MODELO_WHISPER is None:
        _MODELO_WHISPER = whisper.load_model("base")
    return _MODELO_WHISPER


def gerar_roteiro_tiktok_shop(produto: str, dor_publico: str) -> str:
    nome = produto.strip() or "este produto"
    dor = dor_publico.strip() or "perder tempo no dia a dia"
    return (
        f"[GANCHO - 0a3s] Pare de sofrer com {dor} agora mesmo!\n"
        f"[CORPO - 3a15s] Eu testei o {nome} e o resultado me surpreendeu. "
        f"Ele resolve isso de forma simples, rápida e sem complicação.\n"
        f"[CTA - 15a22s] O link oficial está aqui no carrinho laranja antes que acabe!"
    )


def extrair_cortes_narrativos(caminho_video: str, duracao_alvo: int = 35) -> list:
    try:
        modelo = _carregar_whisper()
        resultado = modelo.transcribe(caminho_video, fp16=False)
        segmentos = resultado.get("segments", [])
        if not segmentos:
            return []

        cortes = []
        inicio_bloco = segmentos[0]["start"]
        texto_acumulado = []

        for seg in segmentos:
            texto_acumulado.append(seg["text"].strip())
            fim_atual = seg["end"]
            duracao = fim_atual - inicio_bloco

            if duracao >= duracao_alvo and seg["text"].strip().endswith((".", "!", "?")):
                cortes.append({
                    "inicio": round(inicio_bloco, 2),
                    "fim": round(fim_atual, 2),
                    "duracao": round(duracao, 1),
                    "roteiro": " ".join(texto_acumulado)
                })
                inicio_bloco = fim_atual
                texto_acumulado = []

        return cortes[:5]
    except Exception:
        with VideoFileClip(caminho_video) as clip:
            fim = min(duracao_alvo, clip.duration)
            return [{"inicio": 0.0, "fim": round(fim, 2), "duracao": round(fim, 1), "roteiro": "Corte direto inicial"}]
          
