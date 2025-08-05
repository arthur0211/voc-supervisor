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

"""Gerenciador de workflow inteligente para execução condicional."""

import logging
from typing import Dict, Any, List, Tuple
from enum import Enum
from google.adk.tools import ToolContext

from config import AGENT_MAPPING
from tools.state_utils import get_session_state, update_session_state

logger = logging.getLogger(__name__)

class ExecutionMode(Enum):
    """Modos de execução baseados na análise do plano."""
    QUANTITATIVE_ONLY = "quantitative_only"
    QUALITATIVE_ONLY = "qualitative_only"
    BOTH_PARALLEL = "both_parallel"
    PLANNING_ONLY = "planning_only"

async def analyze_plan_requirements(tool_context: ToolContext) -> str:
    """Analisa o plano validado e determina quais agentes devem ser executados."""
    try:
        print("\n🧠 analyze_plan_requirements: determinando execução")
        logger.info("Analisando requisitos do plano para execução condicional")
        
        session_state = get_session_state(tool_context)
        plan = session_state.get("plan")
        user_query = session_state.get("user_query", "")
        
        if not plan:
            error_msg = "ERRO: Plano não encontrado para análise de requisitos."
            logger.error(error_msg)
            return error_msg
        
        # Determinar modo de execução
        execution_mode, reasoning = _determine_execution_mode(plan, user_query)
        
        # Atualizar session_state com decisão
        session_state["execution_mode"] = execution_mode.value
        session_state["execution_reasoning"] = reasoning
        session_state["current_step"] = "requirements_analyzed"
        update_session_state(tool_context, session_state)
        
        logger.info(f"Modo de execução determinado: {execution_mode.value}")
        logger.info(f"Reasoning: {reasoning}")
        
        return f"EXECUTION_MODE: {execution_mode.value} | REASONING: {reasoning}"
        
    except Exception as e:
        error_msg = f"ERRO na análise de requisitos: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg

async def execute_conditional_workflow(tool_context: ToolContext) -> str:
    """Executa o workflow baseado no modo determinado pela análise."""
    try:
        print("\n⚡ execute_conditional_workflow: executando baseado no modo")
        logger.info("Iniciando execução condicional do workflow")
        
        session_state = get_session_state(tool_context)
        execution_mode = session_state.get("execution_mode")
        plan = session_state.get("plan", {})
        
        if not execution_mode:
            return "ERRO: Modo de execução não determinado."
        
        mode_enum = ExecutionMode(execution_mode)
        
        if mode_enum == ExecutionMode.PLANNING_ONLY:
            return await _handle_planning_only(plan, tool_context)
        elif mode_enum == ExecutionMode.QUANTITATIVE_ONLY:
            return await _handle_quantitative_only(plan, tool_context)
        elif mode_enum == ExecutionMode.QUALITATIVE_ONLY:
            return await _handle_qualitative_only(plan, tool_context)
        elif mode_enum == ExecutionMode.BOTH_PARALLEL:
            return await _handle_both_parallel(plan, tool_context)
        else:
            return f"ERRO: Modo de execução desconhecido: {execution_mode}"
            
    except Exception as e:
        error_msg = f"ERRO na execução condicional: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg

# =============================================================================
# FUNÇÕES PRIVADAS DE ANÁLISE E EXECUÇÃO
# =============================================================================

