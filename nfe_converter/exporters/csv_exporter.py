"""
Exportador para CSV.
Gera arquivos separados para cabeçalho e itens.
"""

import csv
from pathlib import Path
from nfe_converter.parsers.nfe_parser import DadosNFe


class CsvExporter:
    def __init__(self, dados: DadosNFe, saida: Path, nome_base: str,
                 sheet: str, encoding: str = "utf-8"):
        self.dados = dados
        self.saida = saida
        self.nome_base = nome_base
        self.sheet = sheet
        self.encoding = encoding

    def exportar(self):
        if self.sheet in ("cabecalho", "ambas"):
            self._csv_cabecalho()

        if self.sheet in ("itens", "ambas"):
            self._csv_itens()

    def _csv_cabecalho(self):
        caminho = self.saida / f"{self.nome_base}_cabecalho.csv"
        cab = self.dados.cabecalho

        with open(caminho, "w", newline="", encoding=self.encoding) as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["campo", "valor"])
            for chave, valor in cab.items():
                writer.writerow([chave, valor])

    def _csv_itens(self):
        caminho = self.saida / f"{self.nome_base}_itens.csv"

        if not self.dados.itens:
            caminho.write_text("Nenhum item encontrado.\n", encoding=self.encoding)
            return

        with open(caminho, "w", newline="", encoding=self.encoding) as f:
            colunas = list(self.dados.itens[0].keys())
            writer = csv.DictWriter(f, fieldnames=colunas, delimiter=";")
            writer.writeheader()
            writer.writerows(self.dados.itens)
