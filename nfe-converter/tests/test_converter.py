"""
Testes unitários do NF-e Converter.
"""

import sys
import os
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from nfe_converter.parsers.nfe_parser import NFeParser
from nfe_converter.exporters.csv_exporter import CsvExporter
from nfe_converter.converter import Converter

EXEMPLO = Path(__file__).parent.parent / "exemplos" / "nfe_exemplo.xml"


class TestNFeParser:
    def test_parse_retorna_dados(self):
        p = NFeParser(EXEMPLO)
        dados = p.parse()
        assert dados.cabecalho
        assert dados.itens

    def test_cabecalho_numero_nfe(self):
        dados = NFeParser(EXEMPLO).parse()
        assert dados.cabecalho["numero_nfe"] == "123"

    def test_cabecalho_emitente(self):
        dados = NFeParser(EXEMPLO).parse()
        assert "Empresa Exemplo" in dados.cabecalho["emit_razao"]

    def test_cabecalho_destinatario(self):
        dados = NFeParser(EXEMPLO).parse()
        assert dados.cabecalho["dest_cnpj_cpf"] == "98765432000188"

    def test_cabecalho_valor_total(self):
        dados = NFeParser(EXEMPLO).parse()
        assert dados.cabecalho["valor_total"] == 7600.00

    def test_cabecalho_tipo_operacao(self):
        dados = NFeParser(EXEMPLO).parse()
        assert dados.cabecalho["tipo_operacao"] == "Saída"

    def test_itens_quantidade(self):
        dados = NFeParser(EXEMPLO).parse()
        assert len(dados.itens) == 2

    def test_item_descricao(self):
        dados = NFeParser(EXEMPLO).parse()
        assert "Notebook" in dados.itens[0]["descricao"]

    def test_item_valor_total(self):
        dados = NFeParser(EXEMPLO).parse()
        assert dados.itens[0]["valor_total"] == 7000.00

    def test_item_icms(self):
        dados = NFeParser(EXEMPLO).parse()
        assert dados.itens[0]["aliq_icms"] == 18.0

    def test_item_cfop(self):
        dados = NFeParser(EXEMPLO).parse()
        assert dados.itens[0]["cfop"] == "5102"


class TestCsvExporter:
    def test_exporta_cabecalho(self):
        dados = NFeParser(EXEMPLO).parse()
        with tempfile.TemporaryDirectory() as tmp:
            exp = CsvExporter(dados, Path(tmp), "teste", "cabecalho")
            exp.exportar()
            assert (Path(tmp) / "teste_cabecalho.csv").exists()

    def test_exporta_itens(self):
        dados = NFeParser(EXEMPLO).parse()
        with tempfile.TemporaryDirectory() as tmp:
            exp = CsvExporter(dados, Path(tmp), "teste", "itens")
            exp.exportar()
            assert (Path(tmp) / "teste_itens.csv").exists()

    def test_csv_tem_conteudo(self):
        dados = NFeParser(EXEMPLO).parse()
        with tempfile.TemporaryDirectory() as tmp:
            exp = CsvExporter(dados, Path(tmp), "teste", "ambas")
            exp.exportar()
            content = (Path(tmp) / "teste_itens.csv").read_text(encoding="utf-8")
            assert "Notebook" in content

    def test_csv_separador_ponto_virgula(self):
        dados = NFeParser(EXEMPLO).parse()
        with tempfile.TemporaryDirectory() as tmp:
            exp = CsvExporter(dados, Path(tmp), "teste", "cabecalho")
            exp.exportar()
            content = (Path(tmp) / "teste_cabecalho.csv").read_text(encoding="utf-8")
            assert ";" in content


class TestConverter:
    def test_converter_arquivo_unico(self):
        with tempfile.TemporaryDirectory() as tmp:
            conv = Converter(
                entrada=EXEMPLO,
                formato="csv",
                saida=Path(tmp),
                sheet="ambas",
                encoding="utf-8",
                silencioso=True,
            )
            conv.executar()
            assert (Path(tmp) / "nfe_exemplo_itens.csv").exists()
            assert (Path(tmp) / "nfe_exemplo_cabecalho.csv").exists()

    def test_converter_pasta(self):
        with tempfile.TemporaryDirectory() as tmp:
            conv = Converter(
                entrada=EXEMPLO.parent,
                formato="csv",
                saida=Path(tmp),
                sheet="itens",
                encoding="utf-8",
                silencioso=True,
            )
            conv.executar()
            csvs = list(Path(tmp).glob("*_itens.csv"))
            assert len(csvs) >= 1


if __name__ == "__main__":
    suites = [TestNFeParser, TestCsvExporter, TestConverter]
    total = ok = 0
    for suite in suites:
        obj = suite()
        for name in dir(obj):
            if name.startswith("test_"):
                total += 1
                try:
                    getattr(obj, name)()
                    print(f"  ✅ {suite.__name__}.{name}")
                    ok += 1
                except Exception as e:
                    print(f"  ❌ {suite.__name__}.{name}: {e}")
    print(f"\n{ok}/{total} testes passaram")
