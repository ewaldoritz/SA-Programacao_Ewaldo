# Ajustes — Portal Hospitalar (Flask + SQLite)

Revisão de `app.py`, `login.html`, `dashboard.html`, `style.css`, `database.db`, `.gitignore`, `README.md` e `Comentários.md`.
Os itens marcados com ✅ foram **confirmados rodando o app** com o test client do Flask.

**Situação atual:** o projeto faz login com consulta ao banco e mostra o dashboard, mas só existe a operação **READ** do CRUD (1 de 4). Segurança e reprodutibilidade (rodar em outro PC) também estão pendentes.

---

## Resultado dos testes

| Teste | Resultado | Esperado |
|---|---|---|
| `GET /` | 404 | Redirecionar para o login |
| `GET /login` (minúsculo) | 404 | Funcionar (hoje só existe `/Login`) |
| `GET /Dashboard` **sem login** | 200, página vazia ✅ | Bloquear e mandar para o login |
| `GET /Dashboard?userid=999` | 200, página vazia ✅ | Mensagem de erro / redirecionar |
| `POST /Dashboard` | **500** ✅ | Rota nem deve aceitar POST |
| Login com senha errada | Mostra a palavra "Error" ✅ | Mensagem em português |
| Cabeçalho do dashboard | " – Portal do paciente" (nome do hospital vazio) ✅ | Nome do hospital preenchido |

---

## 🔴 Críticos (necessários para a entrega)

### 1. Banco não é recriável
- O `.gitignore` ignora `*.db` (correto), mas **não existe nenhum `CREATE TABLE` nem script SQL** no repositório. Em outro computador o SQLite cria um banco vazio e dá `no such table: users`.
- **Ajuste:** criar `inicializar_banco()` com `CREATE TABLE IF NOT EXISTS users (...)` e chamá-la antes de `app.run()`. Ou versionar um `estrutura.sql`.

```python
def inicializar_banco():
    """Cria a tabela users caso ela ainda não exista."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                userID   INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        """)
```

### 2. Faltam CREATE, UPDATE e DELETE
Hoje as duas funções do banco (`db_readLogin`, `db_userRead`) são só `SELECT`.
- **CREATE:** `INSERT INTO users (username, password) VALUES (?, ?)` — tela/rota de cadastro de usuário fictício.
- **UPDATE:** `UPDATE users SET username = ? WHERE userID = ?` — validar que o novo nome não existe em outra conta (`UNIQUE` vai lançar `IntegrityError`; tratar).
- **DELETE:** `DELETE FROM users WHERE userID = ?` — com confirmação, usando conta de teste.
- Ligar tudo à interface (formulários/botões), não só funções soltas, para dar para **demonstrar à banca**.

### 3. Senha em texto puro
- O banco guarda `admin` / `admin123` sem proteção, e `user_check()` compara direto (`password == compare[2]`).
- **Ajuste:** `generate_password_hash()` ao cadastrar e `check_password_hash()` no login (já vem com o Flask, módulo `werkzeug.security`).
- ⚠️ Ao migrar, **o usuário `admin` atual deixa de logar** (a senha dele está em texto). Recadastre-o com hash ou gere o hash dele uma vez.

```python
from werkzeug.security import generate_password_hash, check_password_hash

# cadastro
hash_ = generate_password_hash(senha)

# login (compare[2] é o hash vindo do banco)
if compare and check_password_hash(compare[2], senha):
    ...
```

### 4. Sem sessão: qualquer pessoa acessa o dashboard ✅
- `/Dashboard` lê `request.args.get('userid')`. Sem login, ou trocando o número na URL, a rota responde 200 (e com outro id mostraria os dados de outra conta).
- **Ajuste:** `app.secret_key` + `session['user_id'] = ...` no login; no dashboard ler **da sessão**, nunca da URL; se não houver sessão, `redirect(url_for('login'))`.
- **"Sair"** hoje é só um link para `/Login`: precisa chamar uma rota que faça `session.clear()`.

