#!/usr/bin/env python3
"""
NF-e Converter CLI
Converte arquivos XML de Nota Fiscal Eletrônica para Excel ou CSV.
"""

import argparse
import sys
from pathlib import Path
from nfe_converter.converter import Converter


def main():
    parser = argparse.ArgumentParser(
        prog="nfe-converter",
        description="Converte XML de NF-e para Excel (.xlsx) ou CSV",
        formatter_class=argparse.RawTextHelpFormatter,
    )

    parser.add_argument(
        "entrada",
        type=str,
        help=(
            "Arquivo XML ou pasta com múltiplos XMLs.\n"
            "Exemplos:\n"
            "  nota.xml\n"
            "  ./xmls/"
        ),
    )

    parser.add_argument(
        "--formato",
        choices=["xlsx", "csv", "ambos"],
        default="xlsx",
        help="Formato de saída (padrão: xlsx)",
    )

    parser.add_argument(
        "--saida",
        type=str,
        default="./saida",
        help="Pasta de destino dos arquivos gerados (padrão: ./saida)",
    )

    parser.add_argument(
        "--sheet",
        choices=["cabecalho", "itens", "ambas"],
        default="ambas",
        help=(
            "Aba(s) a exportar no Excel:\n"
            "  cabecalho → dados gerais da NF-e\n"
            "  itens     → produtos/serviços\n"
            "  ambas     → as duas abas (padrão)"
        ),
    )

    parser.add_argument(
        "--encoding",
        type=str,
        default="utf-8",
        help="Encoding do CSV gerado (padrão: utf-8)",
    )

    parser.add_argument(
        "--silencioso",
        action="store_true",
        help="Suprime mensagens de progresso",
    )

    args = parser.parse_args()

    entrada = Path(args.entrada)
    if not entrada.exists():
        print(f"Erro: '{args.entrada}' não encontrado.", file=sys.stderr)
        sys.exit(1)

    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)

    conv = Converter(
        entrada=entrada,
        formato=args.formato,
        saida=saida,
        sheet=args.sheet,
        encoding=args.encoding,
        silencioso=args.silencioso,
    )

    conv.executar()


if __name__ == "__main__":
    main()
