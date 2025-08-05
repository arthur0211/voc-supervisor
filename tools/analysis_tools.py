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

"""Ferramentas para análises qualitativa e quantitativa."""

import logging
import asyncio
from typing import Dict, Any, List
from google.adk.tools import ToolContext
from google.adk.tools.agent_tool import AgentTool

from config import AGENT_TIMEOUT, VALID_TASK_TYPES
from tools.state_utils import get_session_state, update_session_state

logger = logging.getLogger(__name__)

async def call_quali_analysis(
    steps_from_plan: List[Dict[str, Any]],
    tool_context: ToolContext,
) -> str:
    """Executa análise qualitativa baseada nos passos do plano validado."""
    try:
        print("\n📊 call_quali_analysis: iniciando análise qualitativa")
        logger.info("Iniciando análise qualitativa")
        
        # Filtrar apenas tarefas qualitativas
        quali_tasks = [
            step for step in steps_from_plan 
            if step.get("type") == "qualitative" or step.get("agent") == "quali_analysis_agent"
        ]
        
        if not quali_tasks:
            warning_msg = "AVISO: Não há tarefas qualitativas no plano."
            logger.warning(warning_msg)
            update_session_state(tool_context, {"warnings": [warning_msg]})
            return warning_msg
        
        logger.info(f"Executando {len(quali_tasks)} tarefas qualitativas")
        
        # TODO: Substituir por importação real do sub-agente quando estiver disponível
        # from ..sub_agents.quali_analysis import quali_analysis_agent
        # agent_tool = AgentTool(agent=quali_analysis_agent)
        
        # Por enquanto, simulamos a resposta do agente (para desenvolvimento)
        logger.warning("Usando simulação do quali_analysis_agent")
        
        # Preparar argumentos para o sub-agente
        args = {
            "steps_from_plan": quali_tasks,
            "context": get_session_state(tool_context).get("user_query", "")
        }
        
        # TODO: Descomente quando sub-agente estiver disponível
        # result = await asyncio.wait_for(
        #     agent_tool.run_async(args=args, tool_context=tool_context),
        #     timeout=AGENT_TIMEOUT
        # )
        
        # Simulação temporária da resposta do agente
        simulated_result = await _simulate_quali_analysis(quali_tasks, tool_context)
        
        # Atualizar session_state com resultados
        session_state = get_session_state(tool_context)
        session_state["qualitative_analysis"] = simulated_result
        session_state["current_step"] = "quali_completed"
        update_session_state(tool_context, session_state)
        
        success_msg = "Análise qualitativa concluída com sucesso."
        logger.info(success_msg)
        return success_msg
        
    except asyncio.TimeoutError:
        error_msg = f"TIMEOUT na análise qualitativa após {AGENT_TIMEOUT}s"
        logger.error(error_msg)
        _handle_analysis_error(tool_context, "qualitative_analysis", error_msg)
        return error_msg
        
    except Exception as e:
        error_msg = f"ERRO na análise qualitativa: {str(e)}"
        logger.error(error_msg, exc_info=True)
        _handle_analysis_error(tool_context, "qualitative_analysis", error_msg)
        return error_msg

