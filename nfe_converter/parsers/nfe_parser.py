"""
Parser de XML de NF-e (padrão SEFAZ).
Extrai cabeçalho e itens da nota fiscal.
"""

import xml.etree.ElementTree as ET
from pathlib import Path
from dataclasses import dataclass, field


# Namespace padrão da NF-e
NS = {"nfe": "http://www.portalfiscal.inf.br/nfe"}


@dataclass
class DadosNFe:
    cabecalho: dict = field(default_factory=dict)
    itens: list[dict] = field(default_factory=list)


def _txt(el, xpath: str, ns=NS) -> str:
    """Retorna texto de um elemento ou string vazia."""
    found = el.find(xpath, ns)
    return found.text.strip() if found is not None and found.text else ""


def _num(el, xpath: str, ns=NS) -> float:
    """Retorna float de um elemento ou 0.0."""
    val = _txt(el, xpath, ns)
    try:
        return float(val)
    except ValueError:
        return 0.0


class NFeParser:
    def __init__(self, caminho: Path):
        self.caminho = caminho

    def parse(self) -> DadosNFe:
        tree = ET.parse(self.caminho)
        root = tree.getroot()

        # Suporte a XMLs com e sem envelope nfeProc
        nfe = root.find("nfe:NFe", NS) or root
        inf = nfe.find("nfe:infNFe", NS) or nfe.find(".//nfe:infNFe", NS)

        if inf is None:
            raise ValueError("Estrutura de NF-e não reconhecida no XML.")

        dados = DadosNFe()
        dados.cabecalho = self._parse_cabecalho(inf)
        dados.itens = self._parse_itens(inf)
        return dados

    def _parse_cabecalho(self, inf) -> dict:
        ide = inf.find("nfe:ide", NS) or {}
        emit = inf.find("nfe:emit", NS) or {}
        dest = inf.find("nfe:dest", NS) or {}
        total = inf.find("nfe:total/nfe:ICMSTot", NS) or {}
        transp = inf.find("nfe:transp", NS) or {}

        return {
            # Identificação
            "chave_acesso":     inf.get("Id", "").replace("NFe", ""),
            "numero_nfe":       _txt(ide, "nfe:nNF"),
            "serie":            _txt(ide, "nfe:serie"),
            "data_emissao":     _txt(ide, "nfe:dhEmi") or _txt(ide, "nfe:dEmi"),
            "data_saida":       _txt(ide, "nfe:dhSaiEnt") or _txt(ide, "nfe:dSaiEnt"),
            "natureza_operacao":_txt(ide, "nfe:natOp"),
            "tipo_operacao":    "Saída" if _txt(ide, "nfe:tpNF") == "1" else "Entrada",
            "finalidade":       self._finalidade(_txt(ide, "nfe:finNFe")),

            # Emitente
            "emit_cnpj":        _txt(emit, "nfe:CNPJ"),
            "emit_razao":       _txt(emit, "nfe:xNome"),
            "emit_fantasia":    _txt(emit, "nfe:xFant"),
            "emit_uf":          _txt(emit, "nfe:enderEmit/nfe:UF"),
            "emit_municipio":   _txt(emit, "nfe:enderEmit/nfe:xMun"),
            "emit_crt":         self._crt(_txt(emit, "nfe:CRT")),

            # Destinatário
            "dest_cnpj_cpf":    _txt(dest, "nfe:CNPJ") or _txt(dest, "nfe:CPF"),
            "dest_razao":       _txt(dest, "nfe:xNome"),
            "dest_uf":          _txt(dest, "nfe:enderDest/nfe:UF"),
            "dest_municipio":   _txt(dest, "nfe:enderDest/nfe:xMun"),

            # Totais
            "bc_icms":          _num(total, "nfe:vBC"),
            "valor_icms":       _num(total, "nfe:vICMS"),
            "valor_icms_dest":  _num(total, "nfe:vICMSDeson"),
            "valor_pis":        _num(total, "nfe:vPIS"),
            "valor_cofins":     _num(total, "nfe:vCOFINS"),
            "valor_ipi":        _num(total, "nfe:vIPI"),
            "valor_frete":      _num(total, "nfe:vFrete"),
            "valor_seguro":     _num(total, "nfe:vSeg"),
            "valor_desconto":   _num(total, "nfe:vDesc"),
            "valor_outros":     _num(total, "nfe:vOutro"),
            "valor_produtos":   _num(total, "nfe:vProd"),
            "valor_total":      _num(total, "nfe:vNF"),

            # Transporte
            "modalidade_frete": self._frete(_txt(transp, "nfe:modFrete")),
        }

    def _parse_itens(self, inf) -> list[dict]:
        itens = []
        for det in inf.findall("nfe:det", NS):
            prod = det.find("nfe:prod", NS) or {}
            imposto = det.find("nfe:imposto", NS) or {}
            icms_grupo = imposto.find("./nfe:ICMS/", NS) if imposto else None
            pis_grupo  = imposto.find("./nfe:PIS/",  NS) if imposto else None
            cof_grupo  = imposto.find("./nfe:COFINS/", NS) if imposto else None
            ipi_grupo  = imposto.find("./nfe:IPI/nfe:IPITrib", NS) if imposto else None

            item = {
                "numero_item":   det.get("nItem", ""),
                "codigo":        _txt(prod, "nfe:cProd"),
                "ean":           _txt(prod, "nfe:cEAN"),
                "descricao":     _txt(prod, "nfe:xProd"),
                "ncm":           _txt(prod, "nfe:NCM"),
                "cfop":          _txt(prod, "nfe:CFOP"),
                "unidade":       _txt(prod, "nfe:uCom"),
                "quantidade":    _num(prod, "nfe:qCom"),
                "valor_unitario":_num(prod, "nfe:vUnCom"),
                "valor_total":   _num(prod, "nfe:vProd"),
                "valor_desconto":_num(prod, "nfe:vDesc"),
                "valor_frete":   _num(prod, "nfe:vFrete"),
                "valor_seguro":  _num(prod, "nfe:vSeg"),
                # ICMS
                "cst_icms":      _txt(icms_grupo, "nfe:CST") if icms_grupo is not None else "",
                "bc_icms":       _num(icms_grupo, "nfe:vBC")   if icms_grupo is not None else 0.0,
                "aliq_icms":     _num(icms_grupo, "nfe:pICMS") if icms_grupo is not None else 0.0,
                "valor_icms":    _num(icms_grupo, "nfe:vICMS") if icms_grupo is not None else 0.0,
                # PIS
                "cst_pis":       _txt(pis_grupo,  "nfe:CST")  if pis_grupo  is not None else "",
                "aliq_pis":      _num(pis_grupo,  "nfe:pPIS") if pis_grupo  is not None else 0.0,
                "valor_pis":     _num(pis_grupo,  "nfe:vPIS") if pis_grupo  is not None else 0.0,
                # COFINS
                "cst_cofins":    _txt(cof_grupo,  "nfe:CST")     if cof_grupo  is not None else "",
                "aliq_cofins":   _num(cof_grupo,  "nfe:pCOFINS") if cof_grupo  is not None else 0.0,
                "valor_cofins":  _num(cof_grupo,  "nfe:vCOFINS") if cof_grupo  is not None else 0.0,
                # IPI
                "aliq_ipi":      _num(ipi_grupo,  "nfe:pIPI")  if ipi_grupo  is not None else 0.0,
                "valor_ipi":     _num(ipi_grupo,  "nfe:vIPI")  if ipi_grupo  is not None else 0.0,
            }
            itens.append(item)
        return itens

    @staticmethod
    def _finalidade(cod: str) -> str:
        return {"1": "Normal", "2": "Complementar", "3": "Ajuste", "4": "Devolução"}.get(cod, cod)

    @staticmethod
    def _crt(cod: str) -> str:
        return {"1": "Simples Nacional", "2": "Simples Nacional — excesso", "3": "Regime Normal"}.get(cod, cod)

    @staticmethod
    def _frete(cod: str) -> str:
        return {
            "0": "Emitente", "1": "Destinatário", "2": "Terceiros",
            "3": "Próprio/Remetente", "4": "Próprio/Destinatário", "9": "Sem frete"
        }.get(cod, cod)
