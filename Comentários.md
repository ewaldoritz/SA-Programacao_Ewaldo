# Devolutiva formativa — B4 da SA

**Estudante:** Ewaldo da Silva Ritzmann Neto  
**Turma:** Rio Negrinho — Manhã  
**Unidade Curricular:** Programação de Aplicativos  
**Projeto:** Portal Hospitalar — Área do Paciente  
**Atividade:** Banco de dados e operações CRUD  
**Referência da revisão:** 03/12/2026  
**Commit analisado:** `4e78e53c`  
**Arquivos analisados:** `aplicativo/codigo/app.py`, `login.html`, `dashboard.html`, `.gitignore` e `README.md`

## O que você já conseguiu desenvolver

Ewaldo, na avaliação anterior, um dos principais problemas identificados no Portal Hospitalar era que o formulário de login encaminhava o usuário para o dashboard sem verificar suas credenciais.

Nesta nova entrega, você modificou esse comportamento e passou a consultar informações armazenadas em um banco SQLite antes de permitir o acesso.

Também foram realizadas alterações no dashboard, que passou a receber o identificador e o nome do usuário recuperados pelo Python.

Essas alterações representam uma evolução em relação à entrega anterior, principalmente na comunicação entre a interface, o servidor Flask e o banco de dados.

Pontos positivos identificados:

- Importação e utilização da biblioteca `sqlite3`.
- Definição do caminho do banco por meio de `Path`.
- Criação da variável `DB_PATH`.
- Separação das consultas em funções específicas.
- Utilização da função `db_readLogin()` para consultar as credenciais.
- Utilização da função `db_userRead()` para recuperar informações do usuário.
- Utilização de consultas SQL parametrizadas.
- Implementação da função `user_check()`.
- Verificação da existência do usuário antes da comparação das credenciais.
- Apresentação de uma mensagem de erro quando o login não é aceito.
- Utilização de Jinja2 para apresentar informações recuperadas do banco.
- Manutenção da separação entre Python, HTML e CSS.

Entretanto, a atividade de banco de dados ainda está incompleta.

## Comparação com a devolutiva anterior

### 1. Verificação das credenciais — ATENDIDO NO CÓDIGO

Anteriormente, o sistema recebia os dados do formulário e redirecionava o usuário sem verificar as informações.

Agora, a função `db_readLogin()` realiza uma consulta semelhante a:

    SELECT userID, username, password
    FROM users
    WHERE username = ?

A função `user_check()` verifica se o usuário foi encontrado e compara as informações recebidas pelo formulário.

Essa alteração corrige parte importante do comportamento anterior.

Ainda será necessário melhorar a maneira como as senhas são armazenadas e verificadas.

### 2. Encaminhamento de informações pela URL — PARCIALMENTE ATENDIDO

Na avaliação anterior, foi recomendado evitar o envio das credenciais pela URL.

A versão atual não encaminha diretamente a senha durante o redirecionamento.

Entretanto, utiliza:

    return redirect(
        url_for('dashboard', userid=userID)
    )

O identificador do usuário continua sendo enviado como parâmetro da URL.

Esse identificador não deve ser utilizado isoladamente como mecanismo de autorização.

### 3. Informações dinâmicas no dashboard — PARCIALMENTE ATENDIDO

A versão atual recupera o nome e o identificador do usuário.

No HTML, foram identificadas as expressões:

    {{ user[1] }}
    {{ user[0] }}

Esses valores são fornecidos pelo Python após a consulta ao banco.

Entretanto, as áreas de consultas agendadas, medicamentos, exames, alergias e demais informações do paciente continuam sem integração efetiva com o banco.

### 4. Tratamento do método POST no dashboard — PENDENTE

A rota do dashboard continua apresentando:

    if request.method == 'POST':
        pass

Esse trecho permanece sem implementação.

Caso a página seja destinada apenas à consulta de informações, não existe necessidade de disponibilizar o método POST nessa rota.

### 5. Documentação do código — PARCIALMENTE ATENDIDO

Os nomes das funções permitem compreender parte das suas responsabilidades.

Entretanto, ainda existem poucos comentários explicando as consultas, as regras de autenticação e o funcionamento das rotas.

## Implementação das operações CRUD

A análise do código permitiu identificar a seguinte situação:

| Operação | Finalidade | Situação |
|---|---|---|
| CREATE | Cadastrar registros | Não implementado |
| READ | Consultar registros | Implementado |
| UPDATE | Alterar registros | Não implementado |
| DELETE | Excluir registros | Não implementado |

