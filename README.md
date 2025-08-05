# VoC Supervisor Agent 🎯

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Google ADK](https://img.shields.io/badge/Google-ADK-4285F4.svg)](https://cloud.google.com/adk)
[![License](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)

**Advanced Voice of Customer Analysis Orchestrator for Avenue**

Um sistema de múltiplos agentes baseado no Google ADK que automatiza a coleta, análise e síntese de dados de Voice of Customer (VoC), fornecendo insights acionáveis através de orquestração inteligente de sub-agentes especializados.

## 🚀 Características Principais

- **🧠 Execução Condicional Inteligente**: Analisa a demanda e executa apenas os agentes necessários
- **🎭 Orquestração Inteligente**: Root Agent (Supervisor) que coordena múltiplos sub-agentes especializados  
- **✅ Governança Rigorosa**: Validação automática de planos antes da execução (4 critérios de qualidade)
- **⚡ Execução Otimizada**: Execução paralela quando necessário, individual quando adequado
- **📊 Relatórios Automatizados**: Geração de relatórios em Markdown e PDF
- **🔄 Refinamento Adaptativo**: Sistema de feedback para melhoria contínua de planos
- **🛡️ Segurança e Privacidade**: Anonimização automática de dados sensíveis

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────────┐
│                    ROOT AGENT (SUPERVISOR)                  │
│  • Orquestração de Workflow                                │
│  • Validação de Planos                                     │
│  • Governança e Qualidade                                  │
└─────────────────┬───────────────────────────────────────────┘
                  │
    ┌─────────────┼─────────────┐
    │             │             │
┌───▼───┐    ┌───▼───┐    ┌───▼───┐    ┌─────────┐
│PLANNER│    │ QUALI │    │QUANTI │    │REPORTER │
│AGENT  │    │AGENT  │    │AGENT  │    │ AGENT   │
└───────┘    └───────┘    └───────┘    └─────────┘
```

## 📋 Workflow Inteligente de 6 Passos

1. **🔄 Planning**: Geração de plano de ação detalhado
2. **✅ Validation**: Validação rigorosa baseada em 4 critérios
3. **🧠 Conditional Analysis**: Execução inteligente baseada na demanda:
   - **Quantitativo Only**: Para queries sobre números, KPIs, métricas
   - **Qualitativo Only**: Para análise de sentimento, temas, percepções
   - **Ambos Paralelo**: Para análises completas que requerem quali + quanti
   - **Planning Only**: Para queries teóricas de planejamento
4. **📝 Report Generation**: Consolidação de resultados (quando aplicável)
5. **📤 Delivery**: Apresentação em Markdown + oferta de PDF
6. **❓ Q&A Mode**: Suporte a perguntas de acompanhamento

## 🛠️ Tecnologias

- **[Google ADK](https://cloud.google.com/adk)**: Framework de agentes
- **[Gemini 2.5 Pro](https://ai.google.dev/)**: Modelo de linguagem
- **Python 3.8+**: Linguagem principal
- **Asyncio**: Execução paralela de tarefas
- **Pydantic**: Validação de dados

## 🚦 Instalação

### Pré-requisitos

```bash
pip install google-adk
pip install google-genai
```

### Configuração

1. Clone o repositório:
```bash
git clone https://github.com/arthur0211/voc-supervisor.git
cd voc-supervisor
```

2. Configure as variáveis de ambiente:
```bash
export VOC_SUPERVISOR_MODEL="gemini-2.5-pro"
export ENVIRONMENT="development"
```

3. Execute os testes:
```bash
python test_structure.py
```

## 💻 Uso Básico

```python
from agent import root_agent

# O root_agent está pronto para uso com o Google ADK
# Exemplo de integração com framework ADK:

# agent = root_agent
# result = await agent.run(user_query="Analise a satisfação dos clientes premium")
```

## 🧠 Execução Condicional Inteligente

O sistema analisa automaticamente a demanda do usuário e executa apenas os agentes necessários:

### Exemplos de Queries e Execução

| Query | Modo de Execução | Agentes Executados |
|-------|------------------|-------------------|
| "Quantos casos sobre depósito BRL tivemos?" | **Quantitativo Only** | Quanti Agent |
| "Qual o sentimento sobre o app?" | **Qualitativo Only** | Quali Agent |
| "Analise satisfação dos clientes premium" | **Ambos Paralelo** | Quali + Quanti |
| "Como fazer uma análise de churn?" | **Planning Only** | Apenas Planner |

### Benefícios da Execução Condicional

- **⚡ Performance**: Não executa análises desnecessárias
- **💰 Economia**: Reduz custos de processamento e APIs
- **🎯 Precisão**: Foca no que realmente foi solicitado
- **⏱️ Tempo**: Respostas mais rápidas para queries específicas

## 📁 Estrutura do Projeto

```
voc-supervisor/
├── agent.py                      # Root Agent principal
├── config.py                     # Configurações centralizadas
├── prompt.py                     # Prompts e instruções
├── tools/                        # Ferramentas especializadas
│   ├── planner_tools.py           # Planejamento e validação
│   ├── analysis_tools.py          # Análises paralelas
│   ├── workflow_manager.py        # Execução condicional inteligente
│   ├── report_tools.py            # Geração de relatórios
│   └── state_utils.py             # Gerenciamento de estado
├── test_structure.py             # Testes de validação
├── test_conditional_workflow.py  # Testes do workflow condicional
└── README.md                     # Este arquivo
```

## 🔧 Configuração Avançada

### Critérios de Validação de Planos

```python
PLAN_VALIDATION_CRITERIA = {
    "completeness": {"weight": 0.3},    # Completude da solicitação
    "attribution": {"weight": 0.25},    # Atribuição correta de tarefas
    "clarity": {"weight": 0.25},        # Clareza e acionabilidade
    "efficiency": {"weight": 0.2}       # Eficiência sem redundâncias
}
```

### Personalização de Mensagens

```python
MESSAGES = {
    "initial_acknowledgment": "Entendido. Analisando solicitação...",
    "plan_refinement": "Ajustando plano para melhor atender...",
    "pdf_offer": "Deseja receber este relatório em PDF?",
    # ... mais mensagens personalizáveis
}
```

## 🧪 Testes

Execute a suíte completa de testes:

```bash
# Testes de estrutura básica
python test_structure.py

# Testes do workflow condicional inteligente
python test_conditional_workflow.py
```

**Resultados esperados:**

### test_structure.py
```
✅ Config importado com sucesso
✅ Prompt importado com sucesso  
✅ Tools importadas com sucesso
✅ Agent principal importado com sucesso
✅ Configuração validada com sucesso
✅ Agent setup validado com sucesso
```

### test_conditional_workflow.py
```
=== TESTE DE DETECÇÃO DE MODO DE EXECUÇÃO ===
Teste 1: PASSOU (Quantitative Only)
Teste 2: PASSOU (Qualitative Only)
Teste 3: PASSOU (Both Parallel)
Teste 4: PASSOU (Planning Only)
=== RESULTADO GERAL: TODOS PASSARAM ===
```

## 📊 Métricas de Qualidade

- **Taxa de Sucesso End-to-End**: % de consultas concluídas com sucesso
- **Taxa de Refinement**: % de planos que requerem ajustes
- **Tempo de Resposta**: Latência média do workflow completo
- **Taxa de Adoção de PDF**: % de usuários que solicitam PDF

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📋 Requisitos do Sistema

- **Python**: 3.8 ou superior
- **Memory**: Mínimo 2GB RAM
- **Google ADK**: Versão mais recente
- **Permissões**: Acesso às APIs do Google Cloud

## 🛡️ Segurança

- **Anonimização**: Dados sensíveis são automaticamente anonimizados
- **Auditoria**: Logging completo de todas as operações
- **Validação**: Guard rails para prevenir vazamento de dados
- **Timeout**: Limites de tempo para evitar operações indefinidas

## 📝 Licença

Este projeto está licenciado sob a Apache License 2.0 - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🏢 Avenue

Desenvolvido para [Avenue](https://avenue.us) - Investimentos americanos para brasileiros.

**Avenue** é uma instituição financeira sediada nos EUA que serve clientes brasileiros, oferecendo acesso ao mercado americano de investimentos.

## 📞 Suporte

- **Issues**: [GitHub Issues](https://github.com/arthur0211/voc-supervisor/issues)
- **Documentação**: [Wiki do projeto](https://github.com/arthur0211/voc-supervisor/wiki)
- **Email**: Disponível via GitHub

---

<div align="center">

**Construído com ❤️ usando Google ADK**

[Documentação](https://github.com/arthur0211/voc-supervisor/wiki) • [Exemplos](https://github.com/arthur0211/voc-supervisor/tree/main/examples) • [Roadmap](https://github.com/arthur0211/voc-supervisor/projects)

</div>