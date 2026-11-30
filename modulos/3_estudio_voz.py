import asyncio
import os
import re
import subprocess
import edge_tts

PASTA_VOZ = "workspace/identidade"
os.makedirs(PASTA_VOZ, exist_ok=True)
VOZ_MESTRE = os.path.join(PASTA_VOZ, "minha_voz_mestre.wav")

TEXTOS_CALIBRACAO = [
    "Bloco 1 (Afirmação): Olá, estou calibrando minha voz no glichando Studio Pro para criar conteúdos todos os dias.",
    "Bloco 2 (Pergunta): Você já imaginou transformar ideias simples em vídeos profissionais usando apenas o celular?",
    "Bloco 3 (Energia): Não perca mais tempo! Clique agora no link abaixo e descubra como tudo funciona."
]


def aprovar_bloco_voz(indice: int, caminho_audio: str) -> str:
    if not caminho_audio or not os.path.exists(caminho_audio):
        return f"⚠️ Grave o Bloco {indice} antes de aprovar."
    destino = os.path.join(PASTA_VOZ, f"bloco_{indice}.wav")
    cmd = ["ffmpeg", "-y", "-i", caminho_audio, "-ar", "22050", "-ac", "1", destino]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return consolidar_voz_mestre()


def consolidar_voz_mestre() -> str:
    blocos = [os.path.join(PASTA_VOZ, f"bloco_{i}.wav") for i in (1, 2, 3)]
    aprovados = [b for b in blocos if os.path.exists(b)]
    if not aprovados:
        return "⚠️ Nenhum bloco aprovado ainda."
    lista_txt = os.path.join(PASTA_VOZ, "lista.txt")
    with open(lista_txt, "w", encoding="utf-8") as f:
        for arq in aprovados:
            f.write(f"file '{os.path.abspath(arq)}'\n")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lista_txt, "-c", "copy", VOZ_MESTRE]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return f"✅ {len(aprovados)}/3 blocos salvos na Voz Mestre!"


async def _gerar_edge_tts(texto: str, saida_mp3: str, rate_str: str, pitch_str: str):
    voz_pt = "pt-BR-AntonioNeural"
    comunicador = edge_tts.Communicate(texto, voz_pt, rate=rate_str, pitch=pitch_str)
    await comunicador.save(saida_mp3)


def sintetizar_narracao(
    texto: str,
    velocidade: float = 1.05,
    tom: float = 0.0,
    emocao: float = 0.75
) -> dict:
    texto_limpo = re.sub(r"\[.*?\]", "", texto or "").strip()
    if not texto_limpo:
        return {"ok": False, "erro": "Texto vazio para narração."}

    saida_mp3 = os.path.join(PASTA_VOZ, "narracao_gerada.mp3")
    if os.path.exists(saida_mp3):
        os.remove(saida_mp3)

    pct_vel = int((velocidade - 1.0) * 100)
    rate_str = f"{pct_vel:+d}%"
    hz_tom = int(tom * 10)
    pitch_str = f"{hz_tom:+d}Hz"

    try:
        asyncio.run(_gerar_edge_tts(texto_limpo, saida_mp3, rate_str, pitch_str))
        if os.path.exists(saida_mp3):
            return {"ok": True, "audio": saida_mp3}
        return {"ok": False, "erro": "Áudio não gerado."}
    except Exception as e:
        return {"ok": False, "erro": f"Erro na narração: {str(e)}"}
        
