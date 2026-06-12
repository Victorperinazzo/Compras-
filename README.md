# Compras Amplial

Ferramenta de linha de comando para gerar **lista de compra de matéria-prima** e **lista de corte** para esquadrias de alumínio.

## Instalação

```bash
cd "Compras Amplial"
py -m pip install -e .
```

## Uso

### Listar modelos disponíveis

```bash
compras listar
```

### Editar quantidade e medida (interface web)

```bash
compras montar janela_correr_2_folhas -l 1500 -a 1200
```

Abre o navegador com uma tabela editável de todos os perfis. Ajuste **quantidade** e **medida (mm)** de cada peça e clique em **Gerar lista de compra e corte**.

### Gerar lista de compra e corte (direto)

```bash
compras comprar janela_correr_2_folhas -l 1500 -a 1200
```

Parâmetros:
- `modelo` — ID do produto (ex: `janela_correr_2_folhas`, `porta_correr_2_folhas`, `janela_fixa`)
- `-l` / `--largura` — largura do vão em mm
- `-a` / `--altura` — altura do vão em mm
- `-o` / `--saida` — (opcional) salvar em arquivo

### Sem instalar (alternativa)

```bash
py -m compras_amplial listar
py -m compras_amplial comprar janela_correr_2_folhas -l 1500 -a 1200
```

## Cadastrar novos modelos

1. Adicione os perfis em `dados/perfis.json`
2. Crie um arquivo JSON em `dados/modelos/` com os componentes e fórmulas

### Variáveis nas fórmulas

| Variável | Significado        |
|----------|--------------------|
| `L`      | Largura do vão (mm)|
| `A`      | Altura do vão (mm) |

Exemplo de componente:

```json
{
  "perfil_codigo": "MARCO-74",
  "descricao": "Marco superior",
  "formula_mm": "L - 2",
  "quantidade": 1
}
```

## Estrutura do projeto

```
Compras Amplial/
├── compras_amplial/     # Código Python
├── dados/
│   ├── perfis.json      # Catálogo de perfis
│   └── modelos/         # Um JSON por modelo de produto
└── README.md
```
