# 🏪 Vitrine API

**Backend de Exposição de Produtos para Pequenos Negócios**

- **Versão:** 0.1.0
- **Data:** 2026
- **Status:** Desenvolvimento inicial
- **Tecnologia:** Backend (Python | FastAPI) — Frontend em repositório separado (futuro)

---

> Dê visibilidade ao seu negócio sem complicação: pequenas empresas, mercados e autônomos cadastram sua loja e seus produtos, e os clientes encontram, consultam disponibilidade e entram em contato diretamente — sem taxa, sem checkout, sem burocracia.

---

## 🔄 Versionamento

- **Git** — Controle de versão
- **GitFlow** — Workflow de branches (`main`, `develop`, `feature/`, `hotfix/`, `release/`)
- **Conventional Commits** — Padronização de mensagens de commit

### Branches

- `main` — Código em produção
- `develop` — Branch de desenvolvimento
- `feature/*` — Novas funcionalidades
- `hotfix/*` — Correções urgentes em produção
- `release/*` — Preparação para nova versão

### Conventional Commits

- `feat:` — Nova funcionalidade
- `fix:` — Correção de bug
- `docs:` — Documentação
- `style:` — Formatação de código
- `refactor:` — Refatoração sem mudança de comportamento
- `test:` — Adição ou ajuste de testes
- `chore:` — Tarefas gerais de manutenção
- `perf:` — Melhoria de performance

---

## 🎯 Sobre o Projeto

**Vitrine API** é o backend responsável por dar acessibilidade digital a pequenas empresas, mercados e negócios próprios que não têm estrutura para montar uma loja online completa. Cada negócio cria seu perfil na plataforma e cadastra seus produtos, com estoque simplificado indicando disponibilidade — funcionando como uma **vitrine digital**, não como um e-commerce.

O cliente final navega pelo catálogo, encontra o negócio e o produto que procura, consulta se está disponível, e entra em contato diretamente com o negócio (telefone/WhatsApp/e-mail) para negociar — **não há carrinho, checkout ou pagamento dentro da plataforma**.

Este repositório concentra apenas o **backend**: regras de negócio, autenticação, multi-tenancy (isolamento entre negócios) e exposição da API REST. Um eventual frontend/app que consumirá esta API será desenvolvido em repositório separado.

> O projeto é multi-tenant: cada negócio cadastrado gerencia exclusivamente seu próprio catálogo de produtos e estoque, sem acesso aos dados de outros negócios.

---

## 🏗️ Arquitetura

- **Backend** (Python + FastAPI) — Regras de negócio, autenticação e isolamento multi-tenant
- **Banco de Dados** (PostgreSQL) — Persistência das entidades
- **Frontend** (futuro, repositório separado) — Consumirá a API via REST

### Domínios da API

A comunicação com o backend é feita exclusivamente via API REST, em formato JSON, com autenticação via cookie httpOnly. A API é documentada automaticamente via Swagger/OpenAPI, gerado pelo FastAPI.

- **Accounts** — Cadastro, login e gerenciamento de conta do dono do negócio
- **Business** — Perfil do negócio (loja/mercado): dados de identificação, contato e suporte
- **Products** — Cadastro e exposição de produtos, vinculados ao negócio
- **Categories** — Taxonomia global de categorias de produtos, compartilhada entre negócios
- **Stock** — Controle simplificado de disponibilidade por produto

### Organização por Feature + Camadas

Cada domínio é um módulo autocontido (package by feature), e internamente segue **Onion Architecture** — ver seção de Padrões abaixo. Essa combinação evita que o projeto fique acoplado entre negócios/domínios diferentes, mantendo cada módulo isolado e substituível, com o núcleo de regras de negócio isolado de banco de dados e framework.

---

## 🛠️ Stack e Tecnologia

### Backend

