from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

base_dir = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
csv_path = base_dir / "query_1.csv"

df_q1 = pd.read_csv(csv_path)
df_q1.columns = df_q1.columns.str.strip().str.lower()

#1. Conversão da coluna "salary" para numérico, tratando valores inválidos como NaN
df_q1["salary"] = pd.to_numeric(df_q1["salary"], errors="coerce")

# 2. Análise Exploratória de Dados (EDA) simples
print("=== DIMENSÕES (linhas, colunas) ===")
print(df_q1.shape)

print("\n=== TIPOS DE DADOS ===")
print(df_q1.dtypes)

print("\n=== VALORES AUSENTES (NULOS) POR COLUNA ===")
print(df_q1.isna().sum())

print("\n=== PRIMEIRAS LINHAS ===")
print(df_q1.head())

# 3. Estatísticas básicas (média, mediana, mínimo, máximo)
print("\n=== RESUMO GERAL DO SALÁRIO ===")
resumo_geral = df_q1["salary"].agg(["count", "mean", "median", "min", "max"]).rename(
    index={"count": "n", "mean": "media", "median": "mediana", "min": "minimo", "max": "maximo"}
)
print(resumo_geral.round(2))

print("\n=== ESTATÍSTICAS POR DEPARTAMENTO E CARGO ===")
stats_dept_cargo = (
    df_q1.groupby(["department_name", "job_title"], dropna=False)["salary"]
    .agg(
        n="count",
        media="mean",
        mediana="median",
        minimo="min",
        maximo="max",
    )
    .reset_index()
    .sort_values(by=["department_name", "mediana"], ascending=[True, False])
)
print(stats_dept_cargo.round(2).to_string(index=False))

print("\n=== ESTATÍSTICAS POR CARGO ===")
stats_cargo = (
    df_q1.groupby("job_title", dropna=False)["salary"]
    .agg(
        n="count",
        media="mean",
        mediana="median",
        minimo="min",
        maximo="max",
    )
    .reset_index()
    .sort_values(by="mediana", ascending=True)
)
print(stats_cargo.round(2).to_string(index=False))

# 4. Boxplot: salário por cargo com (n=...) ao lado de cada cargo
# Ordena do menor para o maior n ou mediana; aqui ordenamos pela mediana para facilitar leitura
ordem_cargos = stats_cargo["job_title"].tolist()
contagens_n = dict(zip(stats_cargo["job_title"], stats_cargo["n"]))

grupos_salarios = [
    df_q1.loc[df_q1["job_title"] == cargo, "salary"].dropna().values
    for cargo in ordem_cargos
]
rotulos_eixo = [f"{cargo} (n={contagens_n[cargo]})" for cargo in ordem_cargos]

fig, ax = plt.subplots(figsize=(10, max(5, len(ordem_cargos) * 0.45)))

ax.boxplot(
    grupos_salarios,
    vert=False,
    patch_artist=True,
    tick_labels=rotulos_eixo,
)

ax.set_title("Distribuição Salarial por Cargo (Query 1)", fontsize=13, fontweight="bold")
ax.set_xlabel("Salário")
ax.set_ylabel("Cargo (n)")
ax.grid(axis="x", linestyle="--", alpha=0.5)



# 5. Salvar o plot em arquivo PNG
output_dir = base_dir / "output"
output_dir.mkdir(parents=True, exist_ok=True)

output_path = output_dir / "boxplot_salario_por_cargo.png"
plt.tight_layout()
plt.savefig(output_path, dpi=300, bbox_inches="tight")
plt.show()

# 6. Verificar salários de Sales Representative com comissão
df_q1["commission_pct"] = pd.to_numeric(df_q1["commission_pct"], errors="coerce")
df_q1["salario_total"] = df_q1["salary"] * (1 + df_q1["commission_pct"].fillna(0))

# 7. Filtra apenas registros que possuem comissão preenchida (ex.: Sales Representative e Sales Manager)
df_comissao = df_q1[df_q1["commission_pct"].notna()].copy()

stats_comissao = (
    df_comissao.groupby("job_title", dropna=False)["salario_total"]
    .agg(
        n="count",
        media="mean",
        mediana="median",
        minimo="min",
        maximo="max",
    )
    .reset_index()
)
print("\n=== SALÁRIO COM COMISSÃO (CARGOS COMISSIONADOS) ===")
print(stats_comissao.round(2).to_string(index=False))

