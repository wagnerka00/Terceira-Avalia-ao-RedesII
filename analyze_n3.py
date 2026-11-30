#!/usr/bin/env python3
"""Lê results/*.csv e gera tabela resumo + Gráfico 1 e 2 com barras de erro (desvio padrão amostral)."""
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

A = pd.read_csv("results/blocoA_raw.csv"); B = pd.read_csv("results/blocoB_raw.csv")
labA = {"E01": "CUBIC\nLAN", "E02": "CUBIC\nWAN (2% perda)", "E03": "BBR\nWAN (2% perda)"}
sa = A.groupby("id").agg(vazao_media=("vazao_mbps", "mean"), vazao_dp=("vazao_mbps", lambda x: x.std(ddof=1)),
                         retx_total=("retransmissoes", "sum")).reset_index()
sb = B.groupby(["id", "modo"]).agg(ttfb_medio=("ttfb_ms", "mean"),
                                   ttfb_dp=("ttfb_ms", lambda x: x.std(ddof=1))).reset_index()
sa.to_csv("results/resumo_blocoA.csv", index=False); sb.to_csv("results/resumo_blocoB.csv", index=False)
print(sa.round(2).to_string(index=False)); print(sb.round(2).to_string(index=False))

fig, ax = plt.subplots(figsize=(5.5, 3.6))
ax.bar([labA[i] for i in sa.id], sa.vazao_media, yerr=sa.vazao_dp, capsize=5, color=["#4c72b0", "#c44e52", "#55a868"])
ax.set_ylabel("Vazão média (Mbps)"); ax.set_title("Bloco A: CUBIC vs BBR (n=5, barras = ±1 DP)")
ax.set_yscale("log"); ax.grid(axis="y", alpha=.3); fig.tight_layout(); fig.savefig("results/grafico1_blocoA.png", dpi=200)

fig, ax = plt.subplots(figsize=(5.5, 3.6))
ax.bar(sb.modo.str.replace(" ", "\n", n=1), sb.ttfb_medio, yerr=sb.ttfb_dp, capsize=5, color=["#4c72b0", "#dd8452", "#55a868"])
for y in (50, 100, 150): ax.axhline(y, ls=":", c="gray", lw=.8)
ax.set_ylabel("TTFB médio (ms)"); ax.set_title("Bloco B: handshake (RTT=50 ms, n=5, ±1 DP)")
fig.tight_layout(); fig.savefig("results/grafico2_blocoB.png", dpi=200)

with open("results/tabela_resumo.tex", "w") as f:
    f.write(sa.round(2).to_latex(index=False)); f.write("\n"); f.write(sb.round(2).to_latex(index=False))
