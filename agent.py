# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Root Agent (Supervisor) para Análise de VoC - Avenue

Este é o agente principal que orquestra todo o sistema de análise de Voice of Customer
da Avenue, implementando o workflow de 6 passos definido no PRD com governança rigorosa
e validação de planos.
"""

import logging
import warnings
import os
from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.genai import types

# Importações locais
from prompt import SUPERVISOR_PROMPT, GLOBAL_INSTRUCTION
from config import MODEL, TEMPERATURE, validate_config
from tools import (
    call_planner_clarifier,
    validate_plan, 
    analyze_plan_requirements,
    execute_conditional_workflow,
    call_quali_analysis,
    call_quanti_agent,
    call_reporter_agent,
    generate_pdf_report,
    initialize_session_state
)

# Suprimir warnings do pydantic conforme padrão ADK
warnings.filterwarnings("ignore", category=UserWarning, module=".*pydantic.*")

# Configurar logging
logger = logging.getLogger(__name__)

# Validar configuração na inicialização
if not validate_config():
    raise RuntimeError("Configuração inválida detectada. Verifique os logs.")

def setup_supervisor_callback(callback_context: CallbackContext) -> None:
    """Setup executado antes de cada invocação do Supervisor Agent."""
    try:
        logger.info("=== SUPERVISOR AGENT INVOCATION START ===")
        
        # Inicializar session_state se necessário
        session_state = initialize_session_state(callback_context)
        
        # Log do estado inicial para auditoria
        logger.info("Session ID: %s", getattr(callback_context, 'session_id', 'N/A'))
        logger.info("Current step: %s", session_state.get('current_step', 'initial'))
        logger.info("Refinement attempts: %d", session_state.get('refinement_attempts', 0))
        
        # Verificar integridade do estado
        from tools.state_utils import validate_session_state
        is_valid, issues = validate_session_state(callback_context)
        if not is_valid:
            logger.warning("Session state com problemas: %s", '; '.join(issues))
        
        logger.info("Supervisor callback setup completed successfully")
        
    except Exception as e:
        logger.error("Erro no setup do supervisor callback: %s", str(e), exc_info=True)
        # Não propagamos o erro para não interromper o fluxo
        # mas garantimos que o estado seja inicializado
        try:
            initialize_session_state(callback_context)
        except Exception as init_error:
            logger.critical("Falha crítica na inicialização do estado: %s", str(init_error))

def cleanup_supervisor_callback(callback_context: CallbackContext) -> None:
    """Callback executado após cada invocação do Supervisor Agent."""
    try:
        logger.info("=== SUPERVISOR AGENT INVOCATION END ===")
        
        # Log do estado final para auditoria
        from tools.state_utils import log_session_state_summary
        log_session_state_summary(callback_context)
        
        # Registrar métricas de performance
        session_state = callback_context.state.get("session_state", {})
        current_step = session_state.get("current_step", "unknown")
        errors = len(session_state.get("errors", []))
        warnings_count = len(session_state.get("warnings", []))
        
        logger.info("Final step: %s, Errors: %d, Warnings: %d", 
                   current_step, errors, warnings_count)
        
    except Exception as e:
        logger.error("Erro no cleanup do supervisor callback: %s", str(e))

# =============================================================================
# DEFINIÇÃO DO ROOT AGENT (SUPERVISOR)
# =============================================================================

root_agent = Agent(
    # Configurações básicas do modelo - usar variável de ambiente se disponível
    model=os.getenv("VOC_SUPERVISOR_MODEL", MODEL),
    name="voc_supervisor_agent",
    
    # Descrição para contexto e debugging
    description=(
        "Agente Supervisor para orquestrar análise de Voice of Customer (VoC) "
        "da Avenue através de múltiplos sub-agentes especializados. "
        "Implementa workflow de 6 passos com governança rigorosa e validação de planos."
    ),
    
    # Instruções globais e específicas separadas conforme padrão ADK
    global_instruction=GLOBAL_INSTRUCTION,
    instruction=SUPERVISOR_PROMPT,
    
    # Ferramentas disponíveis para o agente
    tools=[
        # Step 1 & 2: Planejamento e Validação
        call_planner_clarifier,
        validate_plan,
        
        # Step 3: Análise Inteligente de Requisitos e Execução Condicional
        analyze_plan_requirements,
        execute_conditional_workflow,
        
        # Análises Individuais (para casos específicos)
        call_quali_analysis,
        call_quanti_agent,
        
        # Step 4 & 5: Relatório e PDF
        call_reporter_agent,
        generate_pdf_report
    ],
    
    # TODO: Adicionar sub_agents quando estiverem implementados
    # sub_agents=[
    #     planner_clarifier_agent,
    #     quali_analysis_agent,
    #     quanti_agent,
    #     reporter_agent
    # ],
    
    # Callbacks para gerenciamento de estado e auditoria
    before_agent_callback=setup_supervisor_callback,
    after_agent_callback=cleanup_supervisor_callback,
    
    # Configurações de geração para consistência
    generate_content_config=types.GenerateContentConfig(
        temperature=TEMPERATURE,
        max_output_tokens=4000,  # Permitir respostas longas para relatórios
        candidate_count=1,       # Uma única resposta para consistência
    )
)

# =============================================================================
# FUNCIONALIDADES AUXILIARES E DEBUGGING
# =============================================================================

def get_agent_info():
    """Retorna informações sobre o Supervisor Agent para debugging."""
    return {
        "name": root_agent.name,
        "model": root_agent.model,
        "description": root_agent.description,
        "tools_count": len(root_agent.tools),
        "tool_names": [tool.__name__ if hasattr(tool, '__name__') else str(tool) for tool in root_agent.tools],
        "has_callbacks": {
            "before_agent": root_agent.before_agent_callback is not None,
            "after_agent": root_agent.after_agent_callback is not None,
        },
        "config_valid": validate_config()
    }

def test_agent_setup():
    """Testa se o agente está configurado corretamente."""
    try:
        # Verificar configuração
        if not validate_config():
            logger.error("Configuração inválida")
            return False
        
        # Verificar agent
        if not root_agent:
            logger.error("Root agent não foi criado")
            return False
        
        # Verificar tools
        if not root_agent.tools:
            logger.error("Nenhuma ferramenta configurada")
            return False
        
        # Verificar prompt
        if not root_agent.instruction:
            logger.error("Instruction (prompt) não configurado")
            return False
        
        logger.info("Todos os testes do agent setup passaram")
        return True
        
    except Exception as e:
        logger.error("Erro no teste do agent setup: %s", str(e))
        return False

# Log de inicialização
logger.info("VoC Supervisor Agent inicializado - Model: %s, Tools: %d", 
           root_agent.model, len(root_agent.tools))

# Executar teste de setup em modo debug
from config import DEBUG_MODE
if DEBUG_MODE:
    setup_success = test_agent_setup()
    if setup_success:
        logger.info("Agent setup validado com sucesso")
        agent_info = get_agent_info()
        logger.debug("Agent info: %s", agent_info)
    else:
        logger.error("Problemas detectados no agent setup")

# =============================================================================
# PONTOS DE ENTRADA E INTERFACE PÚBLICA
# =============================================================================

# Exportar o agent principal
__all__ = ["root_agent", "get_agent_info", "test_agent_setup"]

# Alias para compatibilidade com diferentes convenções de naming
supervisor_agent = root_agent
voc_agent = root_agent