import os
import shutil
import torch
from TTS.api import TTS

PASTA_VOZ = "workspace/voz"
os.makedirs(PASTA_VOZ, exist_ok=True)
_MOTOR_TTS = None


def _carregar_motor_voz():
    global _MOTOR_TTS
    if _MOTOR_TTS is None:
        dispositivo = "cuda" if torch.cuda.is_available() else "cpu"
        os.environ["COQUI_TOS_AGREED"] = "1"
        _MOTOR_TTS = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(dispositivo)
    return _MOTOR_TTS


def salvar_amostra_voz(caminho_audio: str) -> dict:
    if not caminho_audio or not os.path.exists(caminho_audio):
        return {"ok": False, "erro": "Arquivo de áudio não encontrado."}
    destino = os.path.join(PASTA_VOZ, "minha_voz_mestre.wav")
    shutil.copy2(caminho_audio, destino)
    return {"ok": True, "caminho": destino}


def clonar_narracao(texto: str, nome_saida: str = "narracao_final.wav") -> dict:
    amostra = os.path.join(PASTA_VOZ, "minha_voz_mestre.wav")
    if not os.path.exists(amostra):
        return {"ok": False, "erro": "Envie sua amostra de voz na aba Identidade primeiro."}
    if not texto or not texto.strip():
        return {"ok": False, "erro": "O roteiro para narração está vazio."}

    caminho_saida = os.path.join(PASTA_VOZ, nome_saida)
    try:
        motor = _carregar_motor_voz()
        motor.tts_to_file(
            text=texto.strip(),
            speaker_wav=amostra,
            language="pt",
            file_path=caminho_saida
        )
        return {"ok": True, "caminho": caminho_saida}
    except Exception as e:
        return {"ok": False, "erro": f"Erro ao gerar voz clonada: {str(e)}"}
      
