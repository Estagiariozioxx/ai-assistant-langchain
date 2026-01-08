# Assistente IA com LangChain e OpenAI

Assistente de IA inteligente que utiliza **LangChain** e **OpenAI** para responder perguntas do usuário, decidindo automaticamente quando usar ferramentas (calculadora e previsão do tempo) ou responder diretamente.

## 🌐 Aplicação em Produção

**Teste a aplicação online:** [https://prodaiassisten-production.up.railway.app/](https://prodaiassisten-production.up.railway.app/)

> ⚠️ **Nota:** A aplicação estará disponível até esgotarem os créditos da chave da OpenAI.

## 🎯 Funcionalidades

- **Chat inteligente**: Responde perguntas gerais de forma natural
- **Calculadora**: Resolve expressões matemáticas automaticamente
- **Previsão do tempo**: Consulta o clima de qualquer cidade
- **Decisão automática**: O agente decide quando usar ferramentas baseado no contexto

## 🏗️ Arquitetura do Projeto

### Estrutura de Pastas

```
assistente-ia-langchain/
├── backend/
│   ├── app/
│   │   ├── ai/                          # Módulo principal de IA
│   │   │   ├── models/                  # Configuração de LLMs
│   │   │   │   └── llm.py              # get_llm() - configura ChatOpenAI
│   │   │   ├── agents/                  # Agentes
│   │   │   │   └── chat_agent.py       # get_agent() - cria Agent
│   │   │   ├── prompts/                 # Prompts do sistema
│   │   │   │   └── system_prompts.py    # get_system_prompt() - instruções
│   │   │   ├── tools/                   # Tools do agente
│   │   │   │   ├── calculator.py        # Tool de cálculos matemáticos
│   │   │   │   └── weather.py           # Tool de previsão do tempo
│   │   │   ├── handlers/                # Callbacks e observabilidade
│   │   │   │   └── tool_usage_callback.py  # Logs de uso de tools
│   │   │   └── utils/                   # Utilitários
│   │   │       └── message_converter.py # to_lc_messages() - conversão
│   │   ├── controllers/                 # Controllers 
│   │   │   └── chat_controller.py      # ChatController.handle_chat()
│   │   ├── routes/                      # Rotas HTTP
│   │   │   └── chat.py                  # POST /chat
│   │   ├── services/                    # Serviços 
│   │   │   └── chat_service.py          # run_chat() - chama o agente
│   │   ├── core/                        # Configuração
│   │   │   └── config.py                 # Settings (OpenAI, CORS)
│   │   ├── schemas.py                   # Schemas Pydantic
│   │   └── main.py                      # FastAPI app
│   ├── requirements.txt
│   └── Dockerfile.dev / Dockerfile.prod
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx                 # Página principal
│   │   │   ├── layout.tsx
│   │   │   └── globals.css
│   │   └── components/
│   │       └── Chat.tsx                 # Componente de chat
│   └── Dockerfile.dev / Dockerfile.prod
│
├── docker-compose.yml                   # Desenvolvimento
├── docker-compose.dev.yml
├── docker-compose.prod.yml
└── .env                                  # Variáveis de ambiente
```

### Hierarquia de Dependências

```
HTTP Request
    ↓
routes/chat.py (POST /chat)
    ↓
controllers/chat_controller.py
    ↓
services/chat_service.py (orquestração)
    ↓
├── ai/models/llm.py (obtém LLM)
├── ai/agents/chat_agent.py (cria agente)
│   ├── ai/prompts/system_prompts.py (obtém prompt)
│   └── ai/tools/* (usa tools quando necessário)
└── ai/handlers/tool_usage_callback.py (logs)
    ↓
Resposta retornada
```

## 🔄 Fluxo de Execução Completo

### Exemplo 1: Mensagem Simples (sem tools)

**Usuário envia:** `"Olá"`

1. **Frontend** (`Chat.tsx`):
   - Usuário digita "Olá" e clica em enviar
   - Faz `POST /chat` com `{"messages": [{"role": "user", "content": "Olá"}]}`

2. **Backend - Route** (`routes/chat.py`):
   - Recebe requisição em `POST /chat`
   - Chama `ChatController.handle_chat()`

3. **Backend - Controller** (`controllers/chat_controller.py`):
   - Chama `run_chat()` do serviço

4. **Backend - Service** (`services/chat_service.py`):
   - Converte mensagens para formato LangChain
   - Obtém LLM: `get_llm(temperature=0.3)`
   - Cria agente: `get_agent(llm, callbacks)`
   - Executa: `agent.ainvoke({"input": "Olá", "chat_history": []})`

5. **Backend - Agent** (`ai/agents/chat_agent.py`):
   - Agente recebe prompt do sistema (com instruções)
   - LLM analisa: "Olá" é um cumprimento simples
   - **Decisão**: Não precisa de tools
   - Responde diretamente: "Olá! Como posso ajudar você hoje?"

6. **Resposta**:
   - Service retorna a resposta
   - Controller retorna como `StreamingResponse`
   - Frontend exibe: "Olá! Como posso ajudar você hoje?"

### Exemplo 2: Cálculo Matemático (com tool)

**Usuário envia:** `"Quanto é (12 + 3) * 2?"`

1. **Frontend → Backend** (mesmo fluxo até o agente)

2. **Backend - Agent**:
   - LLM analisa: "Quanto é (12 + 3) * 2?" contém expressão matemática
   - **Decisão**: Precisa usar a tool `calculator`
   - Chama: `calculator("(12 + 3) * 2")`

3. **Backend - Tool Calculator** (`ai/tools/calculator.py`):
   - Recebe expressão: `"(12 + 3) * 2"`
   - Calcula: `15 * 2 = 30`
   - Retorna: `"30"`

4. **Backend - Agent**:
   - Recebe resultado da tool: `"30"`
   - Formata resposta: "O resultado é 30."

5. **Resposta**:
   - Frontend exibe: "O resultado é 30."

### Exemplo 3: Previsão do Tempo (com tool)

**Usuário envia:** `"Como está o tempo em São Paulo?"`

1. **Frontend → Backend** (mesmo fluxo)

2. **Backend - Agent**:
   - LLM analisa: pergunta sobre tempo/clima
   - **Decisão**: Precisa usar a tool `weather_open_meteo`
   - Chama: `weather_open_meteo("São Paulo")`

3. **Backend - Tool Weather** (`ai/tools/weather.py`):
   - Faz geocoding: busca coordenadas de "São Paulo" via Open-Meteo
   - Obtém clima atual: temperatura, vento, condições
   - Retorna: `"Clima agora em São Paulo, SP BR: 25°C, vento 15 km/h, weathercode=1"`

4. **Backend - Agent**:
   - Recebe resultado da tool
   - Formata resposta amigável: "O clima em São Paulo está..."

5. **Resposta**:
   - Frontend exibe a previsão do tempo

## 🚀 Como Executar

### Pré-requisitos

- Docker e Docker Compose instalados
- Conta OpenAI com API Key

### 1. Obter API Key da OpenAI

1. Acesse [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Faça login e crie uma nova API Key
3. Copie a chave gerada

### 2. Configurar Variáveis de Ambiente

Crie o arquivo `backend/.env`:

```env
# OpenAI API Configuration
OPENAI_API_KEY=sua_chave_api_aqui

# OpenAI Model (padrão: gpt-4o-mini)
OPENAI_MODEL=gpt-4o-mini

# CORS Origins
CORS_ORIGINS=http://localhost:3000
```

### 3. Executar com Docker Compose

**Desenvolvimento:**
```bash
docker compose up --build
```

**Produção:**
```bash
docker compose -f docker-compose.prod.yml up --build -d
```

### 4. Acessar a Aplicação

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Health Check**: http://localhost:8000/health

## 🧠 Lógica de Implementação

### Tecnologias Utilizadas

1. **Python**: Linguagem de programação do backend
   - **FastAPI**: Framework web moderno e rápido para APIs
   - **Uvicorn**: Servidor ASGI para executar a aplicação

2. **Next.js**: Framework React para o frontend
   - **React 19**: Biblioteca para construção de interfaces
   - **TypeScript**: Tipagem estática para JavaScript
   - **Tailwind CSS**: Framework CSS utilitário

3. **LangChain**: Framework para construir aplicações com LLMs
   - `create_tool_calling_agent`: Cria agente que usa tool-calling nativo
   - `AgentExecutor`: Executa o agente com controle de iterações
   - Tool-calling permite que o modelo decida quando usar ferramentas

4. **OpenAI API**: Modelo de linguagem
   - `ChatOpenAI`: Wrapper LangChain para OpenAI
   - Tool-calling nativo: O modelo decide automaticamente quando chamar tools
   - Suporta `gpt-3.5-turbo`, `gpt-4o-mini`, `gpt-4o`

5. **Tools (Ferramentas)**:
   - **Calculator**: Calculadora segura usando AST (Abstract Syntax Tree)
   - **Weather**: Previsão do tempo via Open-Meteo (API pública, sem key)

### Como Funciona a Decisão de Usar Tools

O agente usa **tool-calling nativo do OpenAI**, que funciona assim:

1. **Prompt do Sistema** (`ai/prompts/system_prompts.py`):
   - Instrui o modelo sobre quando usar ferramentas
   - Exemplos claros: cumprimentos → sem tools, cálculos → calculator, clima → weather

2. **Tool-Calling Nativo**:
   - O modelo OpenAI tem capacidade nativa de decidir quando chamar tools

3. **Processo de Decisão**:
   ```
   Usuário: "Quanto é 2+2?"
   ↓
   LLM analisa o prompt + histórico + tools disponíveis
   ↓
   LLM decide: "Preciso usar calculator"
   ↓
   Chama calculator("2+2")
   ↓
   Recebe resultado: "4"
   ↓
   LLM formata resposta final: "O resultado é 4."
   ```

### Por Que Tool-Calling em Vez de ReAct?

- **Mais rápido**: Menos iterações necessárias
- **Mais eficiente**: Menos tokens consumidos
- **Mais natural**: O modelo decide diretamente
- **Suportado nativamente**: OpenAI tem suporte built-in

### Tools Implementadas

#### 1. Calculator (`ai/tools/calculator.py`)

**Quando é usada:**
- Expressões matemáticas
- Operações: `+`, `-`, `*`, `/`, `//`, `%`, `**`
- Funções: `sqrt`, `sin`, `cos`, `tan`, `log`, etc.
- Constantes: `pi`, `e`

**Como funciona:**
- Valida apenas operações permitidas
- Previne execução de código malicioso

**Exemplo:**
```python
calculator("(12 + 3) * 2")  # Retorna: "30"
calculator("sqrt(16)")      # Retorna: "4.0"
```

#### 2. Weather (`ai/tools/weather.py`)

**Quando é usada:**
- Perguntas sobre tempo/clima/previsão
- Menção a cidades

**Como funciona:**
1. Geocoding: Converte nome da cidade em coordenadas (Open-Meteo)
2. Forecast: Obtém clima atual (temperatura, vento, condições)
3. Retorna informação formatada

**Exemplo:**
```python
weather_open_meteo("São Paulo")  
# Retorna: "Clima agora em São Paulo, SP BR: 25°C, vento 15 km/h"
```

## 📋 Endpoints da API

### `POST /chat`

Endpoint principal para chat.

**Request:**
```json
{
  "messages": [
    {"role": "user", "content": "Quanto é 2+2?"}
  ]
}
```

**Response:**
```
text/plain; charset=utf-8

O resultado é 4.
```

## 🛠️ Desenvolvimento

### Estrutura de Camadas

- **Routes**: Definem endpoints HTTP
- **Controllers**: Orquestram requisições HTTP
- **Services**: Lógica de negócio
- **AI Module**: Componentes relacionados à IA
  - **Models**: Configuração de LLMs
  - **Agents**: Criação e execução de agentes
  - **Prompts**: Templates e instruções
  - **Tools**: Ferramentas disponíveis
  - **Handlers**: Callbacks para logs
  - **Utils**: Utilitários 

### Adicionar Nova Tool

1. Crie arquivo em `backend/app/ai/tools/nova_tool.py`:
```python
from langchain.tools import tool

@tool("nova_tool")
def nova_tool(parametro: str) -> str:
    """Descrição da tool."""
    # Implementação
    return resultado
```

2. Adicione em `backend/app/ai/agents/chat_agent.py`:
```python
from app.ai.tools import calculator, weather_open_meteo, nova_tool

_TOOLS = [calculator, weather_open_meteo, nova_tool]
```

3. Atualize o prompt em `ai/prompts/system_prompts.py` se necessário

## 📝 Licença

MIT

---

**Desenvolvido por Leonardo Lopes**
