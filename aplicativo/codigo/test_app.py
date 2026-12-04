"""Testes automatizados do Portal do Paciente (unittest + test client do Flask).

Rodar (a partir de aplicativo/codigo):  python -m unittest -v
Usam um banco temporário: o database.db real não é tocado.
"""
import os
import re
import sqlite3
import tempfile
import unittest

# Precisa ser definido ANTES de importar o app.
_TMP = tempfile.TemporaryDirectory()
os.environ['DATABASE_PATH'] = os.path.join(_TMP.name, 'teste.db')

import app as portal  # noqa: E402


def token(html):
    """Extrai o token CSRF do HTML."""
    return re.search(r'name="_csrf" value="([0-9a-f]+)"', html).group(1)


class PortalTestCase(unittest.TestCase):
    def setUp(self):
        if portal.DB_PATH.exists():
            portal.DB_PATH.unlink()
        portal.inicializar_banco()
        self.c = portal.app.test_client()

    # -- helpers ---------------------------------------------------------
    def post(self, url, caminho_form, **dados):
        """POST com token CSRF obtido do GET de `caminho_form`."""
        html = self.c.get(caminho_form).get_data(as_text=True)
        dados['_csrf'] = token(html)
        return self.c.post(url, data=dados)

    def login(self, usuario, senha):
        return self.post('/login', '/login', username=usuario, password=senha)


class TestBanco(PortalTestCase):
    def test_tabela_criada_com_logins_de_teste(self):
        with sqlite3.connect(portal.DB_PATH) as conn:
            nomes = [r[0] for r in conn.execute('SELECT username FROM users ORDER BY userID')]
        self.assertEqual(nomes, ['maria', 'joao', 'ana'])

    def test_senha_salva_em_hash(self):
        self.assertTrue(portal.ler_login('maria')['password'].startswith(('scrypt:', 'pbkdf2:')))

    def test_banco_antigo_e_migrado(self):
        portal.DB_PATH.unlink()
        with sqlite3.connect(portal.DB_PATH) as conn:
            conn.execute('CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, password TEXT NOT NULL)')
            conn.execute("INSERT INTO users (name, password) VALUES ('velho', 'abc123')")
        portal.inicializar_banco()
        registro = portal.ler_login('velho')
        self.assertTrue(portal.verificar_credenciais(registro, 'abc123'))


class TestRotasEAutenticacao(PortalTestCase):
    def test_raiz_redireciona_para_login(self):
        r = self.c.get('/')
        self.assertEqual((r.status_code, r.location), (302, '/login'))

    def test_dashboard_sem_login_redireciona(self):
        r = self.c.get('/dashboard')
        self.assertEqual((r.status_code, r.location), (302, '/login'))

    def test_dashboard_nao_aceita_post(self):
        self.assertEqual(self.c.post('/dashboard').status_code, 400)  # barrado antes (CSRF)

    def test_userid_na_url_e_ignorado(self):
        self.login('maria', 'maria123')
        html = self.c.get('/dashboard?userid=2').get_data(as_text=True)
        self.assertIn('Maria Souza Oliveira', html)
        self.assertNotIn('João Pedro', html)

    def test_login_valido(self):
        r = self.login('maria', 'maria123')
        self.assertEqual((r.status_code, r.location), (302, '/dashboard'))

    def test_login_nome_sem_diferenciar_maiusculas(self):
        self.assertEqual(self.login('MARIA', 'maria123').status_code, 302)

    def test_senha_errada(self):
        r = self.login('maria', 'errada')
        self.assertEqual(r.status_code, 401)
        self.assertIn('Usuário ou senha inválidos.', r.get_data(as_text=True))

    def test_usuario_inexistente(self):
        self.assertEqual(self.login('fantasma', 'x12345').status_code, 401)

    def test_login_sem_csrf_e_recusado(self):
        r = self.c.post('/login', data={'username': 'maria', 'password': 'maria123'})
        self.assertEqual(r.status_code, 400)

    def test_logout_fecha_o_dashboard(self):
        self.login('maria', 'maria123')
        self.c.get('/logout')
        self.assertEqual(self.c.get('/dashboard').status_code, 302)

    def test_pagina_inexistente(self):
        self.assertEqual(self.c.get('/nada').status_code, 404)


