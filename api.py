from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from compras_amplial.calculadora import (
    acessorios_padrao,
    calcular_pedido,
    componentes_padrao,
)
from compras_amplial.formatacao import formatar_resultado
from compras_amplial.models import CatalogoPerfis, carregar_modelos

DADOS_DIR = Path(__file__).resolve().parent / "dados"

app = FastAPI(
    title="Compras Amplial",
    description="API para cálculo de materiais de esquadrias de alumínio — Amplial",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _catalogo() -> CatalogoPerfis:
    return CatalogoPerfis.carregar(DADOS_DIR / "perfis.json")


def _modelos():
    return carregar_modelos(DADOS_DIR / "modelos")


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------

@app.get("/health", tags=["sistema"])
def health():
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# Modelos
# ---------------------------------------------------------------------------

@app.get("/api/modelos", tags=["modelos"])
def listar_modelos():
    """Retorna lista de todos os modelos disponíveis."""
    modelos = _modelos()
    return [
        {
            "id": m.id,
            "nome": m.nome,
            "descricao": m.descricao,
            "sistema": m.sistema,
        }
        for m in modelos.values()
    ]


@app.get("/api/modelos/{modelo_id}", tags=["modelos"])
def obter_modelo(modelo_id: str):
    """Retorna detalhes de um modelo específico."""
    modelos = _modelos()
    m = modelos.get(modelo_id)
    if not m:
        raise HTTPException(status_code=404, detail="Modelo não encontrado")
    return {
        "id": m.id,
        "nome": m.nome,
        "descricao": m.descricao,
        "sistema": m.sistema,
        "comprimento_barra_padrao_mm": m.comprimento_barra_padrao_mm,
        "componentes": [
            {
                "id": c.id,
                "perfil_codigo": c.perfil_codigo,
                "descricao": c.descricao,
                "formula_mm": c.formula_mm,
                "formula_largura_mm": c.formula_largura_mm,
                "formula_altura_mm": c.formula_altura_mm,
                "quantidade": c.quantidade,
                "tipo": c.tipo,
            }
            for c in m.componentes
        ],
        "acessorios": [
            {
                "id": a.id,
                "codigo": a.codigo,
                "descricao": a.descricao,
                "tipo": a.tipo,
                "quantidade": a.quantidade,
                "formula_mm": a.formula_mm,
            }
            for a in m.acessorios
        ],
    }


# ---------------------------------------------------------------------------
# Componentes calculados
# ---------------------------------------------------------------------------

@app.get("/api/componentes", tags=["calculo"])
def obter_componentes(modelo: str, largura: int, altura: int):
    """Retorna componentes e acessórios com medidas calculadas pelas fórmulas."""
    modelos = _modelos()
    m = modelos.get(modelo)
    if not m:
        raise HTTPException(status_code=404, detail="Modelo não encontrado")
    return {
        "modelo": modelo,
        "largura_mm": largura,
        "altura_mm": altura,
        "componentes": componentes_padrao(m, largura, altura),
        "acessorios": acessorios_padrao(m, largura, altura),
    }


# ---------------------------------------------------------------------------
# Cálculo do pedido
# ---------------------------------------------------------------------------

class ComponenteInput(BaseModel):
    perfil_codigo: str
    descricao: str
    quantidade: int
    tipo: str = "perfil"
    medida_mm: int | None = None
    largura_mm: int | None = None
    altura_mm: int | None = None


class AcessorioInput(BaseModel):
    codigo: str
    descricao: str
    quantidade: int
    tipo: str = "unidade"
    medida_mm: int | None = None


class PedidoInput(BaseModel):
    modelo: str
    largura: int
    altura: int
    componentes: list[ComponenteInput] | None = None
    acessorios: list[AcessorioInput] | None = None


@app.post("/api/calcular", tags=["calculo"])
def calcular(pedido: PedidoInput):
    """
    Calcula a lista de compra e plano de corte para um pedido.

    - **modelo**: ID do modelo (ex: `janela_correr_2_folhas_trav_lar`)
    - **largura**: largura do vão em mm
    - **altura**: altura do vão em mm
    - **componentes** (opcional): lista editada de componentes com medidas
    - **acessorios** (opcional): lista editada de acessórios
    """
    modelos = _modelos()
    catalogo = _catalogo()
    m = modelos.get(pedido.modelo)
    if not m:
        raise HTTPException(status_code=404, detail="Modelo não encontrado")

    try:
        componentes_editados = None
        if pedido.componentes is not None:
            componentes_editados = []
            for c in pedido.componentes:
                item: dict = {
                    "perfil_codigo": c.perfil_codigo,
                    "descricao": c.descricao,
                    "quantidade": c.quantidade,
                    "tipo": c.tipo,
                }
                if c.tipo == "vidro":
                    item["largura_mm"] = c.largura_mm
                    item["altura_mm"] = c.altura_mm
                else:
                    item["medida_mm"] = c.medida_mm
                componentes_editados.append(item)

        acessorios_editados = None
        if pedido.acessorios is not None:
            acessorios_editados = []
            for a in pedido.acessorios:
                item = {
                    "codigo": a.codigo,
                    "descricao": a.descricao,
                    "quantidade": a.quantidade,
                    "tipo": a.tipo,
                }
                if a.tipo == "linear":
                    item["medida_mm"] = a.medida_mm
                acessorios_editados.append(item)

        resultado = calcular_pedido(
            m,
            catalogo,
            pedido.largura,
            pedido.altura,
            componentes_editados=componentes_editados,
            acessorios_editados=acessorios_editados,
        )
        return {"texto": formatar_resultado(resultado)}

    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