- [Python 3.12](https://www.python.org/) — Linguagem principal
- [FastAPI](https://fastapi.tiangolo.com/) — Framework web para APIs REST
- [SQLAlchemy](https://www.sqlalchemy.org/) — ORM
- [Alembic](https://alembic.sqlalchemy.org/) — Migrations
- [Pydantic](https://docs.pydantic.dev/) — Validação de dados e serialização
- [PostgreSQL](https://www.postgresql.org/) — Banco de dados relacional

### Ferramentas

- [uv](https://docs.astral.sh/uv/) — Gerenciador de pacotes e ambientes

---

## 📐 Padrões e Boas Práticas

### Onion Architecture

Camadas concêntricas — a regra de ouro é que **nenhuma camada conhece uma camada mais externa que ela**. As dependências sempre apontam para dentro, em direção ao Domain Model.

```
Domain Model         →  Entidades e Value Objects puros, sem dependências externas
Domain Services       →  Regras de negócio que envolvem múltiplas entidades do mesmo domínio,
                          operando apenas sobre entidades já carregadas em memória
                          (ex: "produto só fica visível se o negócio dono estiver ativo")
Application Services  →  Casos de uso (use_cases.py) e DTOs — buscam dados via repositório
                          e orquestram os Domain Services
Infrastructure / API   →  Mesmo anel externo: models SQLAlchemy, repositórios concretos,
                          endpoints FastAPI, schemas Pydantic
```

**Regra de dependência (a parte que importa de verdade — não é a pasta, é o import):**

- `domain/entities.py` — **não importa nada** de nenhuma outra camada
- `domain/services.py` — importa apenas `domain/entities.py`. **Nunca importa `domain/repositories.py`** nem toca em banco — recebe as entidades já carregadas como parâmetro, aplica a regra, devolve o resultado
- `domain/repositories.py` — define apenas as interfaces (contratos), sem implementação
- `application/use_cases.py` — importa `domain/` inteiro (entidades, services e as interfaces de repositório). É aqui que a busca de dados acontece: o use case chama o repositório (via interface), pega a entidade, chama o Domain Service, e devolve o resultado
- `infrastructure/repository.py` — implementa a interface definida em `domain/repositories.py`. Importa SQLAlchemy, nunca é importado por `domain/` ou `application/`
- `api/routes.py` — importa `application/use_cases.py`, nunca fala direto com `infrastructure/`

Fluxo correto de uma operação:
```
api/routes.py → application/use_cases.py → domain/repositories.py (interface)
                                          → domain/services.py (regra pura, sem I/O)
                        ↑ implementado por infrastructure/repository.py, injetado no Composition Root
```

**Composition Root:** a Onion pressupõe um ponto único que decide qual implementação concreta
(`infrastructure/repository.py`) é injetada em qual interface (`domain/repositories.py`) — sem isso,
a inversão de dependência vira só teoria. Esse papel fica em `core/container.py`, montado uma vez
na inicialização da aplicação (`main.py`), em vez de espalhado nos `dependencies.py` de cada módulo.

### Princípios SOLID

- **S** — *Single Responsibility:* Cada módulo tem uma única responsabilidade (ex: `stock_service.py`, na camada de Domain Services, cuida apenas da lógica de disponibilidade)
- **O** — *Open/Closed:* Novos tipos de negócio/produto podem ser adicionados sem modificar o Domain Model de `products`
- **L** — *Liskov Substitution:* Implementações de repositórios (Infrastructure) podem ser substituídas sem afetar os Application Services
- **I** — *Interface Segregation:* Schemas Pydantic específicos por operação (criação, leitura, atualização)
- **D** — *Dependency Inversion:* Application Services dependem de abstrações definidas no Domain (`domain/repositories.py`), nunca de implementações concretas da Infrastructure

### Segurança

- **Autenticação via cookie httpOnly** — access token (30min) + refresh token (7 dias), não acessíveis via JavaScript no cliente
- **Isolamento multi-tenant** — cada negócio acessa e gerencia exclusivamente seus próprios produtos e estoque; validado em toda operação de escrita
- **Validação de dados** — sanitização de inputs com Pydantic
- **Variáveis de ambiente** — secrets nunca expostos no repositório
- **HTTPS** — toda comunicação com o backend é criptografada
- **Logs** — dados sensíveis não são registrados

---

## 🚀 Roadmap de Desenvolvimento

- **Fase 1 — MVP** — Autenticação, cadastro de negócio, produtos e categorias
- **Fase 2 — Estoque** — Controle simplificado de disponibilidade
- **Fase 3 — Descoberta** — Busca e filtros no catálogo público (por categoria, negócio, localização)
- **Fase 4 — Expansão** — Início do desenvolvimento do frontend/app (repositório separado)

---

## 🔄 Fluxo de Uso

```
1. Dono do negócio cria sua conta
2. Dono do negócio cria o perfil da sua loja/mercado (Business)
3. Dono do negócio cadastra produtos, vinculados ao seu negócio
4. Produto fica visível no catálogo público, com status de disponibilidade
5. Cliente navega pelo catálogo, encontra o negócio e o produto
6. Cliente consulta os dados de contato/suporte do negócio e negocia diretamente
```

> Um negócio pode ter múltiplos produtos. Um produto pertence a um único negócio.

---

## 🔐 Autenticação

O acesso de gerenciamento (cadastro/edição de negócio, produtos e estoque) é restrito a donos de negócio cadastrados. O registro exige:

- Nome completo
- E-mail
- Senha

O login é realizado através de **e-mail + senha**, retornando **access token (30 min)** e **refresh token (7 dias)** entregues via **cookie httpOnly**. A navegação e consulta do catálogo público **não exige autenticação**.

---

## 👥 Permissões

Atualmente o projeto opera com os seguintes perfis de acesso:

**Visitante (não autenticado)**
- Navega pelo catálogo público
- Consulta produtos, negócios e disponibilidade de estoque

**Dono de Negócio**
- Cria e gerencia o perfil do próprio negócio
- Cadastra, edita e remove seus próprios produtos
- Atualiza o estoque dos seus próprios produtos
- Não acessa nem gerencia dados de outros negócios

> Um perfil administrativo da plataforma (para moderação de conteúdo, gestão de categorias globais, etc.) pode ser adicionado em versões futuras, caso necessário.

---

## 📋 Funcionalidades

### Funcionalidades Principais

- Criação de conta (dono do negócio)
- Criação e edição do perfil do negócio
- Cadastro de produtos vinculados ao negócio
- Listagem pública de negócios e produtos, com filtros
- Consulta de disponibilidade/estoque
- Atualização de estoque
- Exposição de dados de contato/suporte do negócio

### 📋 Casos de Uso

A seguir, os principais casos de uso da aplicação, modelados segundo os princípios de Alistair Cockburn. Cada caso de uso descreve uma interação entre um ator e o sistema para alcançar um objetivo específico.

#### UC01: Criar Conta

- **Escopo:** Sistema Vitrine API
- **Nível:** Objetivo do usuário
- **Ator Primário:** Visitante
- **Interessados e Interesses:**
  - Visitante: Deseja criar uma conta para cadastrar seu negócio na plataforma.
  - Sistema: Deve validar dados e armazenar o novo usuário.
- **Pré-condições:** Nenhuma.
- **Cenário de Sucesso Principal:**
  1. Visitante fornece nome, e-mail e senha.
  2. Sistema valida que o e-mail não está em uso.
  3. Sistema cria a conta.
  4. Sistema confirma o cadastro.
- **Extensões:**
  - 2a. E-mail já existe: Sistema informa erro.
- **Requisitos Especiais:** Senha deve atender critérios mínimos de segurança.
- **Frequência:** Baixa (uma vez por dono de negócio).

#### UC02: Fazer Login

- **Escopo:** Sistema Vitrine API
- **Nível:** Subfunção
- **Ator Primário:** Dono de Negócio
- **Interessados e Interesses:**
  - Usuário: Deseja acessar o sistema para gerenciar seu negócio.
  - Sistema: Deve autenticar e fornecer tokens de acesso.
- **Pré-condições:** Usuário registrado e ativo.
- **Cenário de Sucesso Principal:**
  1. Usuário fornece e-mail e senha.
  2. Sistema valida as credenciais.
  3. Sistema gera access token e refresh token.
  4. Sistema retorna os tokens via cookie httpOnly.
- **Extensões:**
  - 2a. Credenciais inválidas: Sistema informa erro.
- **Requisitos Especiais:** Access token expira em 30 min; refresh token em 7 dias.
- **Frequência:** Alta.

#### UC03: Criar Perfil do Negócio

- **Escopo:** Sistema Vitrine API
- **Nível:** Objetivo do usuário
- **Ator Primário:** Dono de Negócio
- **Interessados e Interesses:**
  - Usuário: Deseja expor seu negócio na plataforma.
  - Sistema: Deve validar e armazenar o perfil, vinculado ao usuário autenticado.
- **Pré-condições:** Usuário autenticado.
- **Cenário de Sucesso Principal:**
  1. Usuário fornece nome do negócio, descrição, contato (telefone/WhatsApp/e-mail) e endereço.
  2. Sistema valida os dados.
  3. Sistema cria o perfil do negócio vinculado ao usuário.
  4. Sistema confirma a criação.
- **Extensões:**
  - 2a. Dados inválidos/incompletos: Sistema informa erro.
- **Requisitos Especiais:** Um usuário possui no máximo um negócio (1:1) nesta fase.
- **Frequência:** Baixa.

#### UC04: Cadastrar Produto

- **Escopo:** Sistema Vitrine API
- **Nível:** Objetivo do usuário
- **Ator Primário:** Dono de Negócio
- **Interessados e Interesses:**
  - Usuário: Deseja expor um produto no catálogo do seu negócio.
  - Sistema: Deve validar e vincular o produto exclusivamente ao negócio do usuário autenticado.
- **Pré-condições:** Usuário autenticado; perfil de negócio criado.
- **Cenário de Sucesso Principal:**
  1. Usuário fornece nome, descrição, preço, categoria e imagem do produto.
  2. Sistema valida os dados.
  3. Sistema cria o produto vinculado ao negócio do usuário.
  4. Sistema confirma a criação.
- **Extensões:**
  - 2a. Dados inválidos: Sistema informa erro.
  - 2b. Categoria inexistente: Sistema informa erro.
- **Requisitos Especiais:** Nenhum.
- **Frequência:** Alta.

#### UC05: Listar Negócios e Produtos (Catálogo Público)

- **Escopo:** Sistema Vitrine API
- **Nível:** Objetivo do usuário
- **Ator Primário:** Visitante
- **Interessados e Interesses:**
  - Visitante: Deseja encontrar negócios e produtos de seu interesse.
  - Sistema: Deve retornar catálogo público com filtros.
- **Pré-condições:** Nenhuma.
- **Cenário de Sucesso Principal:**
  1. Visitante solicita a listagem de produtos (com filtros opcionais: categoria, negócio, busca por nome, faixa de preço).
  2. Sistema retorna os produtos correspondentes, com dados do negócio.
- **Extensões:** Nenhuma.
- **Requisitos Especiais:** Paginação.
- **Frequência:** Alta.

#### UC06: Consultar Perfil de um Negócio

- **Escopo:** Sistema Vitrine API
- **Nível:** Objetivo do usuário
- **Ator Primário:** Visitante
- **Interessados e Interesses:**
  - Visitante: Deseja ver detalhes e contato de um negócio específico.
  - Sistema: Deve retornar o perfil público do negócio e seus produtos.
- **Pré-condições:** Negócio cadastrado.
- **Cenário de Sucesso Principal:**
  1. Visitante solicita o perfil de um negócio.
  2. Sistema retorna dados públicos (nome, descrição, contato/suporte, endereço) e seus produtos.
- **Extensões:**
  - 2a. Negócio não encontrado: Sistema informa erro.
- **Requisitos Especiais:** Nenhum.
- **Frequência:** Alta.

#### UC07: Atualizar Estoque

- **Escopo:** Sistema Vitrine API
- **Nível:** Objetivo do usuário
- **Ator Primário:** Dono de Negócio
- **Interessados e Interesses:**
  - Usuário: Deseja manter a disponibilidade do produto atualizada.
  - Sistema: Deve validar posse do produto e atualizar a quantidade.
- **Pré-condições:** Usuário autenticado; produto pertence ao seu negócio.
- **Cenário de Sucesso Principal:**
  1. Usuário informa a nova quantidade disponível do produto.
  2. Sistema valida que o produto pertence ao negócio do usuário.
  3. Sistema atualiza o estoque.
  4. Sistema confirma a atualização.
- **Extensões:**
  - 2a. Produto não pertence ao usuário: Sistema informa erro.
- **Requisitos Especiais:** Nenhum.
- **Frequência:** Média.

#### UC08: Editar ou Remover Produto

- **Escopo:** Sistema Vitrine API
- **Nível:** Objetivo do usuário
- **Ator Primário:** Dono de Negócio
- **Interessados e Interesses:**
  - Usuário: Deseja manter seu catálogo atualizado.
  - Sistema: Deve validar posse do produto antes de alterar ou remover.
- **Pré-condições:** Usuário autenticado; produto pertence ao seu negócio.
- **Cenário de Sucesso Principal:**
  1. Usuário solicita edição ou remoção de um produto.
  2. Sistema valida que o produto pertence ao negócio do usuário.
  3. Sistema aplica a alteração/remoção.
  4. Sistema confirma a operação.
- **Extensões:**
  - 2a. Produto não pertence ao usuário: Sistema informa erro.
- **Requisitos Especiais:** Nenhum.
- **Frequência:** Média.

### ✅ Planejadas para o MVP

- [ ] Cadastro de usuário (dono de negócio)
- [ ] Login por e-mail e senha (cookie httpOnly)
- [ ] Criação e edição de perfil de negócio
- [ ] Cadastro, edição e remoção de produtos
- [ ] Categorias globais de produtos
- [ ] Controle simplificado de estoque
- [ ] Catálogo público com filtros e paginação
- [ ] Consulta de perfil público do negócio

### 📝 Próximas Versões

- [ ] Perfil administrativo da plataforma (moderação, gestão de categorias)
- [ ] Busca por localização/proximidade
- [ ] Avaliações/reputação dos negócios
- [ ] Múltiplos negócios por usuário
- [ ] Frontend/app consumindo a API

---

## 📁 Estrutura de pastas

```
├── app
│   ├── accounts
│   │   ├── admin.py
│   │   ├── api
│   │   │   ├── auth.py
│   │   │   ├── dependencies.py
│   │   │   ├── schemas.py
│   │   │   └── routes.py
│   │   ├── application
│   │   │   ├── dto.py
│   │   │   └── use_cases.py
│   │   ├── domain
│   │   │   ├── entities.py
│   │   │   ├── repositories.py
│   │   │   └── services.py
│   │   ├── infrastructure
│   │   │   ├── models.py
│   │   │   ├── repository.py
│   │   │   └── services.py
│   │   └── __init__.py
│   ├── business
│   │   ├── api
│   │   │   ├── dependencies.py
│   │   │   ├── schemas.py
│   │   │   └── routes.py
│   │   ├── application
│   │   │   ├── dto.py
│   │   │   └── use_cases.py
│   │   ├── domain
│   │   │   ├── entities.py
│   │   │   ├── repositories.py
│   │   │   └── services.py
│   │   ├── infrastructure
│   │   │   ├── models.py
│   │   │   ├── repository.py
│   │   │   └── services.py
│   │   └── __init__.py
│   ├── products                        
│   │   ├── domain
│   │   │   ├── entities.py             
│   │   │   ├── services.py         
│   │   │   └── repositories.py        
│   │   ├── application
│   │   │   ├── dto.py
│   │   │   └── use_cases.py           
│   │   ├── infrastructure
│   │   │   ├── models.py               
│   │   │   └── repository.py       
│   │   ├── api
│   │   │   ├── dependencies.py
│   │   │   ├── schemas.py
│   │   │   └── routes.py              
│   │   └── __init__.py
│   ├── categories
│   │   ├── api
│   │   │   ├── schemas.py
│   │   │   └── routes.py
│   │   ├── application
│   │   │   └── use_cases.py
│   │   ├── domain
│   │   │   ├── entities.py
│   │   │   └── repositories.py
│   │   ├── infrastructure
│   │   │   ├── models.py
│   │   │   └── repository.py
│   │   └── __init__.py
│   ├── stock
│   │   ├── api
│   │   │   ├── dependencies.py
│   │   │   ├── schemas.py
│   │   │   └── routes.py
│   │   ├── application
│   │   │   ├── dto.py
│   │   │   └── use_cases.py
│   │   ├── domain
│   │   │   ├── entities.py
│   │   │   ├── repositories.py
│   │   │   └── services.py
│   │   ├── infrastructure
│   │   │   ├── models.py
│   │   │   ├── repository.py
│   │   │   └── services.py
│   │   └── __init__.py
│   └── core
│       ├── config.py
│       ├── container.py           
│       ├── security.py
│       ├── exceptions.py
│       └── permissions.py
├── db
│   ├── session.py
│   └── base.py
├── tests
│   ├── accounts
│   ├── business
│   ├── products
│   └── stock
├── main.py
├── alembic.ini
├── pyproject.toml
├── README.md
└── uv.lock
```

> O frontend/app que consumirá esta API será desenvolvido em um repositório próprio, ainda não iniciado.

---

## ✅ Pré-requisitos

- [Python 3.12+](https://www.python.org/downloads/)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) instalado
- [PostgreSQL](https://www.postgresql.org/download/) rodando localmente ou via Docker

---

## 🚀 Instalação

```bash
# Clone o repositório
git clone <url-do-repositorio>
cd vitrine-api

# Instale as dependências com uv
uv sync

# Copie o arquivo de variáveis de ambiente
cp .env.example .env

# Aplique as migrações
uv run alembic upgrade head

# Suba o servidor de desenvolvimento
uv run uvicorn main:app --reload
```

---

## ⚙️ Variáveis de Ambiente

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=postgresql://user:password@localhost:5432/vitrine_db
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

---

## 📡 Documentação da API

A documentação interativa (Swagger/OpenAPI), gerada automaticamente pelo FastAPI, fica disponível em:

```
http://localhost:8000/api/docs
```

---

## 📄 Licença

Este projeto está sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 📞 Contato

- **Autor** — Arthur França Silva
- **E-mail** — arthurfranca.dev@gmail.com
- **GitHub** — [@Thurzinfs](https://github.com/Thurzinfs)

---

<div align="center">
  Desenvolvido com ❤️ por <a href="https://github.com/Thurzinfs">Arthur França Silva</a>
</div>