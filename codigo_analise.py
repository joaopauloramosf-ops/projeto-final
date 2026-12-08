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


# 10. Analisar distribuição de salários por tipo de cargo (Managers, Sales & Representatives, Clerks e Especialistas)

import numpy as np

# 11. Função para classificar os cargos em 4 grupos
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

# 13. Rótulo do eixo X apenas na linha de baixo
axes[2].set_xlabel("Salário")
axes[3].set_xlabel("Salário")

fig.suptitle("Distribuição Salarial por Grupo de Cargos (Query 1)", fontsize=14, fontweight="bold")
plt.tight_layout()

# 14. Salvar e exibir
output_path_hist = output_dir / "03_histograma_grupos_cargos.png"
fig.savefig(output_path_hist, dpi=300, bbox_inches="tight")
plt.show()
plt.close(fig)




########################################################
# Query 2: Funcionários por região, departamento e cargo
########################################################


base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "query_2.csv"
output_dir = base_dir / "output"
output_dir.mkdir(parents=True, exist_ok=True)

df_q2 = pd.read_csv(csv_path)
df_q2.columns = df_q2.columns.str.strip().str.lower()


# --- EDA RÁPIDA (QUERY 2) ---
print("\n=== SHAPE E TIPOS ===")
print(df_q2.shape)
print(df_q2.dtypes)

print("\n=== VALORES NaN POR COLUNA ===")
nan_counts = df_q2.isna().sum()
print(nan_counts[nan_counts > 0] if nan_counts.sum() > 0 else "Nenhum NaN encontrado.")

cols_contagem = [
    "department_name",
    "city",
    "state_province",
    "country_name",
    "region_name",
]
for col in cols_contagem:
    if col in df_q2.columns:
        print(f"\n--- Count: {col} ---")
        print(df_q2[col].value_counts(dropna=False))

num_cols = df_q2.select_dtypes(include="number").columns
if len(num_cols) > 0:
    stats = pd.DataFrame({
        "media": df_q2[num_cols].mean(),
        "mediana": df_q2[num_cols].median(),
        "minimo": df_q2[num_cols].min(),
        "maximo": df_q2[num_cols].max(),
    })
    print("\n=== ESTATÍSTICAS BÁSICAS (COLUNAS NUMÉRICAS) ===")
    print(stats.round(2))
else:
    print("\nNenhuma coluna numérica encontrada para média/mediana/mín/máx.")





import cartopy.crs as ccrs
import cartopy.feature as cfeature



resumo = df_q2[df_q2["region_name"].isin(["Americas", "Europe"])]["region_name"].value_counts()

coords = {
    "Americas": (-98.0, 39.0),
    "Europe": (5.0, 50.0),
}
cores = {
    "Americas": "#38bdf8",
    "Europe": "#f97316",
}
max_val = max(int(resumo.max()), 1) if not resumo.empty else 1

fig = plt.figure(figsize=(11, 6), facecolor="#0f172a")
ax = plt.axes(projection=ccrs.PlateCarree())
ax.set_facecolor("#0f172a")
ax.set_extent([-130.0, 15.5, 15.0, 70.0], crs=ccrs.PlateCarree())

ax.add_feature(cfeature.LAND, facecolor="#1e293b", edgecolor="#475569", linewidth=0.6)
ax.add_feature(cfeature.OCEAN, facecolor="#0f172a")
ax.add_feature(cfeature.COASTLINE, edgecolor="#64748b", linewidth=0.6)
ax.add_feature(cfeature.BORDERS, edgecolor="#475569", linewidth=0.4)

for regiao, (lon, lat) in coords.items():
    total = int(resumo.get(regiao, 0))
    tamanho = 550 + (total / max_val) * 2200

    ax.scatter(
        lon, lat, s=tamanho, color=cores[regiao],
        edgecolors="#ffffff", linewidth=1.6, alpha=0.92,
        transform=ccrs.PlateCarree(), zorder=5
    )
    ax.text(
        lon, lat, str(total),
        color="#0f172a", fontsize=12, fontweight="bold",
        ha="center", va="center", transform=ccrs.PlateCarree(), zorder=6
    )
    ax.text(
        lon, lat - 8.5, regiao,
        color="#f8fafc", fontsize=9.5, fontweight="bold",
        ha="center", va="top", transform=ccrs.PlateCarree(), zorder=6
    )

ax.set_title("Funcionários por Região — Americas e Europe", color="#f8fafc", fontsize=12, pad=10)

out_dir = base_dir / "output"
out_dir.mkdir(exist_ok=True)
fig.savefig(out_dir / "04_mapa_circulos_na_europa.png", dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor())
plt.show()
plt.close(fig)


from difflib import SequenceMatcher

def montar_nome_e_salario(df):
    out = df.copy()
    if {"first_name", "last_name"}.issubset(out.columns):
        nome = (
            out["first_name"].fillna("").astype(str).str.strip()
            + " "
            + out["last_name"].fillna("").astype(str).str.strip()
        ).str.replace(r"\s+", " ", regex=True).str.strip()
    elif "full_name" in out.columns:
        nome = out["full_name"].fillna("").astype(str).str.strip()
    elif "employee_name" in out.columns:
        nome = out["employee_name"].fillna("").astype(str).str.strip()
    elif "first_name" in out.columns:
        nome = out["first_name"].fillna("").astype(str).str.strip()
    elif "last_name" in out.columns:
        nome = out["last_name"].fillna("").astype(str).str.strip()
    else:
        raise KeyError(f"Sem coluna de nome em {list(out.columns)}")

    out["_nome_raw"] = nome
    out["_nome_key"] = nome.str.lower()
    out["_sal"] = pd.to_numeric(out["salary"], errors="coerce")
    return out


