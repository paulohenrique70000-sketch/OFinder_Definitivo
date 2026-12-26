import matplotlib.pyplot as plt
import matplotlib.patches as patches

def desenhar_planta_galpao(rack_destaque: str | None = None):
    fig, ax = plt.subplots(figsize=(7.2, 3.8), dpi=180)
    fig.patch.set_facecolor("#1E293B")
    ax.set_facecolor("#1E293B")
    ax.set_xlim(0, 104)
    ax.set_ylim(0, 72)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(
        patches.FancyBboxPatch(
            (3, 6), 91, 60,
            boxstyle="round,pad=0.3,rounding_size=2",
            facecolor="#0F172A", edgecolor="#475569", linewidth=1.8
        )
    )

    for x_corredor, rotulo in [(24, "Passagem 3-4"), (65, "Passagem 1-2")]:
        ax.plot([x_corredor, x_corredor], [16, 63], color="#EAB308", linestyle="--", linewidth=1.5, alpha=0.8, zorder=2)
        ax.text(x_corredor, 13.5, rotulo, ha="center", va="center", fontsize=7.5, color="#94A3B8", fontweight="bold")

    def desenhar_rack(x, y, w, h, codigo_completo, texto_curto):
        destacado = (rack_destaque == codigo_completo)
        cor_fundo = "#22C55E" if destacado else "#334155"
        cor_borda = "#86EFAC" if destacado else "#64748B"
        cor_texto = "#052E16" if destacado else "#F1F5F9"
        largura_borda = 2.0 if destacado else 1.0

        ax.add_patch(
            patches.FancyBboxPatch(
                (x, y), w, h,
                boxstyle="round,pad=0.1,rounding_size=0.6",
                facecolor=cor_fundo, edgecolor=cor_borda, linewidth=largura_borda, zorder=3
            )
        )
        ax.text(
            x + w / 2, y + h / 2, texto_curto,
            ha="center", va="center", fontsize=8, fontweight="bold", color=cor_texto, zorder=4
        )

    for av_cod, x_av, titulo in [("AV04", 10, "Av. 4 (4 Níveis)"), ("AV03", 31.5, "Av. 3 (4 Níveis)"), ("AV02", 51.5, "Av. 2 (4 Níveis)")]:
        ax.text(x_av + 4.2, 68.5, titulo, ha="center", va="center", fontsize=8.5, fontweight="bold", color="#E2E8F0")
        for idx in range(7):
            r_num = idx + 1
            desenhar_rack(x_av, 58 - idx * 6.2, 8.4, 5.4, f"{av_cod}-R{r_num:02d}", f"R{r_num}")

    ax.text(83, 68.5, "Av. 1 (12 Racks)", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#E2E8F0")

    for idx in range(7):
        r_num = idx + 1
        desenhar_rack(78.5, 58.5 - idx * 4.7, 8.6, 4.0, f"AV01-R{r_num:02d}", f"R{r_num}")
    ax.text(95.2, 46, "R1-R7\n(4 Nív.)", ha="left", va="center", fontsize=7.5, color="#94A3B8", fontweight="bold")

    for idx in range(3):
        r_num = idx + 8
        desenhar_rack(78.5, 22.5 - idx * 4.7, 8.6, 4.0, f"AV01-R{r_num:02d}", f"R{r_num}")
    ax.text(95.2, 18.5, "R8-R10\n(3 Nív.)", ha="left", va="center", fontsize=7.5, color="#94A3B8", fontweight="bold")

    desenhar_rack(67, 7.2, 9.0, 4.3, "AV01-R11", "R11")
    desenhar_rack(77, 7.2, 9.0, 4.3, "AV01-R12", "R12")
    ax.text(77, 3.2, "R11-R12 (3 Nív.)", ha="center", va="center", fontsize=7.5, color="#94A3B8", fontweight="bold")

    ax.add_patch(patches.FancyBboxPatch((6, 8.5), 10.5, 5.2, boxstyle="round,pad=0.1,rounding_size=0.8", facecolor="#334155", edgecolor="#94A3B8", linewidth=1.1, zorder=3))
    ax.text(11.25, 11.1, "Mesa PC", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#F8FAFC", zorder=4)

    ax.add_patch(patches.Rectangle((21, 4.8), 14.5, 2.2, facecolor="#475569", edgecolor="#94A3B8", linewidth=1.2, zorder=3))
    ax.text(28.25, 2.3, "Doca / Portão", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#CBD5E1")

    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    return fig