As funções `db_readLogin()` e `db_userRead()` utilizam comandos SELECT.

Embora sejam consultas diferentes, ambas representam a mesma operação do CRUD: READ.

A autenticação de um usuário não representa uma operação CREATE, pois nenhum novo registro é inserido no banco durante o login.

É necessário implementar as demais operações para concluir a atividade.

## O que precisa ser corrigido

### 6. Disponibilizar a estrutura do banco de dados

O arquivo Python utiliza:

    DB_PATH = BASE_DIR / 'database.db'

As consultas pressupõem a existência de uma tabela chamada `users`.

Entretanto, não foi identificado um comando CREATE TABLE responsável por criar essa tabela.

Também não foi localizado um script SQL de inicialização no repositório.

O arquivo `.gitignore` possui a configuração:

    *.db

Essa configuração é adequada para evitar a publicação de bancos locais.

O problema não está em deixar de publicar o arquivo `database.db`, mas em não disponibilizar uma maneira de recriá-lo.

Ao executar o projeto em outro computador, o SQLite poderá criar um banco vazio. Nesse cenário, as consultas à tabela `users` poderão apresentar o erro:

    sqlite3.OperationalError: no such table: users

**Como melhorar:**

Crie uma função de inicialização do banco.

Exemplo:

    def inicializar_banco():
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    userID INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL
                )
            """)

Essa função deverá ser executada antes de iniciar as operações da aplicação.

Também é possível disponibilizar a estrutura em um arquivo `estrutura.sql`.

### 7. Implementar a operação CREATE

Atualmente, o sistema consegue consultar usuários que já existem no banco.

Entretanto, não existe uma função responsável por cadastrar novos usuários.

Uma possibilidade é desenvolver uma função que utilize:

    INSERT INTO users (username, password)
    VALUES (?, ?);

A senha deverá ser protegida por hash antes da gravação.

Implemente inicialmente um cadastro administrativo de usuários fictícios.

Não é necessário criar um sistema hospitalar completo para concluir essa etapa.

### 8. Implementar a operação UPDATE

O usuário cadastrado precisa possuir alguma informação que possa ser atualizada.

Por exemplo, permita alterar o nome de usuário:

    UPDATE users
    SET username = ?
    WHERE userID = ?;

A operação deverá verificar se o usuário existe e se o novo nome já está sendo utilizado por outra conta.

Também é importante confirmar que o identificador selecionado corresponde ao usuário autorizado a realizar a alteração.

### 9. Implementar a operação DELETE

Não foi identificada uma função responsável por excluir registros.

Para demonstrar a operação, utilize uma conta fictícia criada exclusivamente para testes.

Exemplo:

    DELETE FROM users
    WHERE userID = ?;

A exclusão deverá ser realizada mediante confirmação e autorização.

Em um sistema hospitalar real, a exclusão de informações clínicas exige regras específicas de segurança e preservação do histórico.

Neste projeto educacional, concentre-se inicialmente no gerenciamento de contas fictícias.

### 10. Corrigir a segurança das senhas

A função `user_check()` realiza uma comparação direta:

    return username == compare[1] and password == compare[2]

Essa implementação indica que a senha é comparada diretamente com o conteúdo armazenado no banco.

**Como melhorar:**

Utilize as funções de segurança do Werkzeug:

    from werkzeug.security import (
        generate_password_hash,
        check_password_hash
    )

Durante o cadastro:

    senha_hash = generate_password_hash(senha)

Armazene o hash no banco.

Durante o login:

    check_password_hash(senha_hash, senha)

Dessa forma, não será necessário armazenar a senha original.

Utilize somente credenciais fictícias durante os testes.

### 11. Implementar o controle de sessão

Atualmente, o dashboard recupera o identificador por meio de:

    userID = request.args.get('userid')

Isso permite que o identificador seja informado diretamente na URL.

A aplicação não demonstra uma verificação de sessão autenticada antes de consultar os dados correspondentes.

Em um portal hospitalar, cada usuário deve acessar apenas as informações para as quais possui autorização.

**Como melhorar:**

Utilize o recurso `session` do Flask.

Após a autenticação, armazene o identificador do usuário na sessão.

Na rota do dashboard, verifique se existe uma sessão autenticada antes de consultar o banco.

A identificação de um usuário não deve depender exclusivamente de um parâmetro recebido pela URL.

A funcionalidade de sair também deverá encerrar a sessão.

### 12. Tratar usuários inexistentes

A função `db_userRead()` utiliza:

    return cursor.fetchone()

Quando nenhum registro é encontrado, essa operação retorna `None`.

Entretanto, o template tenta acessar diretamente:

    {{ user[1] }}
    {{ user[0] }}

Antes de enviar as informações ao HTML, verifique se a consulta encontrou um registro válido.

Caso contrário, apresente uma mensagem adequada ou redirecione o usuário para o login.

### 13. Melhorar o tratamento das conexões

O código utiliza:

    with sqlite3.connect(DB_PATH) as conn:

Essa estrutura auxilia no controle das transações.

Entretanto, o gerenciador de contexto da conexão SQLite não fecha automaticamente a conexão ao finalizar o bloco.

Organize uma função de acesso ao banco que garanta o fechamento das conexões e o tratamento das exceções.

Também é necessário tratar falhas relacionadas a tabelas inexistentes, duplicidades e problemas de gravação.

## Oportunidades de melhoria

### 14. Ampliar gradualmente as informações do portal

O dashboard já apresenta espaços destinados a:

- Informações do paciente.
- Consultas agendadas.
- Medicamentos.
- Resultados de exames.

Não é necessário implementar todas essas funcionalidades simultaneamente.

Conclua primeiro o CRUD de usuários.

Depois, caso exista tempo, desenvolva uma tabela de consultas agendadas relacionada ao identificador do paciente.

Essa implementação permitirá trabalhar o conceito de chave estrangeira.

### 15. Melhorar a documentação das funções

Acrescente docstrings explicando o objetivo das funções.

Por exemplo:

    def db_userRead(id):
        """
        Consulta um usuario pelo identificador.
        Retorna o registro encontrado ou None.
        """

Os comentários devem ajudar outro desenvolvedor a compreender as decisões adotadas no código.

### 16. Atualizar o README

O arquivo README ainda apresenta principalmente as orientações gerais da Situação de Aprendizagem.

Acrescente informações específicas do Portal Hospitalar:

- Objetivo do sistema.
- Tecnologias utilizadas.
- Dependências.
- Procedimento de instalação.
- Inicialização do banco.
- Comando de execução.
- Funcionalidades disponíveis.
- Limitações conhecidas.

Utilize exclusivamente informações fictícias de pacientes.

O projeto possui finalidade educacional e não deve ser utilizado para armazenar informações clínicas reais.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Executar o projeto sem banco existente | A tabela de usuários é criada |
| Cadastrar um usuário fictício | O registro aparece no banco |
| Realizar login com credenciais válidas | O dashboard é apresentado |
| Informar senha incorreta | O acesso é rejeitado |
| Consultar usuário inexistente | O sistema apresenta mensagem adequada |
| Alterar o nome de usuário | O registro é atualizado |
| Excluir uma conta de teste | A conta deixa de existir |
| Reiniciar a aplicação | Os registros permanecem disponíveis |
| Acessar o dashboard sem autenticação | O acesso é impedido |
| Alterar o identificador na URL | O usuário não acessa informações de outra conta |
| Encerrar a sessão | O dashboard deixa de estar acessível |

## Prioridades para a recuperação e entrega final

- [ ] Implementar a criação automática da tabela `users`.
- [ ] Implementar a operação INSERT.
- [ ] Implementar a operação UPDATE.
- [ ] Implementar a operação DELETE.
- [ ] Proteger as senhas utilizando hash.
- [ ] Implementar o controle de sessão.
- [ ] Tratar consultas sem resultados.
- [ ] Documentar as funções de banco de dados.
- [ ] Atualizar o README.
- [ ] Executar e demonstrar as quatro operações CRUD.
- [ ] Publicar as correções no GitHub.

## Mensagem final

Ewaldo, você conseguiu corrigir parte importante dos problemas identificados na avaliação anterior, principalmente a ausência de verificação das credenciais e a apresentação de informações dinâmicas no dashboard.

A utilização do SQLite demonstra que você iniciou a integração entre o Python e o banco de dados.

Entretanto, nesta atividade, o objetivo não era somente consultar informações para realizar o login. Era necessário desenvolver operações de cadastro, consulta, atualização e exclusão de registros.

Sua implementação ainda contempla apenas uma dessas quatro operações.

Para recuperar esta avaliação, não recomendo ampliar agora as funcionalidades relacionadas a exames, medicamentos e consultas médicas.

Concentre-se na tabela de usuários e faça com que todas as operações CRUD funcionem corretamente.

Depois disso, integre as funcionalidades à interface que você já desenvolveu.

Você possui uma estrutura inicial que pode ser reaproveitada. O próximo passo é concluir as operações fundamentais, melhorar a segurança e demonstrar que o sistema pode ser executado em outro computador.
