# Cerebro

Assistente de conhecimento pessoal que roda na sua máquina e confere cada resposta na fonte.

**Status:** em desenvolvimento. Hoje o projeto recebe documentos e os divide em trechos
rastreáveis. Busca, respostas e verificação ainda não existem.

## Como rodar

Requer Python 3.11 ou superior.

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/uvicorn app.main:app --reload
```

A documentação interativa da API fica em http://localhost:8000/docs.

O banco é criado em `data/cerebro.db`. Para mudar o local, defina `CEREBRO_DB`.

## Rotas

| Método | Rota | Função |
|---|---|---|
| GET | `/health` | Verifica se a API está no ar |
| POST | `/documents` | Adiciona um PDF, Markdown ou TXT (até 50 MB) |
| GET | `/documents` | Lista os documentos |
| DELETE | `/documents/{id}` | Remove o documento e seus trechos |

## Estrutura

```
app/
  routes/     entrada HTTP e tradução de erros
  services/   leitura de arquivos, divisão em trechos, ingestão
  storage/    esquema e acesso ao SQLite
tests/
```

Cada trecho guarda página, início e fim no texto original. É isso que permite conferir
uma citação por código, sem depender do modelo.

## Testes

```bash
.venv/bin/pytest
.venv/bin/ruff check .
```

## Próximas etapas

- [ ] Ingestão de links
- [ ] Busca híbrida (FTS5 e vetores)
- [ ] Respostas com citação via Ollama
- [ ] Verificação das citações
- [ ] Conjunto de avaliação com gabarito
- [ ] Interface web, resumos e tags

## Licença

[MIT](LICENSE)