```python
app.secret_key = os.environ.get("SECRET_KEY", "troque-em-producao")

@app.route('/dashboard')
def dashboard():
    user_id = session.get('user_id')
    if user_id is None:
        return redirect(url_for('login'))
    user = db_userRead(user_id)
    if user is None:
        session.clear()
        return redirect(url_for('login'))
    return render_template('dashboard.html', user=user)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
```

### 5. `POST` no dashboard quebra (erro 500) ✅
```python
if request.method == 'POST':
    pass          # a função termina sem return → TypeError / 500
```
- **Ajuste:** remover `methods=['POST', 'GET']` do dashboard (é só consulta) e apagar o `if ... pass`.

---

## 🟠 Importantes

### 6. Usuário inexistente
- `db_userRead()` devolve `None`, e o template acessa `user[1]` e `user[0]`. O Jinja não estoura: ele renderiza **uma página vazia com status 200** ✅. Tratar na rota (exemplo no item 4).

### 7. Conexões SQLite não são fechadas
- `with sqlite3.connect(...) as conn` só controla a transação (commit/rollback); **não fecha** a conexão.
- **Ajuste:** uma função única de acesso, por exemplo com `contextlib.closing`, e `try/except` para `OperationalError` (tabela inexistente), `IntegrityError` (nome duplicado) e falhas de gravação.

```python
from contextlib import closing

def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # permite user['username'] em vez de user[1]
    return conn

def db_userRead(user_id):
    """Retorna o usuário pelo ID ou None se não existir."""
    with closing(conectar()) as conn:
        return conn.execute(
            "SELECT userID, username FROM users WHERE userID = ?", (user_id,)
        ).fetchone()
```

### 8. `debug=True` fixo no código
- O modo debug do Flask expõe um console interativo no navegador. Deixe ligado só em desenvolvimento (`debug=os.environ.get("FLASK_DEBUG") == "1"`) e nunca no que for publicado.

### 9. `user_check()` depende de `request.form` escondido
- A função lê o formulário por dentro, em vez de receber os dados. Prefira `user_check(compare, username, password)`. Além disso, comparar o `username` de novo é redundante: a consulta já filtrou por ele.

### 10. Sem proteção CSRF e sem validação de entrada
- Quando os formulários de cadastro/alteração/exclusão existirem, eles precisam de token CSRF (Flask-WTF ou token manual na sessão), e os campos de validação mínima (vazio, tamanho máximo, espaços).
- **DELETE nunca por link `GET`** — usar `POST` com confirmação.

### 11. Rotas e mensagens
- Rotas em minúsculo e uma rota raiz: `/` → login, `/login`, `/dashboard`, `/logout`. Hoje `/` e `/login` dão 404 ✅.
- A mensagem de erro do login é a palavra `Error` (inglês). Trocar por "Usuário ou senha inválidos." Dica: use `flash()` ou mostre o `<div id="error">` só quando houver erro.

---

## 🟡 Interface (HTML/CSS)

### 12. Botão "Confirmar" sem estilo
- O CSS estiliza `button { ... }`, mas o HTML usa `<input type="submit">`. A regra `input { ... }` é a que vale, então o botão fica sem o azul do tema. **Ajuste:** trocar por `<button type="submit">Confirmar</button>` (ou estilizar `input[type=submit]`).

### 13. Dashboard com campos vazios
- Os `<span data-field="...">` (hospital, idade, tipo sanguíneo, médico, alergias) e os `<tbody id="appointments|medications|results">` estão vazios: sobraram de uma versão antiga que preenchia por JavaScript. Hoje **não há script**, então aparecem em branco.
- **Ajuste:** ou preencher com dados do banco, ou **remover/ocultar** esses blocos por enquanto (a orientação do `Comentários.md` é concluir o CRUD de usuários antes de expandir o portal). O nome do hospital pode ir direto no HTML.
- "Nome:" mostra o `username`; se não tiver uma coluna de nome, o rótulo deveria ser "Usuário".

