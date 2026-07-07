"""
Orquestrador: lê arquivos de entrada e chama os exportadores.
"""

from pathlib import Path
from nfe_converter.parsers.nfe_parser import NFeParser
from nfe_converter.exporters.excel_exporter import ExcelExporter
from nfe_converter.exporters.csv_exporter import CsvExporter


class Converter:
    def __init__(self, entrada: Path, formato: str, saida: Path,
                 sheet: str, encoding: str, silencioso: bool):
        self.entrada = entrada
        self.formato = formato
        self.saida = saida
        self.sheet = sheet
        self.encoding = encoding
        self.silencioso = silencioso

    def _log(self, msg: str):
        if not self.silencioso:
            print(msg)

    def _listar_xmls(self) -> list[Path]:
        if self.entrada.is_file():
            return [self.entrada]
        return sorted(self.entrada.glob("**/*.xml"))

    def executar(self):
        arquivos = self._listar_xmls()

        if not arquivos:
            print("Nenhum arquivo XML encontrado.")
            return

        self._log(f"\n📂 {len(arquivos)} arquivo(s) encontrado(s)\n")

        ok = 0
        erros = []

        for xml in arquivos:
            try:
                self._log(f"  → Processando: {xml.name}")
                parser = NFeParser(xml)
                dados = parser.parse()

                nome_base = xml.stem

                if self.formato in ("xlsx", "ambos"):
                    exp = ExcelExporter(dados, self.saida, nome_base, self.sheet)
                    exp.exportar()
                    self._log(f"     ✅ Excel: {nome_base}.xlsx")

                if self.formato in ("csv", "ambos"):
                    exp = CsvExporter(dados, self.saida, nome_base, self.sheet, self.encoding)
                    exp.exportar()
                    self._log(f"     ✅ CSV:   {nome_base}_cabecalho.csv / {nome_base}_itens.csv")

                ok += 1

            except Exception as e:
                erros.append((xml.name, str(e)))
                self._log(f"     ❌ Erro: {e}")

        self._log(f"\n{'='*50}")
        self._log(f"  Concluído: {ok}/{len(arquivos)} arquivo(s) convertido(s)")
        if erros:
            self._log(f"  Erros ({len(erros)}):")
            for nome, err in erros:
                self._log(f"    • {nome}: {err}")
        self._log(f"  Saída: {self.saida.resolve()}")
        self._log(f"{'='*50}\n")