q1 = montar_nome_e_salario(df_q1)
q2 = montar_nome_e_salario(df_q2)

# 1) Nomes da query_1 que aparecem igual na query_2
nomes_q1 = set(q1["_nome_key"]) - {""}
nomes_q2 = set(q2["_nome_key"]) - {""}

q1_na_q2 = q1[q1["_nome_key"].isin(nomes_q2)][["_nome_raw", "_sal"]].drop_duplicates()
q1_fora_q2 = q1[~q1["_nome_key"].isin(nomes_q2)][["_nome_raw", "_sal"]].drop_duplicates()

print("\n=== 1) NOMES DA QUERY_1 IGUAIS NA QUERY_2 ===")
print(f"Distintos na query_1: {len(nomes_q1)} | Presentes na query_2: {q1_na_q2['_nome_raw'].nunique()}")
print(q1_na_q2.to_string(index=False))

# 2) Nomes adicionais na query_2 (não estão na query_1)
adicionais_q2 = q2[~q2["_nome_key"].isin(nomes_q1)][["_nome_raw", "_sal"]].drop_duplicates()

print("\n=== 2) NOMES ADICIONAIS NA QUERY_2 ===")
print(f"Total adicionais: {len(adicionais_q2)}")
print(adicionais_q2.to_string(index=False))

# 3) Sem match exato: nomes e salários aparentados
match_perfeito = pd.merge(
    q1[["_nome_raw", "_nome_key", "_sal"]],
    q2[["_nome_raw", "_nome_key", "_sal"]],
    on=["_nome_key", "_sal"],
    suffixes=("_q1", "_q2"),
).drop_duplicates(subset=["_nome_key", "_sal"])

pares_exatos = set(zip(match_perfeito["_nome_key"], match_perfeito["_sal"]))
q1_sem_match = q1[
    ~q1.apply(lambda r: (r["_nome_key"], r["_sal"]) in pares_exatos, axis=1)
].drop_duplicates(subset=["_nome_key", "_sal"])

aparentados = []
for _, r1 in q1_sem_match.iterrows():
    n1, s1 = r1["_nome_key"], r1["_sal"]
    melhor = None
    melhor_score = -1.0

    for _, r2 in q2.iterrows():
        n2, s2 = r2["_nome_key"], r2["_sal"]
        sim_nome = SequenceMatcher(None, n1, n2).ratio()

        if pd.notna(s1) and pd.notna(s2) and max(abs(s1), abs(s2)) > 0:
            diff_sal = abs(s1 - s2)
            sim_sal = max(0.0, 1.0 - diff_sal / max(abs(s1), abs(s2)))
        else:
            diff_sal = None
            sim_sal = 0.0

        score = 0.75 * sim_nome + 0.25 * sim_sal
        if score > melhor_score:
            melhor_score = score
            melhor = (r2["_nome_raw"], s2, round(sim_nome, 2), diff_sal)

    if melhor is not None and (melhor[2] >= 0.70 or (melhor[3] is not None and melhor[3] <= 200)):
        aparentados.append({
            "nome_q1": r1["_nome_raw"],
            "sal_q1": s1,
            "candidato_q2": melhor[0],
            "sal_q2": melhor[1],
            "sim_nome": melhor[2],
            "diff_sal": melhor[3],
        })

df_aparentados = pd.DataFrame(aparentados).drop_duplicates()

print("\n=== 3) SEM MATCH EXATO: NOMES E SALÁRIOS APARENTADOS ===")
if not df_aparentados.empty:
    print(df_aparentados.to_string(index=False))
else:
    print("Nenhum candidato aparentado encontrado.")

if not q1_fora_q2.empty:
    print("\n--- Nomes da query_1 ausentes na query_2 ---")
    print(q1_fora_q2.to_string(index=False))

    # 5) Tabela única: adicionais da query_2 (#3) + ausentes da query_1 na query_2
# 5) Tabela única: adicionais da query_2 (#3) + ausentes da query_1 na query_2
t3_q2 = (
    adicionais_q2[["_nome_raw", "_sal"]]
    .drop_duplicates()
    .merge(
        q2[["_nome_raw", "_sal", "city", "country_name"]].drop_duplicates(),
        on=["_nome_raw", "_sal"],
        how="left",
    )
    .assign(
        origem="apenas_query_2",
        nome=lambda d: d["_nome_raw"],
        salario=lambda d: d["_sal"],
        job_title=pd.NA,
    )[["origem", "nome", "salario", "job_title", "city", "country_name"]]
    .drop_duplicates()
)

t1_fora = (
    q1_fora_q2[["_nome_raw", "_sal"]]
    .drop_duplicates()
    .merge(
        q1[["_nome_raw", "_sal", "job_title"]].drop_duplicates(),
        on=["_nome_raw", "_sal"],
        how="left",
    )
    .assign(
        origem="apenas_query_1",
        nome=lambda d: d["_nome_raw"],
        salario=lambda d: d["_sal"],
        city=pd.NA,
        country_name=pd.NA,
    )[["origem", "nome", "salario", "job_title", "city", "country_name"]]
    .drop_duplicates()
)

tabela_unica_5 = pd.concat([t3_q2, t1_fora], ignore_index=True).drop_duplicates()

print("\n=== 5) TABELA ÚNICA (DIFERENÇAS ENTRE QUERY_1 E QUERY_2) ===")
print(tabela_unica_5.to_string(index=False))