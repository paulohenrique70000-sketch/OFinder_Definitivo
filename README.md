# 📦 OFinder — WMS Enxuto & Rastreabilidade Logística Híbrida

Sistema de endereçamento físico e controle de estoque (WMS) desenvolvido para otimizar a localização de caixas fechadas e mistas, controle de giro **FIFO** e movimentação de galpão.

## 🎯 Problema Resolvido
Operações de sobrecarga com alta rotatividade e caixas mistas sofrem com perda de tempo na busca de SKUs, esquecimento de baixa na saída ("caixas fantasmas") e dificuldade para respeitar o giro **FIFO** (First-In, First-Out).

## 🏗️ Arquitetura da Solução
* **Engenharia de Dados (Python & Pandas):**
  * Tratamento e desduplicação da base de ~27.000 materiais (`src/preparar_catalogo.py`).
  * Geração automatizada da malha física de **248 endereços** (`AV01` a `AV04`, racks, níveis e lados `ESQ`/`DIR`, tratando exceções estruturais) e geração de etiquetas **QR Code em PDF A4** (`src/gerar_enderecos.py` e `src/gerar_etiquetas_pdf.py`).
* **Banco Relacional na Nuvem (Google Sheets):**
  * Modelagem Pai/Filho (`Enderecos` -> `Caixas` -> `Itens_Caixa` -> `Catalogo` -> `Baixa_Bipe`).
* **Operação Móvel & Bancada (AppSheet — v1):**
  * Leitura óptica de QR Codes de endereço e códigos de barras **EAN-13 / DUN-14** (extração automática dos 5 dígitos identificadores GS1).
  * Prioridade **FIFO** visual automática (destaque na caixa mais antiga por SKU), filtro de exclusividade (**Somente** vs. **Mista**), trava de validação (`Valid If`) contra erros de leitor e robô (`Bot`) de baixa automática por bipe (FIFO, LIFO ou seleção manual).
* **Próxima Etapa (v2 — Em Desenvolvimento):**
  * Interface web híbrida em **Streamlit** conectada à mesma base na nuvem para busca instantânea em bancada e indicadores analíticos de ocupação.

## 🛠️ Tecnologias Utilizadas
`Python` • `Pandas` • `QRCode / FPDF2` • `Google Sheets` • `AppSheet` • `Streamlit (v2)`