### 14. Detalhes de HTML
- `login.html` usa `lang="en"` com conteúdo em português; `dashboard.html` usa `lang="PT-BR"` → padronizar `lang="pt-BR"` nos dois.
- Acentos/termos: "Doutor Primario" → "Médico responsável"; "Tempo" → "Horário"; "Informação do Paciente" → "Informações do Paciente".
- CSS sem uso: `.hint`, `.grid`, `.vital`, `.tag`, `.ok`, `.warn`. Remover ou usar.
- Opcional: `type="password"` já está correto; adicionar `required` nos campos do login.

---

## 🟢 Repositório e documentação

### 15. README vazio
O arquivo tem 0 bytes. Incluir: objetivo, tecnologias, dependências, como instalar, **como inicializar o banco**, comando de execução (`python app.py`), funcionalidades, limitações conhecidas e o aviso de que só usa dados fictícios.

### 16. `requirements.txt`
Não existe. As versões instaladas no `.venv` são Flask 3.1.3 e Werkzeug 3.1.9. Gere com `pip freeze > requirements.txt` (ou liste só `Flask`).

### 17. Comentários e docstrings
- Só há dois comentários `# #` sem conteúdo. Adicionar docstrings nas funções de banco e comentários nas rotas e na regra de autenticação (CT7 da SA).
- Padronizar nomes: hoje misturam `db_readLogin`, `db_userRead` e `userID`. Sugestão: `snake_case` (`ler_login`, `ler_usuario`, `user_id`). Evitar `id` como parâmetro (esconde a função nativa `id`).

### 18. Organização do repositório
- Existem dois arquivos parecidos na raiz: **`ajuste.md`** (vazio) e este **`ajustes.md`**. Escolha um e apague o outro.
- `Comentários.md` tem acento no nome, o que causa problemas em alguns sistemas (o zip mostrou `Coment#U00e1rios.md`). Renomear para `comentarios.md`.
- Ao compartilhar o projeto, **não inclua o `.venv`** (representa quase todo o tamanho do zip, ~18 MB). Ele já está no `.gitignore`, então no GitHub não vai; só o zip o carregou.
- Como o `database.db` fica fora do Git, o login `admin` / `admin123` só funciona na sua máquina. Com o item 1 resolvido, crie um usuário de teste pelo próprio cadastro (ou um script de seed) e documente no README.

### 19. Commits
- Fazer commits pequenos e com mensagem clara a cada item concluído (ex.: `Adiciona criação automática da tabela users`) e dar `push`. A entrega pede publicação no GitHub.

---

## Ordem sugerida de trabalho

- [ ] 1. `inicializar_banco()` (criar a tabela automaticamente)
- [ ] 2. Hash de senha (cadastro + login) e recriar o usuário de teste
- [ ] 3. CREATE: cadastro de usuário
- [ ] 4. Sessão: `secret_key`, `session`, proteção do dashboard e `/logout`
- [ ] 5. READ: tratar usuário inexistente
- [ ] 6. UPDATE: alterar o nome de usuário
- [ ] 7. DELETE: excluir conta de teste, com confirmação (via POST)
- [ ] 8. Remover `POST` do dashboard e `debug=True` fixo
- [ ] 9. Conexões fechadas + tratamento de erros
- [ ] 10. Corrigir interface (botão, campos vazios, `lang`, acentos, mensagens)
- [ ] 11. README, `requirements.txt`, docstrings
- [ ] 12. Executar os testes abaixo e fazer push

## Testes finais para demonstrar

| Teste | Esperado |
|---|---|
| Rodar sem `database.db` | Tabela criada automaticamente |
| Cadastrar usuário fictício | Aparece no banco, senha em hash |
| Login válido | Dashboard abre |
| Senha incorreta | Mensagem "Usuário ou senha inválidos." |
| `/dashboard` sem login | Redireciona para o login |
| Trocar o id na URL | Não mostra outra conta |
| Alterar o nome de usuário | Registro atualizado; nome duplicado é recusado |
| Excluir conta de teste | A conta deixa de existir |
| Reiniciar o app | Os dados continuam |
| Sair | Dashboard deixa de ficar acessível |
