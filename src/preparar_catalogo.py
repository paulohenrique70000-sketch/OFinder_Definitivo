import pandas as pd


def limpar_catalogo(caminho_entrada: str, caminho_saida: str) -> None:
    df = pd.read_excel(caminho_entrada)

    # Seleciona apenas as colunas essenciais e remove linhas vazias
    colunas_alvo = ["Codigo Material", "Nome Material"]
    df_limpo = df[colunas_alvo].dropna(subset=["Codigo Material"]).copy()

    # Padroniza tipos e remove espaços extras
    df_limpo["Codigo Material"] = (
        df_limpo["Codigo Material"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    )
    df_limpo["Nome Material"] = df_limpo["Nome Material"].astype(str).str.strip()

    # Remove códigos duplicados mantendo o primeiro registro válido
    df_limpo = df_limpo.drop_duplicates(subset=["Codigo Material"], keep="first")

    # Ordena pelo código do material e exporta
    df_limpo = df_limpo.sort_values(by="Codigo Material")
    df_limpo.to_excel(caminho_saida, index=False)
    print(f"Catálogo tratado com sucesso: {len(df_limpo)} SKUs únicos salvos em '{caminho_saida}'.")


if __name__ == "__main__":
    limpar_catalogo("relatorio_bruto_vd.xlsx", "catalogo_limpo.xlsx")
