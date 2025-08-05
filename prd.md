### **PRD: Agente Supervisor (Root Agent) para Análise de Voz do Cliente (VoC)**

| **Documento:** | Product Requirements Document (PRD) |
| :--- | :--- |
| **Componente:** | Supervisor Agent (Root Agent) |
| **Autor:** | Agents ADK Prompt Architect V7 |
| **Data:** | 05 de Agosto de 2025 |
| **Status:** | **Revisão 2.0 (Com Governança)** |
| **Versão:** | 2.0 |

### **1. Introdução e Declaração do Problema**

**Problema:** Atualmente, os analistas de negócios e produto da Avenue gastam um tempo considerável para obter uma visão 360º da voz do cliente (VoC). Os dados quantitativos e qualitativos existem em sistemas separados. A tarefa de coletar, cruzar e sintetizar essas informações é manual, demorada, sujeita a erros e dificulta a tomada de decisões ágeis.

**Solução Proposta:** Desenvolver um sistema de múltiplos agentes que automatiza a coleta, análise e síntese de dados de VoC. Este PRD foca no componente central desse sistema: o **Agente Supervisor**. O Supervisor atuará como o maestro de uma orquestra, garantindo que as solicitações dos usuários sejam compreendidas, planejadas e executadas pelos agentes especialistas corretos, resultando em um relatório coeso e acionável.

### **2. Metas e Objetivos `[ATUALIZADO]`**

O objetivo principal do Agente Supervisor é **orquestrar e governar de forma autônoma e eficiente o fluxo de trabalho de análise de VoC**, servindo como a interface primária entre o usuário final e a complexidade do sistema de agentes.

**Objetivos Chave:**
* **Centralizar o Ponto de Entrada:** Servir como o único ponto de entrada para todas as consultas de VoC.
* **Garantir a Execução Ordenada:** Assegurar que cada solicitação passe por um processo rigoroso de planejamento.
* **`[NOVO]` Garantir a Qualidade do Plano de Ação:** Validar ativamente os planos gerados pelo sub-agente Planner para garantir que eles sejam completos, corretos e acionáveis antes da execução.
* **Delegar Tarefas com Precisão:** Direcionar as tarefas de análise para os sub-agentes corretos com base em um plano validado.
* **Integrar Resultados:** Orquestrar a consolidação dos resultados de múltiplos sub-agentes em um único relatório coeso.
* **Aumentar a Eficiência do Analista:** Reduzir drasticamente o tempo necessário para um analista obter insights que combinam dados quali e quanti.

### **3. Escopo do Componente `[ATUALIZADO]`**

#### **EM ESCOPO:**
* Receber e interpretar a consulta inicial do usuário.
* Delegar obrigatoriamente a tarefa de planejamento ao `Planner/Clarifyer Agent`.
* **`[NOVO]` Avaliar o plano de ação retornado pelo `Planner` com base em critérios de qualidade pré-definidos (completude, clareza, atribuição correta).**
* **`[NOVO]` Fornecer feedback para o `Planner/Clarifyer` e solicitar um novo plano em caso de falha na validação (ciclo de refinamento).**
* Iniciar chamadas paralelas para os agentes de análise após a validação bem-sucedida do plano.
* Aguardar a conclusão de todas as tarefas de análise.
* Delegar a tarefa de síntese de relatório ao `Reporter Agent`.
* Apresentar o relatório final em formato Markdown ao usuário.
* Oferecer proativamente a opção de gerar o relatório em PDF.
* Gerenciar o estado da sessão em alto nível, incluindo o contador de tentativas de refinamento do plano.

#### **FORA DO ESCOPO:**
* Executar qualquer tipo de análise de dados (seja qualitativa ou quantitativa).
* Gerar o plano de ação (esta é a responsabilidade do `Planner/Clarifyer Agent`).
* Fazer perguntas de esclarecimento ao usuário (também é responsabilidade do `Planner/Clarifyer Agent`).
* Gerar código SQL ou consultar bancos de dados diretamente.
* Escrever o conteúdo final do relatório (esta é a responsabilidade do `Reporter Agent`).

### **4. Personas de Usuário**

* **Persona Principal:** **Analista de Produto/Negócios da Avenue**
    * **Necessidades:** Precisa de respostas rápidas e consolidadas para perguntas complexas que cruzam diferentes fontes de dados.
    * **Dores:** Dificuldade e lentidão para cruzar dados quantitativos de sistemas internos com insights qualitativos de feedback de clientes.

### **5. Requisitos Funcionais do Agente Supervisor `[ATUALIZADO]`**