async def call_quanti_agent(
    steps_from_plan: List[Dict[str, Any]],
    tool_context: ToolContext,
) -> str:
    """Executa análise quantitativa baseada nos passos do plano validado."""
    try:
        print("\n📈 call_quanti_agent: iniciando análise quantitativa")
        logger.info("Iniciando análise quantitativa")
        
        # Filtrar apenas tarefas quantitativas
        quanti_tasks = [
            step for step in steps_from_plan 
            if step.get("type") == "quantitative" or step.get("agent") == "quanti_agent"
        ]
        
        if not quanti_tasks:
            warning_msg = "AVISO: Não há tarefas quantitativas no plano."
            logger.warning(warning_msg)
            update_session_state(tool_context, {"warnings": [warning_msg]})
            return warning_msg
        
        logger.info(f"Executando {len(quanti_tasks)} tarefas quantitativas")
        
        # TODO: Substituir por importação real do sub-agente quando estiver disponível
        # from ..sub_agents.quanti_agent import quanti_agent
        # agent_tool = AgentTool(agent=quanti_agent)
        
        # Por enquanto, simulamos a resposta do agente (para desenvolvimento)
        logger.warning("Usando simulação do quanti_agent")
        
        # Preparar argumentos para o sub-agente
        args = {
            "steps_from_plan": quanti_tasks,
            "context": get_session_state(tool_context).get("user_query", "")
        }
        
        # TODO: Descomente quando sub-agente estiver disponível
        # result = await asyncio.wait_for(
        #     agent_tool.run_async(args=args, tool_context=tool_context),
        #     timeout=AGENT_TIMEOUT
        # )
        
        # Simulação temporária da resposta do agente
        simulated_result = await _simulate_quanti_analysis(quanti_tasks, tool_context)
        
        # Atualizar session_state com resultados (incluindo artifacts)
        session_state = get_session_state(tool_context)
        session_state["quantitative_analysis"] = {
            "analysis": simulated_result,
            "artifacts": simulated_result.get("artifacts", []),
            "tables": simulated_result.get("tables", []),
            "kpis": simulated_result.get("kpis", {}),
            "charts": simulated_result.get("charts", [])
        }
        session_state["current_step"] = "quanti_completed"
        update_session_state(tool_context, session_state)
        
        success_msg = "Análise quantitativa concluída com sucesso."
        logger.info(success_msg)
        return success_msg
        
    except asyncio.TimeoutError:
        error_msg = f"TIMEOUT na análise quantitativa após {AGENT_TIMEOUT}s"
        logger.error(error_msg)
        _handle_analysis_error(tool_context, "quantitative_analysis", error_msg)
        return error_msg
        
    except Exception as e:
        error_msg = f"ERRO na análise quantitativa: {str(e)}"
        logger.error(error_msg, exc_info=True)
        _handle_analysis_error(tool_context, "quantitative_analysis", error_msg)
        return error_msg

async def execute_parallel_analysis(
    steps_from_plan: List[Dict[str, Any]],
    tool_context: ToolContext,
) -> Dict[str, str]:
    """Executa análises qualitativa e quantitativa em paralelo.
    
    Esta função orquestra a execução paralela das análises conforme Step 3 do workflow,
    otimizando o tempo de resposta através de execução concorrente.
    
    Args:
        steps_from_plan: Lista completa de passos do plano validado
        tool_context: Contexto da ferramenta com acesso ao estado
        
    Returns:
        Dict com resultados de ambas as análises
    """
    try:
        logger.info("Iniciando execução paralela das análises")
        
        # Separar tarefas por tipo de análise
        quali_steps = [s for s in steps_from_plan if s.get("type") == "qualitative"]
        quanti_steps = [s for s in steps_from_plan if s.get("type") == "quantitative"]
        
        # Criar tarefas assíncronas
        tasks = []
        
        if quali_steps:
            tasks.append(call_quali_analysis(quali_steps, tool_context))
        
        if quanti_steps:
            tasks.append(call_quanti_agent(quanti_steps, tool_context))
        
        if not tasks:
            warning_msg = "Nenhuma tarefa de análise encontrada no plano"
            logger.warning(warning_msg)
            return {"warning": warning_msg}
        
        # Executar em paralelo com timeout total
        logger.info(f"Executando {len(tasks)} análises em paralelo")
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Processar resultados
        analysis_results = {}
        for i, result in enumerate(results):
            analysis_type = "qualitative" if i == 0 and quali_steps else "quantitative"
            if isinstance(result, Exception):
                analysis_results[f"{analysis_type}_error"] = str(result)
                logger.error(f"Erro na análise {analysis_type}: {result}")
            else:
                analysis_results[analysis_type] = result
        
        # Atualizar step atual
        session_state = get_session_state(tool_context)
        session_state["current_step"] = "parallel_analysis_completed"
        update_session_state(tool_context, session_state)
        
        logger.info("Execução paralela das análises concluída")
        return analysis_results
        
    except Exception as e:
        error_msg = f"ERRO na execução paralela das análises: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return {"critical_error": error_msg}

