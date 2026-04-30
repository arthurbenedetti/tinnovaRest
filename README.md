TinnovaRest 🚗💨

API robusta para gerenciamento de veículos desenvolvida com FastAPI, utilizando Keycloak (OIDC) para segurança, MongoDB como persistência e Redis para cache de taxas de câmbio.
📌 Notas de Desenvolvimento (Leia antes de testar)

    Persistência e infra_data: Em um cenário real de produção, a pasta infra_data jamais seria versionada. Ela foi mantida neste repositório exclusivamente por questões de facilidade para o usuário testar esta aplicação, que é uma prova técnica. Isso garante que, ao subir o Docker, o Keycloak já venha configurado com o Realm, Client e usuários, poupando o trabalho de configuração manual.

    Variáveis de Ambiente: Os segredos e chaves de configuração estão armazenados no GitHub em Settings > Secrets and variables > Actions (Repository secrets). Para rodar localmente, utilize o arquivo .env.example.

    Filtro de Ano: A busca por ano foi implementada por valor exato (ex: year=2023). Optei por não implementar range (intervalo) por não ser um requisito mandatório e para manter a integridade da suíte de testes já construída, evitando refatorações desnecessárias que não agregariam ao escopo solicitado.

🛠️ Stack Tecnológica

    Linguagem: Python 3.13

    Gerenciador de Pacotes: uv

    Banco de Dados: MongoDB

    Cache/Rate Limit: Redis

    Auth: Keycloak (OIDC)

🚀 Como Executar
1. Setup inicial

git clone https://github.com/arthurbenedetti/tinnovaRest.git cd tinnovaRest cp .env.example .env
2. Subir Infraestrutura (Docker)

3. pegue as variáveis de ambiente em ENV_VARS no "Secrets and Variables" -> "Actions" -> "Variables" no github, (de novo deixei elas nas variables e não nos secrets por facilitar copiar as mesmas).

docker compose up -d (Aguarde alguns segundos para o Keycloak e o Mongo inicializarem completamente os dados contivos em infra_data).
4. Rodar a API


5. uv sync uv run uvicorn main:app --reload Acesse http://127.0.0.1:8000/api/docs para a documentação Swagger.
🔑 Credenciais de Acesso (Ambiente de Prova)

Para facilitar a avaliação, o ambiente já vem pré-configurado:

    Keycloak Admin Console (http://localhost:8080):

        Usuário: adminPermanent

        Senha: adminPermanent

        (Obviamente, eu nunca exporia credenciais de admin em um README de produção, isto é apenas para agilizar o seu teste).

    Usuários da API (Realm: tinnova):

        Administrador: admin-user / senha: admin-password (Permissões de Escrita/Leitura).

        Comum: normal-user / senha: normal-password (Apenas Leitura).

📡 Como gerar o Token no Insomnia

Para testar os endpoints protegidos, configure a aba Auth no Insomnia conforme os passos abaixo:

    Selecione OAuth 2.0.

    Grant Type: Password Credentials.

    Access Token URL: http://localhost:8080/realms/tinnova/protocol/openid-connect/token

    Auth url: http://localhost:8080/realms/tinnova/protocol/openid-connect/auth

    Client ID: tinnova

    Redirect url: http://127.0.0.1:3000

    Client Secret: EmbwsVltgufCkUp9wx9FoLl7nu7hYJOJ

    Username/Password: Use admin-user ou normal-user.

    Clique em "Fetch Tokens".

![Configuração do Insomnia](./assets/print-insomnia.png)

🧪 Testes

A aplicação conta com testes unitários, de integração e E2E. Para executá-los:

uv run pytest

Repositório Oficial: https://github.com/arthurbenedetti/tinnovaRest.git