class TestDashboardJSON(PortalTestCase):
    def test_dados_do_json_aparecem(self):
        self.login('maria', 'maria123')
        html = self.c.get('/dashboard').get_data(as_text=True)
        for esperado in ['Maria Souza Oliveira', 'O+', 'Dra. Helena Prado', 'Dipirona, Poeira',
                         '10/12/2026', 'Losartana', 'Colesterol total', 'tag warn', 'tag ok']:
            self.assertIn(esperado, html)

    def test_cada_login_ve_o_proprio_json(self):
        self.login('joao', 'joao123')
        html = self.c.get('/dashboard').get_data(as_text=True)
        self.assertIn('João Pedro Almeida', html)
        self.assertIn('Nenhuma registrada', html)         # alergias vazias
        self.assertNotIn('Maria Souza', html)

    def test_listas_vazias_mostram_aviso(self):
        self.login('ana', 'ana123')
        html = self.c.get('/dashboard').get_data(as_text=True)
        self.assertIn('Nenhum medicamento em uso.', html)

    def test_usuario_sem_json(self):
        self.post('/cadastro', '/cadastro', username='novo', password='senha123', confirm='senha123')
        self.login('novo', 'senha123')
        html = self.c.get('/dashboard').get_data(as_text=True)
        self.assertIn('Ainda não há dados clínicos', html)

    def test_json_invalido_nao_derruba_a_pagina(self):
        arquivo = portal.PACIENTES_DIR / 'paciente_3.json'
        original = arquivo.read_text(encoding='utf-8')
        try:
            arquivo.write_text('{ quebrado', encoding='utf-8')
            self.login('ana', 'ana123')
            r = self.c.get('/dashboard')
            self.assertEqual(r.status_code, 200)
            self.assertIn('Não foi possível ler os dados clínicos', r.get_data(as_text=True))
        finally:
            arquivo.write_text(original, encoding='utf-8')

    def test_html_do_json_e_escapado(self):
        arquivo = portal.PACIENTES_DIR / 'paciente_3.json'
        original = arquivo.read_text(encoding='utf-8')
        try:
            arquivo.write_text(original.replace('Ana Beatriz Costa', '<script>x</script>'), encoding='utf-8')
            self.login('ana', 'ana123')
            html = self.c.get('/dashboard').get_data(as_text=True)
            self.assertNotIn('<script>x</script>', html)
            self.assertIn('&lt;script&gt;', html)
        finally:
            arquivo.write_text(original, encoding='utf-8')

    def test_templates_sem_javascript_nem_data_fields(self):
        for pagina in portal.app.jinja_loader.list_templates():
            fonte = portal.app.jinja_loader.get_source(portal.app.jinja_env, pagina)[0]
            self.assertNotIn('<script', fonte, pagina)
            self.assertNotIn('data-field', fonte, pagina)


class TestCrud(PortalTestCase):
    def test_create_e_login_do_novo_usuario(self):
        r = self.post('/cadastro', '/cadastro', username='teste1', password='abcdef', confirm='abcdef')
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.login('teste1', 'abcdef').status_code, 302)

    def test_create_recusa_duplicado_senha_curta_e_confirmacao(self):
        casos = [('maria', 'abcdef', 'abcdef'),    # nome em uso
                 ('MARIA', 'abcdef', 'abcdef'),    # idem, ignorando maiúsculas
                 ('novo1', '123', '123'),          # senha curta
                 ('novo1', 'abcdef', 'outra1'),    # confirmação diferente
                 ('a b', 'abcdef', 'abcdef')]      # nome inválido
        for usuario, senha, conf in casos:
            r = self.post('/cadastro', '/cadastro', username=usuario, password=senha, confirm=conf)
            self.assertEqual(r.status_code, 400, usuario)

    def test_update_nome(self):
        self.login('maria', 'maria123')
        self.post('/conta/alterar', '/conta', username='maria.s')
        self.assertIsNone(portal.ler_login('maria'))
        self.assertIsNotNone(portal.ler_login('maria.s'))
        # o JSON continua ligado ao userID
        self.assertIn('Maria Souza Oliveira', self.c.get('/dashboard').get_data(as_text=True))

    def test_update_recusa_nome_repetido(self):
        self.login('maria', 'maria123')
        self.post('/conta/alterar', '/conta', username='joao')
        self.assertIsNotNone(portal.ler_login('maria'))
        self.assertEqual(portal.ler_login('joao')['userID'], 2)

    def test_delete_exige_senha_e_confirmacao(self):
        self.login('ana', 'ana123')
        self.post('/conta/excluir', '/conta', password='ana123')                    # sem checkbox
        self.post('/conta/excluir', '/conta', password='errada', confirmar='1')     # senha errada
        self.assertIsNotNone(portal.ler_login('ana'))

    def test_delete_remove_conta_e_encerra_sessao(self):
        self.login('ana', 'ana123')
        self.post('/conta/excluir', '/conta', password='ana123', confirmar='1')
        self.assertIsNone(portal.ler_login('ana'))
        self.assertEqual(self.c.get('/dashboard').status_code, 302)

    def test_delete_por_get_nao_existe(self):
        self.login('ana', 'ana123')
        self.assertEqual(self.c.get('/conta/excluir').status_code, 405)
        self.assertIsNotNone(portal.ler_login('ana'))

    def test_dados_persistem_apos_reiniciar(self):
        self.post('/cadastro', '/cadastro', username='fica', password='abcdef', confirm='abcdef')
        portal.inicializar_banco()   # equivale a reiniciar o app
        self.assertIsNotNone(portal.ler_login('fica'))
        self.assertIsNotNone(portal.ler_login('maria'))   # logins de teste continuam


if __name__ == '__main__':
    unittest.main()
