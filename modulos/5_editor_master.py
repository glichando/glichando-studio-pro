import os
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import VideoFileClip, ImageClip, CompositeVideoClip, vfx

PASTA_SAIDA = "workspace/galeria"
os.makedirs(PASTA_SAIDA, exist_ok=True)


def _criar_overlay_legenda(texto: str, largura: int = 1080, altura: int = 1920) -> np.ndarray:
    img = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    fonte = ImageFont.load_default()
    palavras = texto.strip().upper().split()
    linha = " ".join(palavras[:6]) if palavras else "GLICHANDO STUDIO PRO"
    caixa_y = int(altura * 0.72)
    draw.rounded_rectangle([90, caixa_y - 20, largura - 90, caixa_y + 90], radius=24, fill=(11, 14, 20, 210))
    draw.text((largura // 2, caixa_y + 35), linha, fill=(16, 185, 129, 255), font=fonte, anchor="mm")
    return np.array(img)


def aplicar_selo_antiban(clip: VideoFileClip) -> VideoFileClip:
    clip_limpo = clip.fx(vfx.colorx, 1.02)
    w, h = clip_limpo.size
    zoom = clip_limpo.resize(1.03)
    return zoom.crop(x_center=w * 1.03 / 2, y_center=h * 1.03 / 2, width=w, height=h)


def renderizar_master_vertical(caminho_video: str, roteiro: str = "", inicio: float = 0.0, fim: float = None) -> dict:
    if not caminho_video or not os.path.exists(caminho_video):
        return {"ok": False, "erro": "Vídeo base não encontrado para renderização."}

    nome_final = f"glichando_master_{int(time.time())}.mp4"
    caminho_saida = os.path.join(PASTA_SAIDA, nome_final)

    try:
        clip = VideoFileClip(caminho_video)
        if fim and fim > inicio:
            clip = clip.subclip(inicio, min(fim, clip.duration))

        clip_vertical = clip.resize(height=1920)
        if clip_vertical.w > 1080:
            clip_vertical = clip_vertical.crop(x_center=clip_vertical.w / 2, width=1080, height=1920)
        else:
            clip_vertical = clip_vertical.resize((1080, 1920))

        clip_seguro = aplicar_selo_antiban(clip_vertical)
        camadas = [clip_seguro]

        if roteiro.strip():
            overlay = ImageClip(_criar_overlay_legenda(roteiro)).set_duration(clip_seguro.duration)
            camadas.append(overlay)

        final = CompositeVideoClip(camadas, size=(1080, 1920))
        final.write_videofile(
            caminho_saida,
            fps=60,
            codec="libx264",
            audio_codec="aac",
            preset="fast",
            ffmpeg_params=["-map_metadata", "-1"],
            logger=None
        )
        clip.close()
        final.close()
        return {"ok": True, "caminho": caminho_saida, "selo": "ANTI-BAN ATIVO"}
    except Exception as e:
        return {"ok": False, "erro": f"Erro na renderização master: {str(e)}"}
      