# 8. Comparação em pares (Base / Com comissão) para cada cargo comissionado
cargos_comissionados = stats_comissao["job_title"].tolist()
grupos_comissao = []
rotulos_comissao = []

for cargo in cargos_comissionados:
    sub = df_comissao[df_comissao["job_title"] == cargo]
    n_cargo = len(sub)

    grupos_comissao.append(sub["salary"].dropna().values)
    rotulos_comissao.append(f"{cargo} - Base (n={n_cargo})")

    grupos_comissao.append(sub["salario_total"].dropna().values)
    rotulos_comissao.append(f"{cargo} - Com comissão (n={n_cargo})")

fig2, ax = plt.subplots(figsize=(10, max(4.5, len(rotulos_comissao) * 0.6)))
ax.boxplot(
    grupos_comissao,
    vert=False,
    patch_artist=True,
    tick_labels=rotulos_comissao,
    boxprops=dict(facecolor="#A8D5BA", alpha=0.85),
)

ax.set_title("Salário Base vs. Salário com Comissão — Cargos Comissionados", fontsize=12, fontweight="bold")
ax.set_xlabel("Salário")
ax.grid(axis="x", linestyle="--", alpha=0.5)

# 9. Salvar o plot em arquivo PNG
plt.tight_layout()
fig2.savefig(output_dir / "02_boxplot_salario_comissao.png", dpi=300, bbox_inches="tight")
plt.show()
plt.close(fig2)


#10. Analisar distribuição de salários por tipo de cargo (Managers, Sales & Representatives, Clerks e Especialistas)

import numpy as np

# 1. Função para classificar os cargos em 4 grupos
def classificar_grupo(cargo):
    if "Manager" in cargo:
        return "Managers"
    elif "Clerk" in cargo:
        return "Clerks"
    elif cargo == "Sales Representative":
        return "Sales Representatives"
    else:
        return "Especialistas / Outros"

df_q1["grupo_cargo"] = df_q1["job_title"].apply(classificar_grupo)

# Resumo estatístico dos 4 grupos
stats_grupos = (
    df_q1.groupby("grupo_cargo")["salary"]
    .agg(n="count", media="mean", mediana="median", minimo="min", maximo="max")
    .reset_index()
    .sort_values(by="mediana", ascending=False)
)
print("\n=== ESTATÍSTICAS POR GRUPO DE CARGO ===")
print(stats_grupos.round(2).to_string(index=False))

# 2. Configuração do Histograma (2x2 com bins alinhados)
ordem_grupos = ["Managers", "Sales Representatives", "Especialistas / Outros", "Clerks"]
cores = ["#2b5c8f", "#388e3c", "#f57c00", "#7b1fa2"]

# Bins fixos de 1000 em 1000 (de 2000 a 14000) para facilitar comparação visual
bins = np.arange(2000, 15000, 1000)

fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
axes = axes.flatten()

for idx, (grupo, cor) in enumerate(zip(ordem_grupos, cores)):
    ax = axes[idx]
    dados = df_q1.loc[df_q1["grupo_cargo"] == grupo, "salary"].dropna()
    n_grupo = len(dados)
    mediana = dados.median()
    media = dados.mean()

    ax.hist(dados, bins=bins, color=cor, edgecolor="black", alpha=0.8)
    ax.axvline(mediana, color="red", linestyle="--", linewidth=1.5, label=f"Mediana: {mediana:,.0f}")
    ax.axvline(media, color="black", linestyle=":", linewidth=1.5, label=f"Média: {media:,.0f}")

    ax.set_title(f"{grupo} (n={n_grupo})", fontsize=11, fontweight="bold")
    ax.set_ylabel("Frequência (n)")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(fontsize=9)

# Rótulo do eixo X apenas na linha de baixo
axes[2].set_xlabel("Salário")
axes[3].set_xlabel("Salário")

fig.suptitle("Distribuição Salarial por Grupo de Cargos (Query 1)", fontsize=14, fontweight="bold")
plt.tight_layout()

# 3. Salvar e exibir
output_path_hist = output_dir / "03_histograma_grupos_cargos.png"
fig.savefig(output_path_hist, dpi=300, bbox_inches="tight")
plt.show()
plt.close(fig)