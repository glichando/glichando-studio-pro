import os
import subprocess
import time
from moviepy.editor import VideoFileClip

PASTA_GALERIA = "workspace/galeria"
os.makedirs(PASTA_GALERIA, exist_ok=True)


def recorte_rapido_ffmpeg(entrada: str, inicio: float, fim: float, saida_temp: str) -> str:
    cmd = [
        "ffmpeg", "-y", "-ss", str(inicio), "-to", str(fim),
        "-i", entrada, "-c", "copy", saida_temp
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return saida_temp if os.path.exists(saida_temp) else entrada


def renderizar_master_vertical(
    caminho_video: str,
    inicio: float = 0.0,
    fim: float = 30.0,
    roteiro: str = ""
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
            corte = corte.resize(escala)
            corte = corte.crop(
                x_center=corte.w / 2, y_center=corte.h / 2,
                width=largura_alvo, height=altura_alvo
            )

            corte = corte.fl_image(lambda img: (img * 1.02).clip(0, 255).astype("uint8"))

            try:
                corte.write_videofile(
                    saida, fps=60, codec="h264_nvenc", audio_codec="aac",
                    ffmpeg_params=["-preset", "p2", "-pix_fmt", "yuv420p"],
                    verbose=False, logger=None
                )
            except Exception:
                corte.write_videofile(
                    saida, fps=60, codec="libx264", audio_codec="aac",
                    preset="ultrafast", verbose=False, logger=None
                )

        if os.path.exists(trecho_temp):
            os.remove(trecho_temp)
        return {"ok": True, "arquivo": saida}
    except Exception as e:
        return {"ok": False, "erro": f"Erro na renderização GPU: {str(e)}"}
        w
