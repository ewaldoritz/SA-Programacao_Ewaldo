
# Devolutiva – Atividade 04 | Produto Final

**Aluno:** Ewaldo da Silva Ritzmann Neto  
**Projeto:** Hospital Portal – Portal do Paciente  
**Colega responsável pela avaliação em dupla:** Henrique Gabriel Martins

## Evolução do projeto

Ewaldo, nesta etapa final, foi possível identificar avanços importantes na organização do repositório, na elaboração da documentação e na preparação dos testes automatizados do Portal do Paciente.

A revisão realizada pelo Henrique foi bastante detalhada, identificando problemas relacionados à segurança, à autenticação, à persistência dos dados e à implementação das operações CRUD.

A versão atual apresenta novos templates, arquivos SQL, dados fictícios de pacientes e uma estrutura de testes que contempla diferentes situações de utilização do sistema.

Entretanto, existe uma inconsistência importante entre esses arquivos e o código principal publicado no repositório.

## Pontos positivos

- Organização dos arquivos em diretórios específicos.
- Elaboração dos scripts de criação do banco e das operações CRUD.
- Criação de templates para cadastro, login, dashboard e gerenciamento da conta.
- Utilização de consultas SQL parametrizadas.
- Elaboração de uma documentação detalhada.
- Criação do arquivo requirements.txt.
- Preparação de 29 casos de testes automatizados.
- Utilização do unittest e do cliente de testes do Flask.
- Preocupação com a utilização de dados fictícios no contexto hospitalar.
- Registro da avaliação técnica realizada em dupla.

## Pontos que precisam ser aprimorados

### Integração entre os componentes

O principal problema desta entrega está na incompatibilidade entre o arquivo app.py e os demais componentes do projeto.

Os templates HTML foram preparados para uma aplicação que possui cadastro, gerenciamento de contas, autenticação por sessão e proteção CSRF.

Entretanto, essas funcionalidades não estão implementadas no código Python atualmente publicado.

É necessário verificar se a versão correta do app.py foi enviada ao GitHub.

### Banco de dados

A função db_initialize() cria uma tabela com os campos id, name e password.

Porém, as consultas realizadas pela aplicação utilizam os campos userID, username e password.

Essa divergência compromete o funcionamento das operações realizadas no banco.

Além disso, a função responsável pela inicialização não está sendo chamada antes da execução do servidor Flask.

É necessário padronizar a estrutura utilizada pelo Python com aquela definida no arquivo estrutura.sql.

### Testes unitários

A elaboração dos 29 casos de teste representa uma iniciativa interessante e demonstra preocupação com a qualidade do software.

Entretanto, os testes fazem referência a funções que não existem no código principal publicado.

Um exemplo é a função inicializar_banco(), utilizada durante a preparação dos testes.

Antes da entrega final, é necessário garantir que os testes sejam compatíveis com o código desenvolvido, executá-los e registrar os resultados obtidos.

A existência de um arquivo de testes, por si só, não comprova que o aplicativo foi validado.

### Segurança e autenticação

Considerando que o projeto simula um portal hospitalar, a proteção das informações deve receber atenção especial.

O código atual ainda realiza a comparação direta das senhas e utiliza o identificador do usuário informado pela URL para acessar o dashboard.

É necessário implementar:

- Armazenamento de senhas com hash.
- Controle de autenticação por sessões.
- Proteção das rotas que exigem login.
- Encerramento adequado da sessão.
- Validação dos dados recebidos.
- Proteção CSRF nos formulários.

O projeto deve continuar utilizando exclusivamente informações fictícias.

### Documentação

O README apresenta uma estrutura detalhada e descreve funcionalidades interessantes.

Entretanto, algumas funcionalidades documentadas não correspondem ao código principal disponível no repositório.

A documentação deve representar fielmente aquilo que foi desenvolvido e validado.

## Avaliação em dupla

A revisão realizada pelo Henrique apresentou contribuições importantes para o projeto, identificando problemas concretos e sugerindo soluções tecnicamente adequadas.

Parte dessas sugestões pode ser observada na organização dos arquivos, nos novos templates e na elaboração dos testes automatizados.

Contudo, é necessário garantir que todas essas alterações sejam integradas ao código principal e que a aplicação funcione como um produto único.

## Considerações finais

O Portal do Paciente apresenta uma proposta interessante e possui diversos elementos necessários para a construção de uma aplicação web funcional.

O principal problema encontrado nesta entrega não está na ausência de planejamento ou documentação, mas na incompatibilidade entre os arquivos publicados.

Recomenda-se revisar a versão do código principal, integrar corretamente os componentes, executar todos os testes e verificar o funcionamento da aplicação a partir de uma nova cópia do repositório.

Essa validação é fundamental para garantir que outra pessoa consiga utilizar o sistema nas mesmas condições em que ele foi desenvolvido.
