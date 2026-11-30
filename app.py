import importlib
import gradio as gr

entrada_mod = importlib.import_module("modulos.1_entrada")
diretor_mod = importlib.import_module("modulos.2_diretor_ia")
voz_mod = importlib.import_module("modulos.3_estudio_voz")
avatar_mod = importlib.import_module("modulos.4_avatar_ia")
editor_mod = importlib.import_module("modulos.5_editor_master")

CSS_OLED = """
body, .gradio-container { background-color: #0B0E14 !important; color: #F8FAFC !important; }
.gr-box, .gr-panel { background-color: #151B28 !important; border: 1px solid #1E293B !important; border-radius: 16px !important; }
button.primary { background-color: #8B5CF6 !important; border: none !important; color: #FFFFFF !important; font-weight: 700 !important; }
"""


def executar_fluxo(link, arquivo_mp4, produto, dor, vel, tom, emocao):
    res_in = entrada_mod.processar_upload_mp4(arquivo_mp4) if arquivo_mp4 else entrada_mod.importar_por_link(link)
    if not res_in.get("ok"):
        return f"❌ {res_in.get('erro')}", "", None

    video_base = res_in["caminho"]
    roteiro = diretor_mod.gerar_roteiro_tiktok_shop(produto, dor) if produto.strip() else ""
    cortes = diretor_mod.extrair_cortes_narrativos(video_base, duracao_alvo=30)
    corte_top = cortes[0] if cortes else {"inicio": 0.0, "fim": 30.0, "roteiro": roteiro}
    texto_final = roteiro or corte_top.get("roteiro", "")

    res_edit = editor_mod.renderizar_master_vertical(video_base, corte_top["inicio"], corte_top["fim"], texto_final)
    if not res_edit.get("ok"):
        return f"❌ {res_edit.get('erro')}", texto_final, None

    return "✅ Vídeo 1080x1920 60FPS renderizado na GPU!", texto_final, res_edit["arquivo"]


with gr.Blocks(css=CSS_OLED, title="glichando Studio Pro") as app:
    gr.Markdown("## ⚡ glichando Studio Pro  |  `● GPU ONLINE`")

    with gr.Tabs():
        with gr.Tab("Estúdio"):
            link_in = gr.Textbox(label="Link YouTube, Twitch ou Kick", placeholder="Cole a URL aqui...")
            mp4_in = gr.File(label="Ou faça Upload MP4", file_types=[".mp4"])
            prod_in = gr.Textbox(label="Produto TikTok Shop (Opcional)", placeholder="Ex: Mini Projetor Portátil")
            dor_in = gr.Textbox(label="Dor do Público (Opcional)", placeholder="Ex: Tela pequena do celular")
            btn_gerar = gr.Button("🚀 Importar e Renderizar 1080x1920 60FPS", variant="primary")
            status_out = gr.Textbox(label="Status do Servidor", interactive=False)
            roteiro_out = gr.Textbox(label="Roteiro Gerado", lines=3)
            video_out = gr.Video(label="Preview Master 1080x1920")

        with gr.Tab("Identidade"):
            gr.Markdown("### 🎙️ Calibração de Voz por Blocos (Aprove só o que ficar bom)")
            status_voz = gr.Textbox(label="Status da Voz Mestre", value="Grave e aprove os 3 blocos abaixo.", interactive=False)

            gr.Markdown(f"**{voz_mod.TEXTOS_CALIBRACAO[0]}**")
            aud_1 = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Gravar Bloco 1")
            btn_b1 = gr.Button("✅ Aprovar e Salvar Bloco 1")

            gr.Markdown(f"**{voz_mod.TEXTOS_CALIBRACAO[1]}**")
            aud_2 = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Gravar Bloco 2")
            btn_b2 = gr.Button("✅ Aprovar e Salvar Bloco 2")

            gr.Markdown(f"**{voz_mod.TEXTOS_CALIBRACAO[2]}**")
            aud_3 = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Gravar Bloco 3")
            btn_b3 = gr.Button("✅ Aprovar e Salvar Bloco 3")

            gr.Markdown("### 🎛️ Mesa de Controle de Voz")
            vel_in = gr.Slider(0.8, 1.35, value=1.05, step=0.05, label="Velocidade da Fala")
            tom_in = gr.Slider(-3.0, 3.0, value=0.0, step=0.5, label="Tom da Voz (Grave / Agudo)")
            emo_in = gr.Slider(0.3, 1.0, value=0.75, step=0.05, label="Expressividade / Emoção")

            img_in = gr.Image(type="filepath", label="Foto Base do Avatar")
            btn_av = gr.Button("Salvar Imagem do Avatar")
            status_av = gr.Textbox(label="Status do Avatar", interactive=False)

        with gr.Tab("Galeria"):
            gr.Markdown("Seus vídeos renderizados em **1080x1920 60FPS** ficam prontos para baixar na aba Estúdio.")

    btn_b1.click(lambda a: voz_mod.aprovar_bloco_voz(1, a), inputs=[aud_1], outputs=[status_voz])
    btn_b2.click(lambda a: voz_mod.aprovar_bloco_voz(2, a), inputs=[aud_2], outputs=[status_voz])
    btn_b3.click(lambda a: voz_mod.aprovar_bloco_voz(3, a), inputs=[aud_3], outputs=[status_voz])
    btn_av.click(lambda i: avatar_mod.salvar_avatar_base(i).get("msg", "Salvo!"), inputs=[img_in], outputs=[status_av])
    btn_gerar.click(executar_fluxo, inputs=[link_in, mp4_in, prod_in, dor_in, vel_in, tom_in, emo_in], outputs=[status_out, roteiro_out, video_out])

if __name__ == "__main__":
    app.launch(share=True, server_name="0.0.0.0", server_port=7860)
    
