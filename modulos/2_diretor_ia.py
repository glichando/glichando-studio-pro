import os
import whisper
from google import genai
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
    chave = os.environ.get("GEMINI_A", "").strip()

    if chave:
        try:
            cliente = genai.Client(api_key=chave)
            prompt = (
                f"Crie um roteiro curto de 20 segundos para TikTok Shop sobre '{nome}' "
                f"resolvendo a dor '{dor}'. Formato obrigatório em 3 linhas diretas: "
                "[GANCHO 0-3s], [PROVA 3-15s] e [CTA CARRINHO LARANJA 15-20s]."
            )
            resposta = cliente.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            if resposta and resposta.text:
                return resposta.text.strip()
        except Exception:
            pass

    return (
        f"[GANCHO 0-3s] Pare de sofrer com {dor} agora mesmo!\n"
        f"[PROVA 3-15s] Eu testei o {nome} e resolveu isso em segundos.\n"
        f"[CTA CARRINHO LARANJA 15-20s] Garanta o seu no link abaixo antes que acabe!"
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
            return [{"inicio": 0.0, "fim": round(fim, 2), "duracao": round(fim, 1), "roteiro": "Corte direto"}]
            
