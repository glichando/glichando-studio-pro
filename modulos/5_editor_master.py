import os
import re
import subprocess
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import AudioFileClip, CompositeVideoClip, ImageClip, VideoFileClip

PASTA_GALERIA = "workspace/galeria"
os.makedirs(PASTA_GALERIA, exist_ok=True)


def recorte_rapido_ffmpeg(entrada: str, inicio: float, fim: float, saida_temp: str) -> str:
    cmd = [
        "ffmpeg", "-y", "-ss", str(inicio), "-to", str(fim),
        "-i", entrada, "-c", "copy", saida_temp
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return saida_temp if os.path.exists(saida_temp) else entrada


def _gerar_placa_legenda(frase: str, largura: int) -> np.ndarray:
    img = Image.new("RGBA", (largura, 260), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    try:
        fonte = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54)
    except Exception:
        fonte = ImageFont.load_default()

    linhas, atual = [], []
    for p in frase.split():
        atual.append(p)
        if len(" ".join(atual)) > 22:
            linhas.append(" ".join(atual))
            atual = []
    if atual:
        linhas.append(" ".join(atual))

    y = 30
    for linha in linhas[:3]:
        bbox = draw.textbbox((0, 0), linha, font=fonte)
        w_txt = bbox - bbox
        x = (largura - w_txt) // 2
        draw.text((x, y), linha, font=fonte, fill=(255, 230, 0, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255))
        y += 68
    return np.array(img)


def _criar_legendas_dinamicas(texto: str, duracao: float, largura: int) -> list:
    limpo = re.sub(r"\[.*?\]", "", texto or "").strip()
    palavras = limpo.split()
    if not palavras:
        return []
    blocos = [" ".join(palavras[i:i + 5]).upper() for i in range(0, len(palavras), 5)]
    tempo_bloco = duracao / max(1, len(blocos))
    return [
        ImageClip(_gerar_placa_legenda(f, largura))
        .set_start(i * tempo_bloco)
        .set_duration(tempo_bloco)
        .set_position(("center", 1250))
        for i, f in enumerate(blocos)
    ]


def renderizar_master_vertical(
    caminho_video: str,
    inicio: float = 0.0,
    fim: float = 30.0,
    roteiro: str = "",
    caminho_voz: str = "",
    usar_legenda: bool = True
) -> dict:
    if not caminho_video or not os.path.exists(caminho_video):
        return {"ok": False, "erro": "Vídeo base inválido para renderização."}

    timestamp = int(time.time())
    trecho_temp = os.path.join(PASTA_GALERIA, f"temp_{timestamp}.mp4")
    saida = os.path.join(PASTA_GALERIA, f"master_{timestamp}.mp4")
    fonte = recorte_rapido_ffmpeg(caminho_video, inicio, fim, trecho_temp)

    try:
        with VideoFileClip(fonte) as clipe:
            duracao_max = min(clipe.duration, max(1.0, fim - inicio))
            corte = clipe.subclip(0, duracao_max)
            largura_alvo, altura_alvo = 1080, 1920
            escala = max(largura_alvo / corte.w, altura_alvo / corte.h)
            corte = corte.resize(escala).crop(
                x_center=corte.w / 2, y_center=corte.h / 2,
                width=largura_alvo, height=altura_alvo
            )
            corte = corte.fl_image(lambda img: (img * 1.02).clip(0, 255).astype("uint8"))

            if caminho_voz and os.path.exists(caminho_voz):
                audio_novo = AudioFileClip(caminho_voz)
                corte = corte.set_audio(audio_novo.subclip(0, min(audio_novo.duration, corte.duration)))

            camadas = [corte]
            if usar_legenda and roteiro.strip():
                camadas.extend(_criar_legendas_dinamicas(roteiro, corte.duration, largura_alvo))

            final = CompositeVideoClip(camadas) if len(camadas) > 1 else corte
            try:
                final.write_videofile(
                    saida, fps=60, codec="h264_nvenc", audio_codec="aac",
                    ffmpeg_params=["-preset", "p2", "-pix_fmt", "yuv420p"],
                    verbose=False, logger=None
                )
            except Exception:
                final.write_videofile(
                    saida, fps=60, codec="libx264", audio_codec="aac",
                    preset="ultrafast", verbose=False, logger=None
                )

        if os.path.exists(trecho_temp):
            os.remove(trecho_temp)
        return {"ok": True, "arquivo": saida}
    except Exception as e:
        return {"ok": False, "erro": f"Erro na renderização GPU: {str(e)}"}
        
