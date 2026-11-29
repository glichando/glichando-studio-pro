import os
import shutil
import yt_dlp

PASTA_ENTRADA = "workspace/entrada"
os.makedirs(PASTA_ENTRADA, exist_ok=True)


def verificar_creative_commons(info: dict) -> bool:
    licenca = str(info.get("license", "")).lower()
    descricao = str(info.get("description", "")).lower()
    termos_cc = ["creative commons", "cc by", "cc-by", "atribuição"]
    return any(termo in licenca or termo in descricao for termo in termos_cc)


def processar_upload_mp4(caminho_temp: str) -> dict:
    if not caminho_temp or not os.path.exists(caminho_temp):
        return {"ok": False, "erro": "Arquivo MP4 não encontrado."}
    nome_limpo = os.path.basename(caminho_temp).replace(" ", "_")
    destino = os.path.join(PASTA_ENTRADA, nome_limpo)
    shutil.copy2(caminho_temp, destino)
    return {"ok": True, "caminho": destino, "titulo": nome_limpo}


def importar_por_link(url: str, apenas_cc: bool = True) -> dict:
    if not url or not url.startswith(("http://", "https://")):
        return {"ok": False, "erro": "Insira uma URL válida (YouTube, Twitch ou Kick)."}

    opcoes_info = {"quiet": True, "no_warnings": True, "skip_download": True}
    try:
        with yt_dlp.YoutubeDL(opcoes_info) as ydl:
            info = ydl.extract_info(url, download=False)

        if apenas_cc and not verificar_creative_commons(info):
            return {
                "ok": False,
                "erro": "Bloqueado pelo filtro: vídeo sem licença Creative Commons."
            }

        saida = os.path.join(PASTA_ENTRADA, "%(id)s.%(ext)s")
        opcoes_download = {
            "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "outtmpl": saida,
            "quiet": True,
            "merge_output_format": "mp4"
        }
        with yt_dlp.YoutubeDL(opcoes_download) as ydl:
            dados = ydl.extract_info(url, download=True)
            arquivo_final = ydl.prepare_filename(dados)
            if not arquivo_final.endswith(".mp4"):
                arquivo_final = os.path.splitext(arquivo_final)[0] + ".mp4"

        return {
            "ok": True,
            "caminho": arquivo_final,
            "titulo": dados.get("title", "Video_Importado")
        }
    except Exception as e:
        return {"ok": False, "erro": f"Falha ao importar link: {str(e)}"}
      w
