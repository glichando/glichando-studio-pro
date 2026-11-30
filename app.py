import importlib
import os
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


def mostrar_previa(url):
    res = entrada_mod.obter_previa_link(url)
    if not res.get("ok"):
        return None, f"❌ {res.get('erro')}"
    resumo = f"🎬 {res['titulo']}\n⏱️ Duração: {res['duracao']}  |  {res['licenca']}"
    return res["capa"] or None, resumo


def executar_fluxo(link, arquivo_mp4, produto, dor, usar_voz, usar_legenda, qtd_cortes, vel, tom, emocao):
    caminho_analise, caminho_video, eh_link = "", "", False
    if arquivo_mp4:
        res_up = entrada_mod.processar_upload_mp4(arquivo_mp4)
        if not res_up.get("ok"):
            return f"❌ {res_up.get('erro')}", "", None, []
        caminho_analise = caminho_video = res_up["caminho"]
    else:
        res_aud = entrada_mod.baixar_apenas_audio(link)
        if not res_aud.get("ok"):
            return f"❌ {res_aud.get('erro')}", "", None, []
        caminho_analise, eh_link = res_aud["audio"], True

    roteiro_shop = diretor_mod.gerar_roteiro_tiktok_shop(produto, dor) if produto.strip() else ""
    cortes = diretor_mod.extrair_cortes_narrativos(caminho_analise, duracao_alvo=30, qtd_cortes=int(qtd_cortes))
    gerados, texto_exibir = [], roteiro_shop

    for idx, c in enumerate(cortes):
        fala = roteiro_shop or c.get("roteiro", "")
        if idx == 0 and fala:
            texto_exibir = fala
        arq_voz = ""
        if usar_voz and fala:
            res_v = voz_mod.sintetizar_narracao(fala, vel, tom, emocao)
            if res_v.get("ok"):
                arq_voz = res_v["audio"]

        fonte_corte = f"workspace/entrada/corte_{idx}.mp4" if eh_link else caminho_video
        if eh_link and not entrada_mod.baixar_trecho_video(link, c["inicio"], c["fim"], fonte_corte):
            continue

        res_ed = editor_mod.renderizar_master_vertical(
            fonte_corte, 0.0 if eh_link else c["inicio"],
            (c["fim"] - c["inicio"]) if eh_link else c["fim"],
            fala, arq_voz, usar_legenda
        )
        if res_ed.get("ok"):
            gerados.append(res_ed["arquivo"])

    if not gerados:
        return "❌ Não foi possível gerar os cortes deste link.", texto_exibir, None, []
    return f"✅ {len(gerados)} vídeo(s) 1080x1920 60FPS pronto(s) na GPU!", texto_exibir, gerados, gerados


with gr.Blocks(css=CSS_OLED, title="glichando Studio Pro") as app:
    gr.Markdown("## ⚡ glichando Studio Pro  |  `● GPU ONLINE`")
    with gr.Tabs():
        with gr.Tab("Estúdio"):
            link_in = gr.Textbox(label="Link YouTube, Twitch ou Kick", placeholder="Cole a URL aqui...")
            btn_previa = gr.Button("🔍 Ver Prévia e Direitos Autorais (Sem Baixar Vídeo)")
            capa_out = gr.Image(label="Capa do Vídeo", height=180, interactive=False)
            info_previa = gr.Textbox(label="Informações e Direitos Autorais", interactive=False)
            mp4_in = gr.File(label="Ou faça Upload MP4", file_types=[".mp4"])
            prod_in = gr.Textbox(label="Produto TikTok Shop (Opcional)", placeholder="Ex: Mini Projetor Portátil")
            dor_in = gr.Textbox(label="Dor do Público (Opcional)", placeholder="Ex: Tela pequena do celular")
            with gr.Row():
                chk_voz = gr.Checkbox(label="🎙️ Narrar Roteiro com IA", value=True)
                chk_leg = gr.Checkbox(label="💬 Legendas Dinâmicas", value=True)
                qtd_in = gr.Slider(1, 5, value=2, step=1, label="Qtd. Cortes")
            btn_gerar = gr.Button("🚀 Produzir Vídeos 1080x1920 60FPS", variant="primary")
            status_out = gr.Textbox(label="Status do Servidor", interactive=False)
            roteiro_out = gr.Textbox(label="Roteiro / Fala Extraída", lines=3)
            video_out = gr.Video(label="Preview Master 1080x1920")

        with gr.Tab("Identidade"):
            gr.Markdown("### 🎙️ Calibração de Voz por Blocos")
            status_voz = gr.Textbox(label="Status da Voz Mestre", value="Aprove os 3 blocos abaixo.", interactive=False)
            gr.Markdown(f"**{voz_mod.TEXTOS_CALIBRACAO}**")
            aud_1 = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Bloco 1")
            btn_b1 = gr.Button("✅ Salvar Bloco 1")
            gr.Markdown(f"**{voz_mod.TEXTOS_CALIBRACAO}**")
            aud_2 = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Bloco 2")
            btn_b2 = gr.Button("✅ Salvar Bloco 2")
            gr.Markdown(f"**{voz_mod.TEXTOS_CALIBRACAO}**")
            aud_3 = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Bloco 3")
            btn_b3 = gr.Button("✅ Salvar Bloco 3")
            vel_in = gr.Slider(0.8, 1.35, value=1.05, step=0.05, label="Velocidade")
            tom_in = gr.Slider(-3.0, 3.0, value=0.0, step=0.5, label="Tom")
            emo_in = gr.Slider(0.3, 1.0, value=0.75, step=0.05, label="Emoção")
            img_in = gr.Image(type="filepath", label="Foto Base do Avatar")
            btn_av = gr.Button("Salvar Imagem do Avatar")
            status_av = gr.Textbox(label="Status do Avatar", interactive=False)

        with gr.Tab("Galeria"):
            galeria_out = gr.Files(label="📥 Todos os Vídeos Renderizados (Toque para Baixar)")

    btn_previa.click(mostrar_previa, inputs=[link_in], outputs=[capa_out, info_previa])
    btn_b1.click(lambda a: voz_mod.aprovar_bloco_voz(1, a), inputs=[aud_1], outputs=[status_voz])
    btn_b2.click(lambda a: voz_mod.aprovar_bloco_voz(2, a), inputs=[aud_2], outputs=[status_voz])
    btn_b3.click(lambda a: voz_mod.aprovar_bloco_voz(3, a), inputs=[aud_3], outputs=[status_voz])
    btn_av.click(lambda i: avatar_mod.salvar_avatar_base(i).get("msg", "Salvo!"), inputs=[img_in], outputs=[status_av])
    btn_gerar.click(
        executar_fluxo,
        inputs=[link_in, mp4_in, prod_in, dor_in, chk_voz, chk_leg, qtd_in, vel_in, tom_in, emo_in],
        outputs=[status_out, roteiro_out, video_out, galeria_out]
    )

if __name__ == "__main__":
    app.launch(share=True, server_name="0.0.0.0", server_port=7860)
    
