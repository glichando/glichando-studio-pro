import json
import os
import re
import whisper
from google import genai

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
                f"resolvendo a dor '{dor}'. Formato direto em 3 linhas: "
                "[GANCHO 0-3s], [PROVA 3-15s] e [CTA CARRINHO LARANJA 15-20s]."
            )
            resp = cliente.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            if resp and resp.text:
                return resp.text.strip()
        except Exception:
            pass

    return (
        f"[GANCHO 0-3s] Pare de sofrer com {dor} agora mesmo!\n"
        f"[PROVA 3-15s] Eu testei o {nome} e resolveu isso em segundos.\n"
        f"[CTA CARRINHO LARANJA 15-20s] Garanta o seu no link abaixo antes que acabe!"
    )


def extrair_cortes_narrativos(caminho_midia: str, duracao_alvo: int = 35, qtd_cortes: int = 3) -> list:
    try:
        modelo = _carregar_whisper()
        res = modelo.transcribe(caminho_midia, fp16=False)
        segmentos = res.get("segments", [])
        if not segmentos:
            return [{"inicio": 0.0, "fim": float(duracao_alvo), "roteiro": "Corte direto"}]

        linhas = [f"[{round(s['start'], 1)}s - {round(s['end'], 1)}s] {s['text'].strip()}" for s in segmentos]
        transcricao_marcada = "\n".join(linhas[:250])
        chave = os.environ.get("GEMINI_A", "").strip()

        if chave:
            try:
                cliente = genai.Client(api_key=chave)
                prompt = (
                    f"Analise esta transcrição com tempos e escolha os {qtd_cortes} melhores cortes virais "
                    f"de cerca de {duracao_alvo} segundos com começo, meio e fim claros. "
                    "Responda APENAS um JSON válido neste formato exato: "
                    '[{"inicio": 10.0, "fim": 45.0, "roteiro": "resumo da fala"}]\n\n'
                    f"{transcricao_marcada}"
                )
                resp = cliente.models.generate_content(model="gemini-2.5-flash", contents=prompt)
                bloco_json = re.search(r"\[.*\]", resp.text or "", re.DOTALL)
                if bloco_json:
                    dados = json.loads(bloco_json.group(0))
                    if isinstance(dados, list) and dados:
                        return dados[:qtd_cortes]
            except Exception:
                pass

        fim_padrao = min(float(duracao_alvo), float(segmentos[-1]["end"]))
        return [{"inicio": 0.0, "fim": round(fim_padrao, 2), "roteiro": " ".join(s["text"].strip() for s in segmentos[:6])}]
    except Exception:
        return [{"inicio": 0.0, "fim": float(duracao_alvo), "roteiro": "Corte direto"}]
        
