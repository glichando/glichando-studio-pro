import importlib.util
import os
import gradio as gr


def _carregar(nome, caminho):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


m_entrada = _carregar("entrada", "modulos/1_entrada.py")
m_diretor = _carregar("diretor", "modulos/2_diretor_ia.py")
m_voz = _carregar("voz", "modulos/3_estudio_voz.py")
m_avatar = _carregar("avatar", "modulos/4_avatar_ia.py")
m_editor = _carregar("editor", "modulos/5_editor_master.py")

CSS_OLED = """
body, .gradio-container { background-color: #0B0E14 !important; color: #FFFFFF !important; }
.gr-box, .gr-panel, .gr-form { background-color: #151B28 !important; border: 1px solid #1E293B !important; border-radius: 12px !important; }
button.primary { background: #8B5CF6 !important; color: #FFFFFF !important; border: none !important; font-weight: bold !important; }
.status-ok { color: #10B981 !important; font-weight: bold !important; }
"""


def fluxo_estudio(url, arquivo_mp4, apenas_cc, produto, dor):
    res = m_entrada.processar_upload_mp4(arquivo_mp4) if arquivo_mp4 else m_entrada.importar_por_link(url, apenas_cc)
    if not res["ok"]:
        return f"❌ {res['erro']}", "", None
    roteiro = m_diretor.gerar_roteiro_tiktok_shop(produto, dor)
    cortes = m_diretor.extrair_cortes_narrativos(res["caminho"])
    ini, fim = (cortes[0]["inicio"], cortes[0]["fim"]) if cortes else (0.0, 30.0)
    render = m_editor.renderizar_master_vertical(res["caminho"], roteiro, ini, fim)
    if not render["ok"]:
        return f"❌ {render['erro']}", roteiro, None
    return f"✅ Renderizado ({render['selo']})", roteiro, render["caminho"]


def listar_galeria():
    pasta = "workspace/galeria"
    if not os.path.exists(pasta):
        return []
    return [os.path.join(pasta, f) for f in sorted(os.listdir(pasta), reverse=True) if f.endswith(".mp4")]


with gr.Blocks(css=CSS_OLED, title="glichando Studio Pro") as app:
    gr.HTML("<div style='display:flex;justify-content:space-between;align-items:center;padding:8px 4px;'><b style='font-size:18px;color:#FFF;'>⚡ glichando Studio Pro</b><span style='background:rgba(16,185,129,0.15);color:#10B981;padding:4px 10px;border-radius:99px;font-size:12px;'>● GPU ONLINE</span></div>")

    with gr.Tabs():
        with gr.Tab("🎬 Estúdio"):
            url_in = gr.Textbox(label="Link YouTube, Twitch ou Kick", placeholder="Cole a URL aqui...")
            mp4_in = gr.File(label="Ou faça Upload MP4", file_types=[".mp4"])
            cc_in = gr.Checkbox(label="Apenas Creative Commons", value=True)
            prod_in = gr.Textbox(label="Produto TikTok Shop (Opcional)", placeholder="Ex: Mini Projetor Portátil")
            dor_in = gr.Textbox(label="Dor do Público", placeholder="Ex: assistir filmes no quarto sem TV")
            btn_criar = gr.Button("🚀 Importar e Renderizar 1080x1920 60FPS", variant="primary")
            status_out = gr.Textbox(label="Status do Pipeline", interactive=False)
            roteiro_out = gr.Textbox(label="Roteiro Gerado", lines=3)
            video_out = gr.Video(label="Preview Master")
            btn_criar.click(fluxo_estudio, [url_in, mp4_in, cc_in, prod_in, dor_in], [status_out, roteiro_out, video_out])

        with gr.Tab("🎙️ Identidade"):
            voz_in = gr.Audio(label="Sua Voz Mestre (1 a 3 min WAV/MP3)", type="filepath")
            btn_voz = gr.Button("Salvar Voz", variant="primary")
            avatar_in = gr.File(label="Foto ou Vídeo Base do Apresentador", file_types=[".mp4", ".jpg", ".png"])
            btn_avatar = gr.Button("Salvar Avatar", variant="primary")
            id_status = gr.Textbox(label="Status da Identidade", interactive=False)
            btn_voz.click(lambda a: f"✅ Voz salva!" if m_voz.salvar_amostra_voz(a)["ok"] else "❌ Erro no áudio", voz_in, id_status)
            btn_avatar.click(lambda f: f"✅ Avatar salvo!" if m_avatar.salvar_base_avatar(f)["ok"] else "❌ Erro na mídia", avatar_in, id_status)

        with gr.Tab("📂 Galeria"):
            btn_atualizar = gr.Button("🔄 Atualizar Galeria", variant="primary")
            galeria_out = gr.Gallery(label="Vídeos 1080x1920 60FPS (Selo Anti-Ban)", columns=2)
            btn_atualizar.click(listar_galeria, None, galeria_out)

app.launch(share=True, debug=False)
