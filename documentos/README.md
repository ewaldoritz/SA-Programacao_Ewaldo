# 🏥 Portal do Paciente — Hospital Geral Rio Negrinho

Aplicação web feita com **Flask** que simula o portal de um hospital: o paciente faz **login** e acessa um **dashboard** com as suas informações.

Projeto da Situação de Aprendizagem nº 1 — *Da Ideia ao Código* (Técnico em Desenvolvimento de Sistemas, unidade curricular Programação de Aplicativos).

**Aluno:** Ewaldo da Silva Ritzmann Neto · **Turma:** Rio Negrinho — Manhã

> ⚠️ Projeto acadêmico: use **apenas dados fictícios**.

---

## O que a aplicação faz

- **Login (`/login`)** e **Sair (`/logout`)**, com sessão (o usuário nunca vai na URL).
- **Cadastro (`/cadastro`)** — *CREATE*: cria o usuário com a senha em hash.
- **Dashboard (`/dashboard`)** — *READ*: mostra os dados do paciente logado (idade, tipo sanguíneo, médico, alergias, consultas, medicamentos e resultados de testes). Os dados vêm de um **arquivo JSON** e são exibidos pelo **Jinja**, sem JavaScript.
- **Minha conta (`/conta`)** — *UPDATE*: alterar o nome de usuário (nome repetido é recusado); *DELETE*: excluir a conta (com senha e caixa de confirmação, via `POST`).

## Tecnologias

| Camada | Tecnologia |
| --- | --- |
| Backend | Python 3 + Flask |
| Banco de dados | SQLite (módulo `sqlite3`) — só o login |
| Dados do paciente | Arquivos JSON lidos pelo Flask e exibidos pelo Jinja |
| Interface | Templates HTML (Jinja2) + CSS, **sem JavaScript** |

## Como executar

Requisitos: **Python 3.8+** e um navegador moderno.

```bash
pip install -r requirements.txt
cd aplicativo/codigo
python app.py          # no Linux/macOS, se necessário: python3 app.py
```

Acesse `http://127.0.0.1:5000/` (leva ao login). Para encerrar: `Ctrl + C`.

O banco **é criado automaticamente** na primeira execução (`banco_de_dados/database.db`, a partir de `banco_de_dados/estrutura.sql`). Para recomeçar do zero, apague o `database.db` e rode de novo.

Variáveis de ambiente opcionais: `SECRET_KEY` (chave da sessão; sem ela, uma chave aleatória é gerada a cada execução), `FLASK_DEBUG=1` (liga o modo debug, só para desenvolvimento) e `DATABASE_PATH` (outro caminho para o banco).

## Logins de teste (fictícios)

Criados automaticamente quando o banco está vazio:

| Usuário | Senha | Dados (JSON) | Observação |
| --- | --- | --- | --- |
| `maria` | `maria123` | `paciente_1.json` | Ficha completa |
| `joao` | `joao123` | `paciente_2.json` | Sem alergias (mostra "Nenhuma registrada") |
| `ana` | `ana123` | `paciente_3.json` | Sem medicamentos (mostra aviso de lista vazia) |

Um usuário criado pelo `/cadastro` não tem JSON: o dashboard mostra "Ainda não há dados clínicos cadastrados".

## Como os JSONs funcionam

Cada paciente tem um arquivo `banco_de_dados/pacientes/paciente_<userID>.json`, ligado ao **ID** do usuário (e não ao nome, para que alterar o nome de usuário não quebre o vínculo). O `app.py` lê o arquivo e entrega o dicionário ao template, que usa `{{ }}`, `{% for %}` e `{% if %}`:

```json
{
  "nome": "Maria Souza Oliveira",
  "idade": 34,
  "tipo_sanguineo": "O+",
  "medico_responsavel": "Dra. Helena Prado",
  "alergias": ["Dipirona", "Poeira"],
  "consultas":    [{ "data": "2026-12-10", "horario": "09:30", "medico": "...", "departamento": "..." }],
  "medicamentos": [{ "nome": "Losartana", "dose": "50 mg", "frequencia": "1 comprimido ao dia" }],
  "resultados":   [{ "teste": "Glicemia em jejum", "data": "2026-11-20", "resultado": "92 mg/dL", "status": "Normal" }]
}
```

- Datas em `AAAA-MM-DD` (o filtro `data_br` mostra `DD/MM/AAAA`).
- `status`: `Normal` (etiqueta verde); qualquer outro valor (ex.: `Atenção`) fica em amarelo.
- Campo ausente aparece como "—" e lista vazia mostra um aviso; JSON inválido mostra uma mensagem de erro sem derrubar a página.
- Para adicionar um paciente: crie o usuário e salve o JSON com o `userID` dele (veja em `users`).

## Estrutura do projeto

```text
.
├── README.md
├── requirements.txt
├── ajustes.md                      # lista de correções (já aplicadas)
├── documentos/
│   └── SA_INTEGRAL.md              # enunciado da Situação de Aprendizagem
├── banco_de_dados/
│   ├── estrutura.sql               # CREATE TABLE (executado pelo app)
│   ├── crud.sql                    # as 4 operações do CRUD
│   ├── pacientes/
│   │   └── paciente_<userID>.json  # dados exibidos no dashboard
│   └── database.db                 # criado automaticamente (não versionado)
└── aplicativo/
    ├── codigo/
    │   ├── app.py                  # rotas, banco, sessão, CSRF
    │   └── test_app.py             # testes automatizados
    └── interface/
        ├── static/style.css
        └── templates/              # base, login, cadastro, dashboard, conta, erro
```

## Rotas

| Método | Rota | Função |
| --- | --- | --- |
| `GET` | `/` | Redireciona para o dashboard (logado) ou login |
| `GET`/`POST` | `/login` | Formulário e validação do login |
| `GET` | `/logout` | Encerra a sessão |
| `GET`/`POST` | `/cadastro` | Cadastro de usuário (CREATE) |
| `GET` | `/dashboard` | Painel do paciente (READ) — exige login |
| `GET` | `/conta` | Tela de alterar/excluir conta |
| `POST` | `/conta/alterar` | Altera o nome de usuário (UPDATE) |
| `POST` | `/conta/excluir` | Exclui a conta (DELETE) |

## Segurança implementada

- Senhas com **hash** (`werkzeug.security`); nunca em texto puro.
- **Sessão** assinada: o dashboard usa o usuário da sessão, nunca o da URL.
- **Token CSRF** em todos os formulários `POST`.
- Consultas SQL parametrizadas (`?`), conexões sempre fechadas e erros do SQLite tratados.
- Conteúdo dos JSONs é escapado pelo Jinja (sem XSS).
- `debug` desligado por padrão.

## Testes

```bash
cd aplicativo/codigo
python -m unittest -v
```

29 testes cobrem: criação do banco, login/logout, proteção do dashboard, CRUD, CSRF, JSONs (completo, vazio, inválido, inexistente) e ausência de JavaScript nos templates. Usam um banco temporário.

## Limitações conhecidas

- Projeto acadêmico, sem HTTPS nem limite de tentativas de login: não use em produção.
- Se **todos** os usuários forem excluídos, os logins de teste são recriados na próxima execução (o banco vazio dispara a criação).
- Excluir a conta não apaga o arquivo JSON do paciente.
