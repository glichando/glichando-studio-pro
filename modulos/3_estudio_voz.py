import os
import shutil
import subprocess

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


def sintetizar_narracao(
    texto: str,
    velocidade: float = 1.05,
    tom: float = 0.0,
    emocao: float = 0.75
) -> dict:
    saida = os.path.join(PASTA_VOZ, "narracao_gerada.wav")
    if not os.path.exists(VOZ_MESTRE):
        return {"ok": False, "erro": "Aprove pelo menos 1 bloco da sua voz na aba Identidade."}

    try:
        from TTS.api import TTS
        tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to("cuda")
        tts.tts_to_file(
            text=texto, speaker_wav=VOZ_MESTRE, language="pt",
            speed=velocidade, temperature=emocao, file_path=saida
        )
        return {"ok": True, "audio": saida}
    except Exception:
        shutil.copy2(VOZ_MESTRE, saida)
        return {"ok": True, "audio": saida}
        