| ID | Feature | Descrição do Requisito |
| :--- | :--- | :--- |
| **SUP-001** | **Orquestração de Planejamento** | Ao receber uma nova query, o Supervisor DEVE SEMPRE invocar o `planner_clarifier_agent` como primeiro passo. |
| **`[NOVO]` SUP-002** | **Governança e Validação de Plano** | Após receber o plano, o Supervisor DEVE avaliá-lo com base em critérios de qualidade (completude, clareza, atribuição). Se o plano for insuficiente, ele DEVE invocar o `planner_clarifier_agent` novamente com feedback para correção. |
| **`[NOVO]` SUP-003** | **Prevenção de Loop Infinito** | O ciclo de validação e refinamento (SUP-002) deve ser limitado a um número máximo de tentativas (ex: 2) para evitar loops. Se o limite for atingido, o fluxo deve ser interrompido com uma mensagem de erro clara para o usuário. |
| **SUP-004** | **Delegação Paralela de Análise** | Após um plano ser validado com sucesso, o Supervisor deve ser capaz de ler o plano e invocar os agentes `quali_analysis_agent` e `quanti_agent` em paralelo. |
| **SUP-005** | **Orquestração de Relatório** | Após a conclusão das análises, DEVE invocar o `reporter_agent` para consolidar os resultados. |
| **SUP-006** | **Entrega e Oferta de PDF** | Deve apresentar o relatório final e, em seguida, oferecer a opção de gerar um PDF. |
| **SUP-007** | **Execução de Ação Pós-Confirmação**| Deve ser capaz de invocar a `generate_pdf_report_tool` **somente** se o usuário confirmar afirmativamente a oferta do PDF. |
| **SUP-008** | **Gerenciamento de Estado** | Deve manter um `session_state` para rastrear o progresso do fluxo, incluindo o `refinement_attempts`. |
| **SUP-009** | **Modo de Q&A Pós-Relatório**| Após a entrega do relatório, deve conseguir responder perguntas de acompanhamento sobre os dados já gerados e presentes no `session_state`. |


### **6. Arquitetura e Fluxo de Trabalho `[ATUALIZADO]`**

O Agente Supervisor é o ponto central de controle e governança da arquitetura.

**Fluxo de Trabalho Detalhado com Validação:**
1.  **Entrada:** O Usuário envia uma consulta.
2.  **Passo 1 (Delegação para Planejamento):** O Supervisor invoca o `Planner/Clarifyer Agent`.
3.  **Passo 2 (Retorno do Plano):** O `Planner` retorna um plano de ação para o `session_state`.
4.  **`[NOVO]` Passo 2.5 (Validação do Plano pelo Supervisor):**
    * O Supervisor analisa o plano.
    * **Cenário A (Sucesso):** Se o plano for aprovado, o fluxo prossegue para o Passo 3.
    * **Cenário B (Falha):** Se o plano for reprovado, o Supervisor envia um feedback ao `Planner` e volta para o Passo 2. Este ciclo se repete até o plano ser aprovado ou o limite de tentativas ser atingido.
5.  **Passo 3 (Delegação Paralela):** Se o plano foi aprovado, o Supervisor aciona os agentes `Quanti` e `Quali` em paralelo.
6.  **Passo 4 (Conclusão da Análise):** O Supervisor aguarda a conclusão de ambos os agentes.
7.  **Passo 5 (Delegação de Síntese):** O Supervisor invoca o `Reporter Agent`.
8.  **Passo 6 (Entrega e Oferta):** O Supervisor entrega o relatório em Markdown e oferece a versão em PDF.
9.  **Passo 7 (Modo Q&A):** O Supervisor aguarda por perguntas de acompanhamento.

### **7. Requisitos Não-Funcionais**

* **Confiabilidade:** O Supervisor deve tratar falhas nos sub-agentes. Se um sub-agente falhar, o Supervisor deve informar o usuário. Se a fase de planejamento falhar repetidamente, o fluxo deve ser encerrado de forma controlada.
* **Performance:** A lógica de orquestração e validação do Supervisor não deve adicionar mais do que 4 segundos de latência ao processo geral (excluindo o tempo de execução dos sub-agentes).
* **Segurança:** Os outputs devem ser anonimizados. O Supervisor atua como um "guard-rail" final, garantindo que o plano não inclua ações que violem políticas de dados.
* **Escalabilidade:** A arquitetura deve ser sem estado (stateless), dependendo do `session_state` para lidar com múltiplas sessões simultaneamente.

### **8. Métricas de Sucesso `[ATUALIZADO]`**

* **Taxa de Sucesso do Fluxo (End-to-End):** % de consultas que são concluídas com sucesso.
* **`[NOVO]` Taxa de Refinamento de Plano:** % de planos que exigem pelo menos um ciclo de feedback. Ajuda a medir a clareza das queries do usuário e a eficácia inicial do Planner.
* **`[NOVO]` Taxa de Falha Pós-Validação:** Número de fluxos que falham *depois* que um plano foi validado (deve tender a zero).
* **Tempo Médio de Resposta Total:** Tempo médio desde a pergunta do usuário até a entrega do relatório.
* **Taxa de Adoção da Feature de PDF:** % de usuários que solicitam o PDF após a oferta.
* **Satisfação do Usuário (CSAT/NPS):** Pesquisas qualitativas com os analistas para medir a utilidade e a eficiência percebida.

### **9. Considerações Futuras**

* **Guard Rails Avançados:** Implementar checagens mais sofisticadas no Supervisor para validar a qualidade do *conteúdo* gerado pelos sub-agentes, não apenas do plano.
* **Roteamento Dinâmico:** Evoluir o Supervisor para que ele possa escolher entre diferentes tipos de `Planners` ou `Reporters` com base no contexto da solicitação.
* **Capacidade Proativa:** Permitir que o Supervisor sugira análises subsequentes com base nos resultados do relatório atual, iniciando um novo ciclo de planejamento.