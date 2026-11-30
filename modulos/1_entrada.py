import os
import shutil
import subprocess
import yt_dlp

PASTA_ENTRADA = "workspace/entrada"
os.makedirs(PASTA_ENTRADA, exist_ok=True)
ARGS_YT = {"youtube": {"player_client": ["web", "android"]}}


def verificar_creative_commons(info: dict) -> bool:
    licenca = str(info.get("license", "")).lower()
    descricao = str(info.get("description", "")).lower()
    termos = ["creative commons", "cc by", "cc-by", "atribuição"]
    return any(t in licenca or t in descricao for t in termos)


def obter_previa_link(url: str) -> dict:
    if not url or not url.startswith(("http://", "https://")):
        return {"ok": False, "erro": "Cole um link válido para ver a prévia."}
    opts = {"quiet": True, "no_warnings": True, "skip_download": True, "extractor_args": ARGS_YT}
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
        eh_cc = verificar_creative_commons(info)
        duracao_min = round(info.get("duration", 0) / 60, 1)
        return {
            "ok": True,
            "titulo": info.get("title", "Sem título"),
            "capa": info.get("thumbnail", ""),
            "duracao": f"{duracao_min} min",
            "licenca": "✅ Creative Commons (Livre)" if eh_cc else "⚠️ Licença Padrão (Direitos Autorais)",
            "eh_cc": eh_cc
        }
    except Exception as e:
        return {"ok": False, "erro": f"Não foi possível ler o link: {str(e)}"}


def baixar_apenas_audio(url: str) -> dict:
    for arq in os.listdir(PASTA_ENTRADA):
        if arq.startswith("audio_analise"):
            os.remove(os.path.join(PASTA_ENTRADA, arq))
    saida = os.path.join(PASTA_ENTRADA, "audio_analise.%(ext)s")
    opts = {"format": "bestaudio/best", "outtmpl": saida, "quiet": True, "extractor_args": ARGS_YT}
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            dados = ydl.extract_info(url, download=True)
            arq = ydl.prepare_filename(dados)
        return {"ok": True, "audio": arq, "titulo": dados.get("title", "Audio")}
    except Exception as e:
        return {"ok": False, "erro": f"Falha ao extrair áudio leve: {str(e)}"}


def baixar_trecho_video(url: str, inicio: float, fim: float, saida_mp4: str) -> bool:
    if os.path.exists(saida_mp4):
        os.remove(saida_mp4)
    opts = {"format": "best[ext=mp4]/best", "quiet": True, "extractor_args": ARGS_YT}
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
            stream_url = info.get("url", "")
        if not stream_url:
            return False
        ff = ["ffmpeg", "-y", "-ss", str(inicio), "-to", str(fim), "-i", stream_url, "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", saida_mp4]
        subprocess.run(ff, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return os.path.exists(saida_mp4)
    except Exception:
        return False


def processar_upload_mp4(caminho_temp: str) -> dict:
    if not caminho_temp or not os.path.exists(caminho_temp):
        return {"ok": False, "erro": "Arquivo MP4 não encontrado."}
    nome = os.path.basename(caminho_temp).replace(" ", "_")
    destino = os.path.join(PASTA_ENTRADA, nome)
    shutil.copy2(caminho_temp, destino)
    return {"ok": True, "caminho": destino, "titulo": nome}
    
