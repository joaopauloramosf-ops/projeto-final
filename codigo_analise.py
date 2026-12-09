from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

######################################################################################
# Query 1: Análise Salarial por Cargo
######################################################################################

'''
Aqui estamos carregando o arquivo CSV "query_1.csv" e realizando uma análise exploratória 
de dados (EDA) simples, incluindo estatísticas básicas e visualizações gráficas.
'''

# Ajustando a busca do arquivo CSV para qualquer endereçamento do arquivo, 
# seja no mesmo diretório ou em outro local e a sua importação para o DataFrame do Pandas.
# aqui, também o header do CSV é lido e os nomes das colunas são convertidos para minúsculas 
# e sem espaços extras.

base_dir = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
csv_path = base_dir / "query_1.csv"

df_q1 = pd.read_csv(csv_path)
df_q1.columns = df_q1.columns.str.strip().str.lower()

#1. Convertendo a coluna "salary" para numérico, tratando valores inválidos como NaN
df_q1["salary"] = pd.to_numeric(df_q1["salary"], errors="coerce")

# 2. Análise Exploratória de Dados (EDA) simples
print("=== DIMENSÕES (linhas, colunas) ===")
print(df_q1.shape)
print("")

print("\n=== TIPOS DE DADOS ===")
print(df_q1.dtypes)
print("")

print("\n=== VALORES AUSENTES (NULOS) POR COLUNA ===")
print(df_q1.isna().sum())
print("")

print("\n=== PRIMEIRAS LINHAS ===")
print(df_q1.head())
print("")

# 3. Estatísticas básicas dos salários (média, mediana, mínimo, máximo)
print("\n=== RESUMO GERAL DO SALÁRIO ===")
resumo_geral = df_q1["salary"].agg(["count", "mean", "median", "min", "max"]).rename(
    index={"count": "n", "mean": "media", "median": "mediana", "min": "minimo", "max": "maximo"}
)
print(resumo_geral.round(2))
print("")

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
print("")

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
print("")

# 4. Boxplot: salário por cargo com (n=...) ao lado de cada cargo
# Ordena do menor para o maior n ou mediana; aqui ordenamos pela mediana 
# para facilitar leitura, e salvar o gráfico em arquivo PNG.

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

output_dir = base_dir / "output"
output_dir.mkdir(parents=True, exist_ok=True)

output_path = output_dir / "01-boxplot_salario_por_cargo.png"
plt.tight_layout()
plt.savefig(output_path, dpi=300, bbox_inches="tight")
plt.show()

# 6. Verificar salários de Sales Representative e Sales Manager com comissão
# Aqui vamos verificar o impacto da comissão no salário total para cargos comissionados, 
# e como isso afeta a distribuição salarial.

df_q1["commission_pct"] = pd.to_numeric(df_q1["commission_pct"], errors="coerce")
df_q1["salario_total"] = df_q1["salary"] * (1 + df_q1["commission_pct"].fillna(0))

# 7. Filtra apenas registros de Sales Representative e Sales Manager que possuem comissão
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
print("")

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

ax.set_title("Salário Base vs. Salário com Comissão — Cargos Comissionados", 
             fontsize=12, fontweight="bold")
ax.set_xlabel("Salário")
ax.grid(axis="x", linestyle="--", alpha=0.5)

# 9. Salvar o plot em arquivo PNG
plt.tight_layout()
fig2.savefig(output_dir / "02-boxplot_salario_comissao.png", dpi=300, bbox_inches="tight")
plt.show()
plt.close(fig2)


# 10. Analisar distribuição de salários por tipo de cargo (Managers, Sales & Representatives, 
# Clerks e Gestores / Analistas) e gerar histogramas separados para cada grupo, com bins 
# alinhados para facilitar comparação visual.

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
        return "Gestores / Analistas"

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
print("")

# 2. Configuração do Histograma (2x2 com bins alinhados)
ordem_grupos = ["Managers", "Sales Representatives", "Gestores / Analistas", "Clerks"]
cores = ["#2b5c8f", "#388e3c", "#f57c00", "#7b1fa2"]

# Bins fixos de 500 em 500 (de 2000 a 14000) para facilitar comparação visual
bins = np.arange(1000, 15000, 500)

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
output_path_hist = output_dir / "03-histograma_grupos_cargos.png"
fig.savefig(output_path_hist, dpi=300, bbox_inches="tight")
plt.show()
plt.close(fig)




