import os
import shutil
import subprocess
from moviepy.editor import AudioFileClip, ImageClip, VideoFileClip

PASTA_AVATAR = "workspace/avatar"
os.makedirs(PASTA_AVATAR, exist_ok=True)


def salvar_base_avatar(caminho_midia: str) -> dict:
    if not caminho_midia or not os.path.exists(caminho_midia):
        return {"ok": False, "erro": "Imagem ou vídeo do avatar não encontrado."}
    ext = os.path.splitext(caminho_midia).lower()
    if ext not in [".mp4", ".jpg", ".jpeg", ".png"]:
        return {"ok": False, "erro": "Use foto (.jpg/.png) ou vídeo (.mp4)."}
    destino = os.path.join(PASTA_AVATAR, f"avatar_mestre{ext}")
    shutil.copy2(caminho_midia, destino)
    return {"ok": True, "caminho": destino}


def _buscar_avatar_salvo() -> str:
    for ext in [".mp4", ".png", ".jpg", ".jpeg"]:
        candidato = os.path.join(PASTA_AVATAR, f"avatar_mestre{ext}")
        if os.path.exists(candidato):
            return candidato
    return ""


def animar_avatar_apresentador(caminho_audio: str, nome_saida: str = "avatar_falando.mp4") -> dict:
    avatar_base = _buscar_avatar_salvo()
    if not avatar_base:
        return {"ok": False, "erro": "Envie a foto ou vídeo do apresentador na aba Identidade."}
    if not os.path.exists(caminho_audio):
        return {"ok": False, "erro": "Áudio da narração não encontrado."}

    saida = os.path.join(PASTA_AVATAR, nome_saida)
    script_lipsync = "motores/Wav2Lip/inference.py"

    try:
        if os.path.exists(script_lipsync):
            cmd = [
                "python", script_lipsync,
                "--checkpoint_path", "motores/Wav2Lip/checkpoints/wav2lip_gan.pth",
                "--face", avatar_base,
                "--audio", caminho_audio,
                "--outfile", saida
            ]
            subprocess.run(cmd, check=True)
            return {"ok": True, "caminho": saida, "modo": "lipsync_neural"}

        with AudioFileClip(caminho_audio) as audio:
            if avatar_base.endswith(".mp4"):
                clip = VideoFileClip(avatar_base).without_audio().loop(duration=audio.duration)
            else:
                clip = ImageClip(avatar_base).set_duration(audio.duration)
            final = clip.set_audio(audio)
            final.write_videofile(saida, fps=30, codec="libx264", audio_codec="aac", logger=None)
        return {"ok": True, "caminho": saida, "modo": "apresentador_base"}
    except Exception as e:
        return {"ok": False, "erro": f"Falha ao animar avatar: {str(e)}"}
      