# =============================================================================
# FUNÇÕES PRIVADAS E UTILITÁRIAS
# =============================================================================

def _handle_analysis_error(tool_context: ToolContext, analysis_type: str, error_msg: str):
    """Gerencia erros de análise de forma graceful."""
    session_state = get_session_state(tool_context)
    
    # Marcar erro mas não interromper fluxo (graceful degradation)
    session_state[analysis_type] = {
        "error": True,
        "message": error_msg,
        "timestamp": _get_timestamp()
    }
    
    # Adicionar à lista de erros
    errors = session_state.get("errors", [])
    errors.append(f"{analysis_type}: {error_msg}")
    session_state["errors"] = errors
    
    update_session_state(tool_context, session_state)

async def _simulate_quali_analysis(tasks: List[Dict[str, Any]], tool_context: ToolContext) -> Dict[str, Any]:
    """Simulação temporária da análise qualitativa.
    
    Esta função será removida quando o sub-agente real estiver implementado.
    """
    # Simular delay realístico
    await asyncio.sleep(1)
    
    return {
        "sentiment_analysis": {
            "overall_sentiment": "positive",
            "sentiment_distribution": {
                "positive": 0.65,
                "neutral": 0.25,
                "negative": 0.10
            }
        },
        "topic_modeling": {
            "main_topics": [
                {"topic": "atendimento", "frequency": 0.35, "sentiment": "positive"},
                {"topic": "interface_app", "frequency": 0.28, "sentiment": "neutral"},
                {"topic": "taxas", "frequency": 0.22, "sentiment": "negative"},
                {"topic": "facilidade_uso", "frequency": 0.15, "sentiment": "positive"}
            ]
        },
        "key_insights": [
            "Clientes elogiam qualidade do atendimento",
            "Interface do app precisa de melhorias",
            "Preocupação com transparência das taxas"
        ],
        "processed_tasks": len(tasks),
        "timestamp": _get_timestamp()
    }

async def _simulate_quanti_analysis(tasks: List[Dict[str, Any]], tool_context: ToolContext) -> Dict[str, Any]:
    """Simulação temporária da análise quantitativa.
    
    Esta função será removida quando o sub-agente real estiver implementado.
    """
    # Simular delay realístico
    await asyncio.sleep(1.5)
    
    return {
        "kpis": {
            "nps_score": 72,
            "csat_score": 4.2,
            "response_rate": 0.85,
            "total_responses": 1247
        },
        "tables": [
            {
                "name": "satisfaction_by_segment",
                "data": [
                    {"segment": "Premium", "satisfaction": 4.5, "count": 312},
                    {"segment": "Gold", "satisfaction": 4.1, "count": 523},
                    {"segment": "Silver", "satisfaction": 3.9, "count": 412}
                ]
            }
        ],
        "charts": [
            {
                "type": "bar_chart",
                "title": "NPS por Segmento de Cliente",
                "data_ref": "satisfaction_by_segment"
            }
        ],
        "artifacts": [
            "chart_nps_segment.png",
            "table_satisfaction_summary.csv"
        ],
        "sql_queries_executed": [
            "SELECT segment, AVG(satisfaction_score) FROM customer_feedback GROUP BY segment"
        ],
        "processed_tasks": len(tasks),
        "timestamp": _get_timestamp()
    }

def _get_timestamp() -> str:
    """Retorna timestamp atual em formato ISO."""
    from datetime import datetime
    return datetime.now().isoformat()

def _validate_task_types(steps: List[Dict[str, Any]], agent_type: str) -> List[str]:
    """Valida se os tipos de tarefa são apropriados para o agente."""
    valid_types = VALID_TASK_TYPES.get(agent_type, [])
    issues = []
    
    for step in steps:
        task_type = step.get("task_type", "")
        if task_type and task_type not in valid_types:
            issues.append(f"Tipo de tarefa '{task_type}' não é válido para {agent_type}")
    
    return issues