###########################################################################
# Query 2: Funcionários por região, salário, departamento e cargo
###########################################################################

'''
Aqui estamos carregando o arquivo CSV "query_2.csv" e realizando uma análise exploratória 
de dados (EDA) simples, incluindo ajustes no DataFrame e estatísticas básicas e visualizações 
gráficas, da mesma forma que na Query 1.
'''

base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "query_2.csv"
output_dir = base_dir / "output"
output_dir.mkdir(parents=True, exist_ok=True)

df_q2 = pd.read_csv(csv_path)
df_q2.columns = df_q2.columns.str.strip().str.lower()


# --- EDA RÁPIDA (QUERY 2) ---
print("\n=== SHAPE E TIPOS ===")
print(df_q2.shape)
print("")
print(df_q2.dtypes)
print("")

print("\n=== VALORES NaN POR COLUNA ===")
nan_counts = df_q2.isna().sum()
print(nan_counts[nan_counts > 0] if nan_counts.sum() > 0 else "Nenhum NaN encontrado.")
print("")

cols_contagem = [
    "department_name",
    "city",
    "salary",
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
print("")

# Verificação de valores correspondentes entre dados da query_1 e query_2, com base 
# em nomes e salários, incluindo correspondências aproximadas ou dados únicos.

from difflib import SequenceMatcher

# Montando função para juntar o primeiro nome com o último nome, ou usar o nome completo, 
# e criar uma coluna de chave para comparação.

def montar_nome_e_salario(df):
    out = df.copy()
    if {"first_name", "last_name"}.issubset(out.columns):
        nome = (
            out["first_name"].fillna("").astype(str).str.strip()
            + " "
            + out["last_name"].fillna("").astype(str).str.strip()
        ).str.replace(r"\s+", " ", regex=True).str.strip()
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
print("")

# 2) Nomes adicionais na query_2 (não estão na query_1)
adicionais_q2 = q2[~q2["_nome_key"].isin(nomes_q1)][["_nome_raw", "_sal"]].drop_duplicates()

print("\n=== 2) NOMES ADICIONAIS NA QUERY_2 ===")
print(f"Total adicionais: {len(adicionais_q2)}")
print(adicionais_q2.to_string(index=False))
print("")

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
print("")

if not q1_fora_q2.empty:
    print("\n--- Nomes da query_1 ausentes na query_2 ---")
    print(q1_fora_q2.to_string(index=False))
print("")

   
# 5) Tabela com representatividadeúnica: adicionais da query_2 ou da query_1 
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

# 6) Visualização da disposição geográfica dos cargos: mapa com círculos representando 
# a quantidade de funcionários por região (Americas e Europe)

# Importando bibliotecas necessárias para visualização geográfica
import cartopy.crs as ccrs
import cartopy.feature as cfeature

# Contagem de dados por region_name
resumo = df_q2[df_q2["region_name"].isin(["Americas", "Europe"])]["region_name"].value_counts()

# Estabelecendo limites geográficos e cores para cada região
coords = {
    "Americas": (-98.0, 39.0),
    "Europe": (5.0, 50.0),
}
cores = {
    "Americas": "#38bdf8",
    "Europe": "#f97316",
}
max_val = max(int(resumo.max()), 1) if not resumo.empty else 1

# Criando o mapa no plot com círculos proporcionais à quantidade de funcionários por região
fig = plt.figure(figsize=(11, 6), facecolor="#0f172a")
ax = plt.axes(projection=ccrs.PlateCarree())
ax.set_facecolor("#0f172a")
ax.set_extent([-130.0, 15.5, 15.0, 70.0], crs=ccrs.PlateCarree())

ax.add_feature(cfeature.LAND, facecolor="#1e293b", edgecolor="#475569", linewidth=0.6)
ax.add_feature(cfeature.OCEAN, facecolor="#0f172a")
ax.add_feature(cfeature.COASTLINE, edgecolor="#64748b", linewidth=0.6)
ax.add_feature(cfeature.BORDERS, edgecolor="#475569", linewidth=0.4)

# Adicionando círculos proporcionais à quantidade de funcionários por região, 
# com rótulos de quantidade e nome da região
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
fig.savefig(out_dir / "04-mapa_total_cargos_por_regiao.png", dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor())
plt.show()
plt.close(fig)

# 7) Aqui relação de Salário por Cargo, plot distribuido por Cidade — Americas

# Filtra Americas e prepara dados por job_title
df_am = df_q2[df_q2["region_name"].astype(str).str.strip() == "Americas"].copy()
df_am["city_clean"] = df_am["city"].astype(str).str.strip()
df_am["job_clean"] = df_am["job_title"].astype(str).str.strip()
df_am["salary"] = pd.to_numeric(df_am["salary"], errors="coerce")
df_am = df_am.dropna(subset=["city_clean", "job_clean", "salary"])

# Estabelece pontos geográficos (lon, lat, dx, dy) — ajuste dx/dy se precisar 
# afastar ainda mais alguma caixa
COORDS_CIDADES = {
    "Seattle": (-122.3321, 47.6062, -9.0, 7.5),
    "South San Francisco": (-122.4074, 37.6547, -10.5, -8.5),
    "Toronto": (-79.3832, 43.6532, 9.0, 6.5),
    "Southlake": (-97.1331, 32.9412, 3.0, -9.5),
}

# Construção do mapa com caixas de boxplot para cada cidade, representando a 
# distribuição salarial por cargo

fig = plt.figure(figsize=(15, 9), facecolor="#0f172a")
proj = ccrs.PlateCarree()
ax = plt.axes(projection=proj)
ax.set_facecolor("#0f172a")
ax.set_extent([-142.0, -52.0, 12.0, 65.0], crs=proj)

ax.add_feature(cfeature.LAND, facecolor="#1e293b", edgecolor="#475569", linewidth=0.7)
ax.add_feature(cfeature.OCEAN, facecolor="#0f172a")
ax.add_feature(cfeature.COASTLINE, edgecolor="#64748b", linewidth=0.7)
ax.add_feature(cfeature.BORDERS, edgecolor="#475569", linewidth=0.5)
ax.set_title(
    "Salário por Cargo por Cidade — Americas",
    color="#f8fafc", fontsize=13, fontweight="bold", pad=16
)

fig.canvas.draw()

for cidade, (lon, lat, dx, dy) in COORDS_CIDADES.items():
    sub = df_am[df_am["city_clean"] == cidade]
    if sub.empty:
        continue

    ax.scatter(
        lon, lat, s=55, color="#38bdf8",
        edgecolors="#ffffff", linewidth=1.1, transform=proj, zorder=6
    )

    x_fig, y_fig = fig.transFigure.inverted().transform(ax.transData.transform((lon + dx, lat + dy)))
    largura_fig = 0.19
    altura_fig = 0.145
    x0 = np.clip(x_fig - largura_fig / 2, 0.05, 0.96 - largura_fig)
    y0 = np.clip(y_fig - altura_fig / 2, 0.11, 0.83 - altura_fig)

    x_city_fig, y_city_fig = fig.transFigure.inverted().transform(ax.transData.transform((lon, lat)))
    fig.lines.append(
        plt.Line2D(
            [x_city_fig, x0 + largura_fig / 2],
            [y_city_fig, y0 + altura_fig / 2],
            transform=fig.transFigure,
            color="#94a3b8", linestyle="--", linewidth=0.9, alpha=0.75, zorder=4
        )
    )

    # Fundo branco dentro do plot, com ticks visíveis e bem espaçados
    ax_in = fig.add_axes([x0, y0, largura_fig, altura_fig], facecolor="#ffffff", zorder=7)

    jobs = sorted(sub["job_clean"].unique())
    grupos_sal = [sub.loc[sub["job_clean"] == j, "salary"].values for j in jobs]
    contagens = [len(g) for g in grupos_sal]

    bp = ax_in.boxplot(
        grupos_sal,
        patch_artist=True,
        widths=0.5,
        showfliers=True,
        flierprops=dict(
            marker="o", markerfacecolor="#ea580c",
            markersize=3.0, markeredgecolor="none", alpha=0.9
        ),
        medianprops=dict(color="#0f172a", linewidth=1.3),
        whiskerprops=dict(color="#334155", linewidth=0.9),
        capprops=dict(color="#334155", linewidth=0.9),
    )
    for patch in bp["boxes"]:
        patch.set_facecolor("#38bdf8")
        patch.set_alpha(0.85)
        patch.set_edgecolor("#0f172a")
        patch.set_linewidth(0.9)

    # Eixo Y: valores legíveis à esquerda da caixa branca
    ax_in.tick_params(
        axis="y", which="both", labelleft=True, left=True,
        labelsize=7.2, labelcolor="#f8fafc", color="#cbd5e1", length=3, pad=4
    )

    # Eixo X: cargos visíveis abaixo da caixa branca
    ax_in.set_xticks(range(1, len(jobs) + 1))
    ax_in.set_xticklabels(
        [j[:14] for j in jobs],
        rotation=30, ha="right", va="top",
        fontsize=7.0, color="#f8fafc", fontweight="medium"
    )
    ax_in.tick_params(
        axis="x", which="both", labelbottom=True, bottom=True,
        length=3, pad=2, color="#cbd5e1"
    )

    # Bolinhas com n para cada cargo ACIMA do limite superior do plot (y > 1.0 no eixo)
    y_bolinha_axes = 1.13
    for idx_j, n_val in enumerate(contagens, start=1):
        ax_in.scatter(
            idx_j, y_bolinha_axes,
            transform=ax_in.get_xaxis_transform(),
            s=175, color="#f97316", edgecolors="#ffffff", linewidth=0.9,
            zorder=12, clip_on=False
        )
        ax_in.text(
            idx_j, y_bolinha_axes, str(n_val),
            transform=ax_in.get_xaxis_transform(),
            color="#ffffff", fontsize=6.8, fontweight="bold",
            ha="center", va="center", zorder=13, clip_on=False
        )

    for spine in ["top", "right"]:
        ax_in.spines[spine].set_visible(False)
    for spine in ["bottom", "left"]:
        ax_in.spines[spine].set_color("#94a3b8")
        ax_in.spines[spine].set_linewidth(0.9)

    # Nome da cidade embaixo dos rótulos do eixo X
    ax_in.text(
        0.5, -0.58, cidade, transform=ax_in.transAxes,
        color="#38bdf8", fontsize=8.5, fontweight="bold",
        ha="center", va="top", clip_on=False
    )

out_dir = base_dir / "output"
out_dir.mkdir(exist_ok=True)
fig.savefig(out_dir / "05-mapa_boxplots_americas.png", dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor())
plt.show()
plt.close(fig)

# 8) Aqui relação de Salário por Cargo, plot distribuido por Cidade — Europe

# Filtra Europa e prepara dados por job_title
df_eu = df_q2[df_q2["region_name"].astype(str).str.strip().str.lower() == "europe"].copy()
df_eu["city_clean"] = df_eu["city"].astype(str).str.strip()
df_eu["job_clean"] = df_eu["job_title"].astype(str).str.strip()
df_eu["salary"] = pd.to_numeric(df_eu["salary"], errors="coerce")
df_eu = df_eu.dropna(subset=["city_clean", "job_clean", "salary"])

# (lon, lat, dx, dy) — ajuste dx/dy se quiser afastar ainda mais alguma caixa
COORDS_CIDADES_EU = {
    "Oxford": (-1.2577, 51.7520, -7.5, 4.5),
    "London": (-0.1276, 51.5072, -6.5, -6.5),
    "Munich": (11.5820, 48.1351, 8.5, 1.5),
}

fig = plt.figure(figsize=(15, 9), facecolor="#0f172a")
proj = ccrs.PlateCarree()
ax = plt.axes(projection=proj)
ax.set_facecolor("#0f172a")
ax.set_extent([-14.0, 24.0, 36.0, 61.0], crs=proj)

ax.add_feature(cfeature.LAND, facecolor="#1e293b", edgecolor="#475569", linewidth=0.7)
ax.add_feature(cfeature.OCEAN, facecolor="#0f172a")
ax.add_feature(cfeature.COASTLINE, edgecolor="#64748b", linewidth=0.7)
ax.add_feature(cfeature.BORDERS, edgecolor="#475569", linewidth=0.5)
ax.set_title(
    "Salário por Cargo (job_title) por Cidade — Europe",
    color="#f8fafc", fontsize=13, fontweight="bold", pad=16
)

fig.canvas.draw()

for cidade, (lon, lat, dx, dy) in COORDS_CIDADES_EU.items():
    sub = df_eu[df_eu["city_clean"].str.lower() == cidade.lower()]
    if sub.empty:
        continue

    ax.scatter(
        lon, lat, s=55, color="#38bdf8",
        edgecolors="#ffffff", linewidth=1.1, transform=proj, zorder=6
    )

    x_fig, y_fig = fig.transFigure.inverted().transform(ax.transData.transform((lon + dx, lat + dy)))
    largura_fig = 0.19
    altura_fig = 0.145
    x0 = np.clip(x_fig - largura_fig / 2, 0.05, 0.96 - largura_fig)
    y0 = np.clip(y_fig - altura_fig / 2, 0.11, 0.83 - altura_fig)

    x_city_fig, y_city_fig = fig.transFigure.inverted().transform(ax.transData.transform((lon, lat)))
    fig.lines.append(
        plt.Line2D(
            [x_city_fig, x0 + largura_fig / 2],
            [y_city_fig, y0 + altura_fig / 2],
            transform=fig.transFigure,
            color="#94a3b8", linestyle="--", linewidth=0.9, alpha=0.75, zorder=4
        )
    )

    # Fundo branco dentro do plot, com ticks visíveis e bem espaçados
    ax_in = fig.add_axes([x0, y0, largura_fig, altura_fig], facecolor="#ffffff", zorder=7)

    jobs = sorted(sub["job_clean"].unique())
    grupos_sal = [sub.loc[sub["job_clean"] == j, "salary"].values for j in jobs]
    contagens = [len(g) for g in grupos_sal]

    bp = ax_in.boxplot(
        grupos_sal,
        patch_artist=True,
        widths=0.5,
        showfliers=True,
        flierprops=dict(
            marker="o", markerfacecolor="#ea580c",
            markersize=3.0, markeredgecolor="none", alpha=0.9
        ),
        medianprops=dict(color="#0f172a", linewidth=1.3),
        whiskerprops=dict(color="#334155", linewidth=0.9),
        capprops=dict(color="#334155", linewidth=0.9),
    )
    for patch in bp["boxes"]:
        patch.set_facecolor("#38bdf8")
        patch.set_alpha(0.85)
        patch.set_edgecolor("#0f172a")
        patch.set_linewidth(0.9)

    # Eixo Y: valores legíveis à esquerda da caixa branca
    ax_in.tick_params(
        axis="y", which="both", labelleft=True, left=True,
        labelsize=7.2, labelcolor="#f8fafc", color="#cbd5e1", length=3, pad=4
    )

    # Eixo X: cargos visíveis abaixo da caixa branca
    ax_in.set_xticks(range(1, len(jobs) + 1))
    ax_in.set_xticklabels(
        [j[:14] for j in jobs],
        rotation=30, ha="right", va="top",
        fontsize=7.0, color="#f8fafc", fontweight="medium"
    )
    ax_in.tick_params(
        axis="x", which="both", labelbottom=True, bottom=True,
        length=3, pad=2, color="#cbd5e1"
    )

    # Bolinhas com n para cada cargo ACIMA do limite superior do plot (y > 1.0 no eixo)
    y_bolinha_axes = 1.13
    for idx_j, n_val in enumerate(contagens, start=1):
        ax_in.scatter(
            idx_j, y_bolinha_axes,
            transform=ax_in.get_xaxis_transform(),
            s=175, color="#f97316", edgecolors="#ffffff", linewidth=0.9,
            zorder=12, clip_on=False
        )
        ax_in.text(
            idx_j, y_bolinha_axes, str(n_val),
            transform=ax_in.get_xaxis_transform(),
            color="#ffffff", fontsize=6.8, fontweight="bold",
            ha="center", va="center", zorder=13, clip_on=False
        )

    for spine in ["top", "right"]:
        ax_in.spines[spine].set_visible(False)
    for spine in ["bottom", "left"]:
        ax_in.spines[spine].set_color("#94a3b8")
        ax_in.spines[spine].set_linewidth(0.9)

    # Nome da cidade embaixo dos rótulos do eixo X
    ax_in.text(
        0.5, -0.58, cidade, transform=ax_in.transAxes,
        color="#38bdf8", fontsize=8.5, fontweight="bold",
        ha="center", va="top", clip_on=False
    )

out_dir = base_dir / "output"
out_dir.mkdir(exist_ok=True)
fig.savefig(out_dir / "06-mapa_boxplots_europa.png", dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor())
plt.show()
plt.close(fig)