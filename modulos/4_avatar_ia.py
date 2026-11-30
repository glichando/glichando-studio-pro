import os
import shutil

PASTA_AVATAR = "workspace/identidade"
os.makedirs(PASTA_AVATAR, exist_ok=True)
AVATAR_MESTRE = os.path.join(PASTA_AVATAR, "avatar_mestre.png")


def salvar_avatar_base(caminho_img: str) -> dict:
    if not caminho_img or not os.path.exists(caminho_img):
        return {"ok": False, "msg": "⚠️ Selecione ou tire uma foto antes de salvar."}
    shutil.copy2(caminho_img, AVATAR_MESTRE)
    return {"ok": True, "msg": "✅ Foto Base do Avatar salva com sucesso!"}


def gerar_video_avatar(caminho_audio: str, saida_video: str) -> dict:
    if not os.path.exists(AVATAR_MESTRE):
        return {"ok": False, "erro": "Salve a Foto Base do Avatar primeiro."}
    return {"ok": True, "imagem": AVATAR_MESTRE, "audio": caminho_audio}
    
