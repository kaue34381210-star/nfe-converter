"""
Exportador para Excel (.xlsx) usando openpyxl.
"""

from pathlib import Path
from nfe_converter.parsers.nfe_parser import DadosNFe

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    OPENPYXL_OK = True
except ImportError:
    OPENPYXL_OK = False


# Paleta de cores
COR_HEADER    = "1F4E79"
COR_HEADER_FG = "FFFFFF"
COR_ALT       = "EBF3FB"
COR_TOTAL     = "D6E4F0"


def _estilo_header(ws, row: int, n_cols: int):
    fill = PatternFill("solid", fgColor=COR_HEADER)
    font = Font(bold=True, color=COR_HEADER_FG, size=10)
    for col in range(1, n_cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center")


def _estilo_linha(ws, row: int, n_cols: int, alternada: bool):
    fill = PatternFill("solid", fgColor=COR_ALT) if alternada else PatternFill()
    for col in range(1, n_cols + 1):
        ws.cell(row=row, column=col).fill = fill


def _auto_width(ws):
    for col in ws.columns:
        max_len = max((len(str(c.value or "")) for c in col), default=8)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 4, 50)


class ExcelExporter:
    def __init__(self, dados: DadosNFe, saida: Path, nome_base: str, sheet: str):
        if not OPENPYXL_OK:
            raise ImportError("openpyxl não instalado. Execute: pip install openpyxl")
        self.dados = dados
        self.saida = saida
        self.nome_base = nome_base
        self.sheet = sheet

    def exportar(self):
        wb = openpyxl.Workbook()
        wb.remove(wb.active)

        if self.sheet in ("cabecalho", "ambas"):
            self._aba_cabecalho(wb)

        if self.sheet in ("itens", "ambas"):
            self._aba_itens(wb)

        caminho = self.saida / f"{self.nome_base}.xlsx"
        wb.save(caminho)

    def _aba_cabecalho(self, wb):
        ws = wb.create_sheet("Cabeçalho")
        cab = self.dados.cabecalho

        secoes = [
            ("Identificação", [
                "chave_acesso", "numero_nfe", "serie", "data_emissao",
                "data_saida", "natureza_operacao", "tipo_operacao",
                "finalidade", "modalidade_frete",
            ]),
            ("Emitente", [
                "emit_cnpj", "emit_razao", "emit_fantasia",
                "emit_uf", "emit_municipio", "emit_crt",
            ]),
            ("Destinatário", [
                "dest_cnpj_cpf", "dest_razao", "dest_uf", "dest_municipio",
            ]),
            ("Totais (R$)", [
                "valor_produtos", "valor_desconto", "valor_frete",
                "valor_seguro", "valor_outros", "bc_icms", "valor_icms",
                "valor_ipi", "valor_pis", "valor_cofins", "valor_total",
            ]),
        ]

        row = 1
        for titulo, campos in secoes:
            # Título da seção
            ws.cell(row=row, column=1, value=titulo).font = Font(bold=True, size=11, color=COR_HEADER)
            row += 1
            # Cabeçalho
            ws.cell(row=row, column=1, value="Campo").font = Font(bold=True)
            ws.cell(row=row, column=2, value="Valor").font = Font(bold=True)
            _estilo_header(ws, row, 2)
            row += 1
            for i, campo in enumerate(campos):
                ws.cell(row=row, column=1, value=campo.replace("_", " ").title())
                ws.cell(row=row, column=2, value=cab.get(campo, ""))
                _estilo_linha(ws, row, 2, i % 2 == 0)
                row += 1
            row += 1

        _auto_width(ws)

    def _aba_itens(self, wb):
        ws = wb.create_sheet("Itens")
        if not self.dados.itens:
            ws.cell(1, 1, "Nenhum item encontrado.")
            return

        colunas = list(self.dados.itens[0].keys())
        headers = [c.replace("_", " ").title() for c in colunas]

        for col, h in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=h)
        _estilo_header(ws, 1, len(headers))

        for i, item in enumerate(self.dados.itens, 2):
            for col, chave in enumerate(colunas, 1):
                ws.cell(row=i, column=col, value=item.get(chave, ""))
            _estilo_linha(ws, i, len(colunas), i % 2 == 0)

        ws.freeze_panes = "A2"
        _auto_width(ws)
