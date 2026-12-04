-- Estrutura do banco de dados do Portal do Paciente (SQLite).
-- Executado automaticamente por inicializar_banco() em aplicativo/codigo/app.py.

CREATE TABLE IF NOT EXISTS users (
    userID   INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,  -- "Maria" e "maria" contam como o mesmo nome
    password TEXT NOT NULL                         -- hash (werkzeug), nunca a senha em texto
);