def _determine_execution_mode(plan: Dict[str, Any], user_query: str) -> Tuple[ExecutionMode, str]:
    """Determina o modo de execução baseado no plano e query do usuário."""
    
    steps = plan.get("steps", [])
    
    # Contar tipos de tarefas no plano
    quanti_tasks = [s for s in steps if s.get("type") == "quantitative" or s.get("agent") == "quanti_agent"]
    quali_tasks = [s for s in steps if s.get("type") == "qualitative" or s.get("agent") == "quali_analysis_agent"]
    
    # Analisar query do usuário para contexto adicional
    query_lower = user_query.lower()
    
    # Indicadores de query teórica/planejamento
    planning_indicators = [
        "como fazer", "como faríamos", "como analisar", "estratégia", "abordagem",
        "metodologia", "processo", "passos", "planejamento", "como proceder"
    ]
    
    # Indicadores quantitativos
    quanti_indicators = [
        "quantos", "quanto", "número", "count", "soma", "total", "média", "kpi",
        "métrica", "percentual", "taxa", "volume", "casos", "tickets", "valor"
    ]
    
    # Indicadores qualitativos
    quali_indicators = [
        "sentimento", "opinião", "feedback", "comentário", "tema", "tópico",
        "classificação", "categoria", "satisfação", "experiência", "percepção"
    ]
    
    # Lógica de decisão
    has_planning_query = any(indicator in query_lower for indicator in planning_indicators)
    has_quanti_query = any(indicator in query_lower for indicator in quanti_indicators)
    has_quali_query = any(indicator in query_lower for indicator in quali_indicators)
    
    # Decisão baseada em prioridade
    if has_planning_query and not quanti_tasks and not quali_tasks:
        return ExecutionMode.PLANNING_ONLY, "Query teórica sem necessidade de análise de dados"
    
    if quanti_tasks and quali_tasks:
        return ExecutionMode.BOTH_PARALLEL, f"Plano requer análises quali ({len(quali_tasks)}) e quanti ({len(quanti_tasks)})"
    
    if quanti_tasks and not quali_tasks:
        return ExecutionMode.QUANTITATIVE_ONLY, f"Plano requer apenas análise quantitativa ({len(quanti_tasks)} tarefas)"
    
    if quali_tasks and not quanti_tasks:
        return ExecutionMode.QUALITATIVE_ONLY, f"Plano requer apenas análise qualitativa ({len(quali_tasks)} tarefas)"
    
    # Fallback baseado na query se plano não tem steps claros
    if has_quanti_query and has_quali_query:
        return ExecutionMode.BOTH_PARALLEL, "Query indica necessidade de análises quali e quanti"
    elif has_quanti_query:
        return ExecutionMode.QUANTITATIVE_ONLY, "Query indica apenas análise quantitativa"
    elif has_quali_query:
        return ExecutionMode.QUALITATIVE_ONLY, "Query indica apenas análise qualitativa"
    else:
        return ExecutionMode.PLANNING_ONLY, "Query não indica necessidade específica de análise"

async def _handle_planning_only(plan: Dict[str, Any], tool_context: ToolContext) -> str:
    """Manipula execução apenas de planejamento."""
    print("📋 Modo: PLANNING_ONLY - apresentando plano diretamente")
    
    session_state = get_session_state(tool_context)
    session_state["current_step"] = "planning_completed"
    session_state["requires_pdf_offer"] = False  # Não oferece PDF para planning
    update_session_state(tool_context, session_state)
    
    return "PLANNING_ONLY: Plano pronto para apresentação direta."

async def _handle_quantitative_only(plan: Dict[str, Any], tool_context: ToolContext) -> str:
    """Manipula execução apenas quantitativa."""
    print("📊 Modo: QUANTITATIVE_ONLY - executando análise quantitativa")
    
    from tools.analysis_tools import call_quanti_agent
    
    steps = plan.get("steps", [])
    quanti_tasks = [s for s in steps if s.get("type") == "quantitative" or s.get("agent") == "quanti_agent"]
    
    result = await call_quanti_agent(quanti_tasks, tool_context)
    
    session_state = get_session_state(tool_context)
    session_state["current_step"] = "quantitative_completed"
    session_state["requires_pdf_offer"] = True
    update_session_state(tool_context, session_state)
    
    return f"QUANTITATIVE_ONLY: {result}"

async def _handle_qualitative_only(plan: Dict[str, Any], tool_context: ToolContext) -> str:
    """Manipula execução apenas qualitativa."""
    print("💬 Modo: QUALITATIVE_ONLY - executando análise qualitativa")
    
    from tools.analysis_tools import call_quali_analysis
    
    steps = plan.get("steps", [])
    quali_tasks = [s for s in steps if s.get("type") == "qualitative" or s.get("agent") == "quali_analysis_agent"]
    
    result = await call_quali_analysis(quali_tasks, tool_context)
    
    session_state = get_session_state(tool_context)
    session_state["current_step"] = "qualitative_completed"
    session_state["requires_pdf_offer"] = True
    update_session_state(tool_context, session_state)
    
    return f"QUALITATIVE_ONLY: {result}"

async def _handle_both_parallel(plan: Dict[str, Any], tool_context: ToolContext) -> str:
    """Manipula execução paralela de ambas análises."""
    print("⚡ Modo: BOTH_PARALLEL - executando análises paralelas")
    
    from tools.analysis_tools import execute_parallel_analysis
    
    steps = plan.get("steps", [])
    result = await execute_parallel_analysis(steps, tool_context)
    
    session_state = get_session_state(tool_context)
    session_state["current_step"] = "both_completed"
    session_state["requires_pdf_offer"] = True
    update_session_state(tool_context, session_state)
    
    return f"BOTH_PARALLEL: {result}"