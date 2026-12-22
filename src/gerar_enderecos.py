import pandas as pd


def gerar_malha_enderecos(caminho_saida: str = "Enderecos_Caimbe.xlsx") -> None:
    avenidas = ["AV01", "AV02", "AV03", "AV04"]
    racks = range(1, 12)  # R01 a R11
    lados = ["ESQ", "DIR"]

    registros = []

    for av in avenidas:
        for r in racks:
            rack_str = f"R{r:02d}"
            # Racks 01 a 07 possuem 3 níveis; Racks 08 a 11 possuem 2 níveis (248 nichos no total)
            niveis = range(1, 4) if r <= 7 else range(1, 3)

            for n in niveis:
                nivel_str = f"N{n}"
                for lado in lados:
                    id_endereco = f"{av}-{rack_str}-{nivel_str}-{lado}"
                    registros.append(
                        {
                            "ID_Endereco": id_endereco,
                            "Avenida": av,
                            "Rack": rack_str,
                            "Nivel": nivel_str,
                            "Lado": lado,
                        }
                    )

    df_enderecos = pd.DataFrame(registros)
    df_enderecos.to_excel(caminho_saida, index=False)
    print(f"Malha gerada com sucesso: {len(df_enderecos)} endereços salvos em '{caminho_saida}'.")


if __name__ == "__main__":
    gerar_malha_enderecos()
