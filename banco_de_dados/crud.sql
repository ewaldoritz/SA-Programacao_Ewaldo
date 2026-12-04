-- Operações CRUD sobre a tabela users (as mesmas que o app.py executa,
-- sempre com parâmetros "?" para evitar SQL injection).

-- CREATE: cadastrar usuário (a senha já vai como hash)
INSERT INTO users (username, password) VALUES (?, ?);

-- READ: buscar para o login
SELECT userID, username, password FROM users WHERE username = ?;

-- READ: buscar para o dashboard e para a tela "Minha conta"
SELECT userID, username FROM users WHERE userID = ?;

-- UPDATE: alterar o nome de usuário (nome repetido viola o UNIQUE)
UPDATE users SET username = ? WHERE userID = ?;

-- DELETE: excluir a conta
DELETE FROM users WHERE userID = ?;
