# 📄 NF-e Converter

Ferramenta CLI em Python para converter arquivos XML de Nota Fiscal Eletrônica (NF-e) em planilhas **Excel (.xlsx)** ou **CSV** — com suporte a processamento em lote de pastas inteiras.

## ✨ Funcionalidades

- ✅ Leitura de XMLs de NF-e padrão SEFAZ (versão 4.00)
- ✅ Exportação para Excel (.xlsx) com formatação e abas separadas
- ✅ Exportação para CSV com separador `;`
- ✅ Processamento em lote (pasta inteira de XMLs)
- ✅ Extração de cabeçalho completo (emitente, destinatário, totais)
- ✅ Extração de itens com tributos (ICMS, PIS, COFINS, IPI)

## 🚀 Instalação

```bash
git clone https://github.com/seu-usuario/nfe-converter.git
cd nfe-converter
pip install -r requirements.txt
```

## 💻 Uso

```bash
python main.py <entrada> [opções]
```

### Parâmetros

| Parâmetro | Descrição | Padrão |
|---|---|---|
| `entrada` | Arquivo `.xml` ou pasta com XMLs | obrigatório |
| `--formato` | `xlsx`, `csv` ou `ambos` | `xlsx` |
| `--saida` | Pasta de destino | `./saida` |
| `--sheet` | `cabecalho`, `itens` ou `ambas` | `ambas` |
| `--encoding` | Encoding do CSV | `utf-8` |
| `--silencioso` | Suprime mensagens de progresso | — |

## 📌 Exemplos

### Converter um XML para Excel
```bash
python main.py nota.xml
```

### Converter para CSV e Excel
```bash
python main.py nota.xml --formato ambos --saida ./resultado
```

### Processar uma pasta inteira
```bash
python main.py ./xmls/ --formato xlsx --saida ./planilhas
```

### Exportar apenas os itens em CSV
```bash
python main.py ./xmls/ --formato csv --sheet itens
```

### Encoding alternativo (para abrir no Excel brasileiro)
```bash
python main.py nota.xml --formato csv --encoding utf-8-sig
```

## 📊 Dados extraídos

### Cabeçalho
Chave de acesso, número, série, datas, natureza da operação, emitente (CNPJ, razão, UF, regime tributário), destinatário (CNPJ/CPF, razão, UF) e totais (ICMS, PIS, COFINS, IPI, frete, desconto, valor total).

### Itens
Código, EAN, descrição, NCM, CFOP, unidade, quantidade, valor unitário, valor total, desconto, frete — e tributos detalhados: CST, base de cálculo e valor de ICMS, PIS, COFINS e IPI.

## 🗂️ Estrutura do projeto

```
nfe-converter/
├── main.py                              # Ponto de entrada CLI
├── nfe_converter/
│   ├── converter.py                     # Orquestrador
│   ├── parsers/
│   │   └── nfe_parser.py               # Parser XML NF-e
│   └── exporters/
│       ├── excel_exporter.py           # Exportador .xlsx
│       └── csv_exporter.py             # Exportador .csv
├── exemplos/
│   └── nfe_exemplo.xml                 # XML de exemplo para testes
└── tests/
    └── test_converter.py               # Testes unitários
```

## 🧪 Testes

```bash
python tests/test_converter.py
```

## ⚠️ Observações

- Compatível com NF-e versão **4.00** (padrão SEFAZ atual)
- XMLs com e sem envelope `nfeProc` são suportados
- Para abrir CSVs no Excel com acentos corretamente, use `--encoding utf-8-sig`

## 📦 Dependências

| Pacote | Uso |
|---|---|
| `openpyxl` | Geração de arquivos Excel |

O módulo `xml.etree.ElementTree` e `csv` fazem parte da biblioteca padrão do Python — sem dependências extras para CSV.

## 📄 Licença

MIT License
