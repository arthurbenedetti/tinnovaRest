TinnovaRest 🚗💨

API para gerenciamento de veículos desenvolvida com FastAPI, utilizando Keycloak (OIDC), MongoDB e Redis.
📌 Decisões Técnicas e Notas de Projeto

    Variáveis de Ambiente: Por questões de segurança, as chaves reais não estão no código. Se você é um colaborador, as variáveis de ambiente necessárias estão armazenadas na UI do GitHub em Settings > Secrets and variables > Actions (dentro de Repository secrets). Use o arquivo .env.example como base para configurar seu ambiente local.

    Persistência (infra_data): O diretório ./infra_data é utilizado para mapear os volumes do Docker. Isso garante que as configurações do Keycloak (Realms, Clients) e os dados do MongoDB/Redis sejam mantidos entre reinicializações dos containers, evitando a necessidade de reconfigurar o IAM toda vez que subir o ambiente.

    Filtro de Ano: A busca por ano foi implementada como valor exato e não como um range (intervalo). Essa abordagem foi escolhida por não ser um requisito explícito e para evitar a necessidade de refatorar a suíte de testes existente, mantendo a estabilidade do fluxo atual.

🛠️ Stack

    Python 3.13 + uv

    FastAPI

    Keycloak

    MongoDB & Redis

🚀 Como Rodar
1. Preparação
Bash

git clone https://github.com/arthurbenedetti/tinnovaRest.git
cd tinnovaRest
cp .env.example .env

2. Infraestrutura
Bash

docker compose up -d

Os dados em ./infra_data serão carregados automaticamente.
3. Execução
Bash

uv sync
uv run uvicorn app.main:app --reload

🧪 Testes

Para rodar a suíte completa de testes (Unitários, Integração e E2E):
Bash

uv run pytest

🔗 Repositório

https://github.com/arthurbenedetti/tinnovaRest.git