# 🧭 Padrão de desenvolvimento

> Um histórico de commits bem escrito conta a história do projeto.
> Quem chegar depois, inclusive você daqui a seis meses, entende o que foi feito e por quê.

---

## ✍️ Mensagens de commit

Seguimos o [Conventional Commits](https://www.conventionalcommits.org/pt-br/).

> 💡 **Tipo em inglês, descrição em português, começando com verbo.**

```
tipo: descrição curta
```

### 🏷️ Tipos

| | Tipo | Quando usar | Exemplo |
|:-:|---|---|---|
| ✨ | `feat` | Funcionalidade nova | `feat: cria endpoint de listagem de documentos` |
| 🐛 | `fix` | Correção de erro | `fix: corrige paginação da listagem` |
| 📝 | `docs` | Só documentação | `docs: explica no README como rodar o projeto` |
| 📦 | `build` | Dependências, estrutura, Docker, deploy | `build: adiciona pgvector ao docker-compose` |
| ✅ | `test` | Testes | `test: cobre envio de documento inválido` |
| ♻️ | `refactor` | Reorganiza código sem mudar o comportamento | `refactor: move extração de texto para servicos/` |
| 🎨 | `style` | Formatação, sem mudar lógica | `style: aplica ruff format` |
| ⚡ | `perf` | Desempenho | `perf: cria índice HNSW nos vetores` |

### 📏 Regras

- 🎯 **Uma mudança por commit.** Se a descrição precisar de "e", provavelmente são dois commits.
- ✂️ **Descrição de até 60 caracteres**, no imperativo: "cria", "corrige", "adiciona".
- 🔍 **Escopo opcional** entre parênteses: `feat(documentos): ...`

### ✅ Exemplos

| | Mensagem |
|:-:|---|
| 👍 | `feat(documentos): adiciona filtro por status` |
| 👎 | `ajustes` |
| 👎 | `feat: cria model, corrige rota e atualiza README` |

---

## 🚦 Antes de cada commit

- [ ] O servidor sobe sem erro (`python manage.py runserver`)
- [ ] `git status` não mostra `.env`, `db.sqlite3` nem `.venv`
- [ ] A mensagem segue o padrão acima