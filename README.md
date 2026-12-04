# 🏥 Portal do Paciente — Hospital Geral Rio Negrinho

Aplicação web feita com **Flask** que simula o portal de um hospital: o paciente faz **login** e acessa um **dashboard** com suas informações.

Projeto da Situação de Aprendizagem nº 1 — *Da Ideia ao Código* (Técnico em Desenvolvimento de Sistemas, unidade curricular Programação de Aplicativos).

**Aluno:** Ewaldo da Silva Ritzmann Neto · **Turma:** Rio Negrinho — Manhã

---

## O que a aplicação faz

- **Tela de login (`/Login`):** o usuário informa nome de usuário e senha. O sistema consulta o banco SQLite; se as credenciais conferem, redireciona para o dashboard, e se não, exibe uma mensagem de erro na própria tela.
- **Dashboard do paciente (`/Dashboard`):** mostra o nome e o ID do paciente logado, além de cartões para dados do paciente, consultas agendadas, medicamentos e resultados de testes recentes.
- **Sair:** o link "Sair" volta para a tela de login.

### Estado atual do desenvolvimento

- ✅ Login com consulta ao banco de dados.
- ✅ Dashboard exibindo nome e ID do usuário vindos do banco.
- 🚧 Os campos de idade, tipo sanguíneo, médico, alergias, consultas, medicamentos e resultados de testes existem no HTML, mas **ainda não são preenchidos** (não há dados nem código para isso).

---

## Tecnologias

| Camada | Tecnologia |
| --- | --- |
| Backend | Python 3 + Flask |
| Banco de dados | SQLite (módulo `sqlite3`, já incluso no Python) |
| Interface | Templates HTML (Jinja2) + CSS |

---

## O que é necessário para executar

- **Python 3.8 ou superior.**
- **Flask** (única dependência externa).
- Um navegador moderno.
- O **banco de dados `database.db`** com a tabela `users` (veja a seção abaixo).

Instale o Flask:

```bash
pip install flask
```

---

## Preparar o banco de dados

O código espera o arquivo `aplicativo/database.db` com a tabela `users` nas colunas **`userID`**, **`username`** e **`password`**. O `.gitignore` ignora arquivos `*.db`, então o banco **não vem junto com o repositório** e precisa ser criado por quem clonar o projeto.

Crie o banco com este script (na pasta `aplicativo`):

```bash
cd aplicativo
python
```

```python
import sqlite3

conn = sqlite3.connect("database.db")
conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        userID INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        password TEXT NOT NULL
    )
""")
# Usuário fictício para teste
conn.execute("INSERT INTO users (username, password) VALUES ('maria', '123')")
conn.commit()
conn.close()
```

> ⚠️ **Atenção ao nome das colunas:** o `database.db` enviado junto com o projeto tem a tabela `users` com as colunas `id`, `name` e `password`, mas o `app.py` consulta `userID` e `username`. Com esse arquivo o login falha com erro do SQLite (`no such column`). Recrie a tabela com o script acima ou renomeie as colunas.

Use apenas **dados fictícios**, como pede o enunciado da atividade.

---

## Como executar

1. Abra um terminal na pasta do projeto.
2. Entre na pasta do código:

   ```bash
   cd aplicativo/codigo
   ```

3. Inicie o servidor:

   ```bash
   python app.py
   ```

   (no Linux/macOS, se necessário, use `python3 app.py`)

4. Acesse no navegador:

   ```
   http://127.0.0.1:5000/Login
   ```

   A rota `/` não existe, então é preciso acessar `/Login` diretamente.

5. Entre com o usuário de teste (`maria` / `123`, se você usou o script acima).
6. Para encerrar, pressione `Ctrl + C` no terminal.

---

## Estrutura do projeto

```text
.
├── README.md
├── Comentários.md                 # devolutiva do professor
├── documentos/
│   └── SA_INTEGRAL.md             # enunciado da Situação de Aprendizagem
├── aplicativo/
│   ├── codigo/
│   │   └── app.py                 # aplicação Flask (rotas e acesso ao banco)
│   ├── database.db                # banco SQLite (não versionado)
│   └── interface/
│       ├── static/
│       │   └── style.css          # estilos
│       └── templates/
│           ├── login.html         # tela de login
│           └── dashboard.html     # painel do paciente
└── .gitignore
```

---

## Rotas

| Método | Rota | Função |
| --- | --- | --- |
| `GET` | `/Login` | Exibe o formulário de login |
| `POST` | `/Login` | Valida as credenciais; redireciona para `/Dashboard?userid=<id>` ou mostra erro |
| `GET` | `/Dashboard?userid=<id>` | Exibe o painel do paciente com o ID informado |

## Banco de dados

Tabela **`users`**:

| Coluna | Tipo | Descrição |
| --- | --- | --- |
| `userID` | INTEGER, chave primária, autoincremento | Identificador do usuário |
| `username` | TEXT, obrigatório | Nome de usuário (exibido no dashboard) |
| `password` | TEXT, obrigatório | Senha |

---

## Limitações conhecidas

Por ser um projeto acadêmico em andamento, **não deve ser usado em produção**:

- As senhas são salvas e comparadas em **texto puro**, sem criptografia (hash).
- Não há **sessão**: o ID do usuário vai na URL (`?userid=`), então qualquer pessoa pode abrir o dashboard de outro usuário trocando o número, sem fazer login.
- O servidor roda com `debug=True`, que deve ser desativado fora do ambiente de desenvolvimento.
- A rota `/Dashboard` aceita `POST`, mas não tem uso para ele.
