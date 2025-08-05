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

"""Ferramentas para interação com Planner/Clarifier Agent."""

import logging
from typing import Dict, Any, List
from google.adk.tools import ToolContext
from google.adk.tools.agent_tool import AgentTool

from config import MAX_REFINEMENT_ATTEMPTS, PLAN_VALIDATION_CRITERIA, PLAN_APPROVAL_THRESHOLD
from tools.state_utils import get_session_state, update_session_state

logger = logging.getLogger(__name__)

async def call_planner_clarifier(
    user_query: str,
    tool_context: ToolContext,
    feedback: str = None,
) -> str:
    """Chama planner_clarifier_agent para criar ou refinar plano de ação."""
    try:
        print(f"\n🔄 call_planner_clarifier: {'refinement' if feedback else 'criação'} de plano")
        logger.info(f"Iniciando {'refinement' if feedback else 'criação'} de plano")
        
        # Obter estado atual da sessão
        session_state = get_session_state(tool_context)
        
        # Verificar limite de refinement (conforme PRD SUP-003)
        if feedback and session_state.get("refinement_attempts", 0) >= MAX_REFINEMENT_ATTEMPTS:
            error_msg = "ERRO: Limite de tentativas de refinement atingido."
            logger.error(error_msg)
            update_session_state(tool_context, {"errors": [error_msg]})
            return error_msg
        
        # TODO: Substituir por importação real do sub-agente quando estiver disponível
        # from ..sub_agents.planner_clarifier import planner_clarifier_agent
        # agent_tool = AgentTool(agent=planner_clarifier_agent)
        
        # Por enquanto, simulamos a resposta do planner (para desenvolvimento)
        logger.warning("Usando simulação do planner_clarifier_agent")
        
        # Preparar argumentos para o sub-agente
        args = {"user_query": user_query}
        if feedback:
            args["feedback"] = feedback
            # Incrementar contador de tentativas
            session_state["refinement_attempts"] = session_state.get("refinement_attempts", 0) + 1
            logger.info(f"Refinement attempt #{session_state['refinement_attempts']}")
        
        # TODO: Descomente quando sub-agente estiver disponível
        # result = await agent_tool.run_async(args=args, tool_context=tool_context)
        
        # Simulação temporária da resposta do planner
        simulated_plan = _simulate_planner_response(user_query, feedback)
        
        # Atualizar session_state com o plano gerado
        session_state.update({
            "plan": simulated_plan,
            "user_query": user_query,
            "current_step": "plan_generated"
        })
        update_session_state(tool_context, session_state)
        
        success_msg = f"Plano {'refinado' if feedback else 'criado'} com sucesso."
        logger.info(success_msg)
        return success_msg
        
    except Exception as e:
        error_msg = f"Erro ao {'refinar' if feedback else 'criar'} plano: {str(e)}"
        logger.error(error_msg, exc_info=True)
        update_session_state(tool_context, {"errors": [error_msg]})
        return error_msg

async def validate_plan(tool_context: ToolContext) -> str:
    """Valida plano baseado nos critérios de qualidade do PRD."""
    try:
        print("\n✅ validate_plan: iniciando validação")
        logger.info("Iniciando validação do plano")
        
        session_state = get_session_state(tool_context)
        plan = session_state.get("plan")
        
        if not plan:
            error_msg = "ERRO: Plano não encontrado para validação."
            logger.error(error_msg)
            return error_msg
        
        # Executar validação baseada nos critérios do PRD
        validation_results = {}
        validation_issues = []
        
        # 1. Completude - verifica se aborda quali e quanti se solicitado
        completeness_score, completeness_issues = _check_plan_completeness(
            plan, session_state.get("user_query", "")
        )
        validation_results["completeness"] = completeness_score
        validation_issues.extend(completeness_issues)
        
        # 2. Atribuição Correta - tarefas para agentes corretos
        attribution_score, attribution_issues = _check_correct_attribution(plan)
        validation_results["attribution"] = attribution_score
        validation_issues.extend(attribution_issues)
        
        # 3. Clareza e Acionabilidade
        clarity_score, clarity_issues = _check_plan_clarity(plan)
        validation_results["clarity"] = clarity_score
        validation_issues.extend(clarity_issues)
        
        # 4. Eficiência - sem redundâncias
        efficiency_score, efficiency_issues = _check_plan_efficiency(plan)
        validation_results["efficiency"] = efficiency_score
        validation_issues.extend(efficiency_issues)
        
        # Calcular score final ponderado
        final_score = sum(
            validation_results[criterion] * PLAN_VALIDATION_CRITERIA[criterion]["weight"]
            for criterion in PLAN_VALIDATION_CRITERIA
        )
        
        logger.info(f"Score final da validação: {final_score:.2f}")
        
        # Atualizar estado com resultados da validação
        session_state.update({
            "validation_score": final_score,
            "validation_details": validation_results,
            "current_step": "plan_validated"
        })
        update_session_state(tool_context, session_state)
        
        # Determinar se plano é aprovado
        if final_score >= PLAN_APPROVAL_THRESHOLD and not validation_issues:
            logger.info("Plano aprovado na validação")
            return "PLANO_VALIDO: Plano aprovado para execução."
        else:
            # Consolidar feedback para refinement
            feedback = "; ".join(validation_issues) if validation_issues else f"Score insuficiente: {final_score:.2f}"
            logger.warning(f"Plano rejeitado: {feedback}")
            return f"PLANO_INVALIDO: {feedback}"
            
    except Exception as e:
        error_msg = f"ERRO na validação: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg

# =============================================================================
# FUNÇÕES PRIVADAS DE VALIDAÇÃO
# =============================================================================

def _simulate_planner_response(user_query: str, feedback: str = None) -> Dict[str, Any]:
    """Simulação temporária da resposta do planner_clarifier_agent.
    
    Esta função será removida quando o sub-agente real estiver implementado.
    """
    return {
        "steps": [
            {
                "id": 1,
                "description": "Análise quantitativa dos dados de NPS e satisfação",
                "agent": "quanti_agent",
                "type": "quantitative"
            },
            {
                "id": 2, 
                "description": "Análise qualitativa dos comentários dos clientes",
                "agent": "quali_analysis_agent",
                "type": "qualitative"
            },
            {
                "id": 3,
                "description": "Consolidação dos resultados em relatório executivo",
                "agent": "reporter_agent",
                "type": "reporting"
            }
        ],
        "query_interpretation": user_query,
        "refined": feedback is not None
    }

def _check_plan_completeness(plan: Dict[str, Any], user_query: str) -> tuple[float, List[str]]:
    """Verifica se o plano aborda todas as partes da solicitação original."""
    issues = []
    score = 1.0
    
    # Verificar se há steps definidos (pode ser vazio para planning-only)
    steps = plan.get("steps", [])
    query_lower = user_query.lower()
    
    # Detectar tipo de query
    is_planning_query = any(term in query_lower for term in [
        "como fazer", "como faríamos", "como analisar", "estratégia", "abordagem",
        "metodologia", "processo", "passos", "planejamento"
    ])
    
    # Se é query de planejamento, steps vazios são aceitáveis
    if is_planning_query and not steps:
        logger.debug("Planning query detectada - steps vazios são válidos")
        return 1.0, issues
    
    if not steps and not is_planning_query:
        issues.append("Plano não contém passos definidos para query de análise")
        return 0.0, issues
    
    # Detectar se query menciona análises específicas
    needs_quali = any(term in query_lower for term in [
        "qualitativ", "comentário", "feedback", "sentiment", "opinião", 
        "satisfação", "experiência", "percepção", "tema", "tópico"
    ])
    needs_quanti = any(term in query_lower for term in [
        "quantitativ", "métrica", "kpi", "número", "estatística", "sql",
        "quantos", "quanto", "total", "soma", "média", "casos", "volume"
    ])
    
    # Verificar se plano atende às necessidades identificadas
    has_quali = any(step.get("type") == "qualitative" for step in steps)
    has_quanti = any(step.get("type") == "quantitative" for step in steps)
    
    # Validação flexível baseada no contexto
    if needs_quali and needs_quanti:
        # Query mista - deve ter ambos
        if not has_quali:
            issues.append("Query mista requer análise qualitativa")
            score -= 0.3
        if not has_quanti:
            issues.append("Query mista requer análise quantitativa")
            score -= 0.3
    elif needs_quali and not has_quali and has_quanti:
        issues.append("Query qualitativa não deve ter apenas análise quantitativa")
        score -= 0.4
    elif needs_quanti and not has_quanti and has_quali:
        issues.append("Query quantitativa não deve ter apenas análise qualitativa")
        score -= 0.4
    
    logger.debug(f"Completeness check: score={score}, needs_quali={needs_quali}, has_quali={has_quali}, needs_quanti={needs_quanti}, has_quanti={has_quanti}")
    
    return max(0.0, score), issues

def _check_correct_attribution(plan: Dict[str, Any]) -> tuple[float, List[str]]:
    """Verifica se as tarefas estão atribuídas aos agentes corretos."""
    issues = []
    score = 1.0
    
    steps = plan.get("steps", [])
    if not steps:
        return 0.0, ["Plano sem passos para verificar atribuição"]
    
    # Mapeamento de tipos de tarefa para agentes corretos
    correct_mappings = {
        "qualitative": ["quali_analysis_agent"],
        "quantitative": ["quanti_agent"],
        "reporting": ["reporter_agent"],
        "planning": ["planner_clarifier_agent"]
    }
    
    for step in steps:
        step_type = step.get("type", "")
        assigned_agent = step.get("agent", "")
        
        if step_type in correct_mappings:
            if assigned_agent not in correct_mappings[step_type]:
                issues.append(f"Passo '{step.get('description', '')}' atribuído incorretamente a '{assigned_agent}'")
                score -= 0.3
    
    logger.debug(f"Attribution check: score={score}")
    return max(0.0, score), issues

def _check_plan_clarity(plan: Dict[str, Any]) -> tuple[float, List[str]]:
    """Verifica se os passos do plano são claros e acionáveis."""
    issues = []
    score = 1.0
    
    steps = plan.get("steps", [])
    if not steps:
        return 0.0, ["Plano sem passos para verificar clareza"]
    
    # Palavras que indicam falta de clareza
    vague_terms = ["analisar dados", "processar", "fazer análise", "verificar"]
    
    for step in steps:
        description = step.get("description", "").lower()
        
        # Verificar se descrição é muito vaga
        if any(term in description for term in vague_terms):
            issues.append(f"Passo muito genérico: '{step.get('description', '')}'")
            score -= 0.2
        
        # Verificar se descrição é muito curta (indicativo de falta de detalhe)
        if len(description.strip()) < 20:
            issues.append(f"Passo sem detalhes suficientes: '{step.get('description', '')}'")
            score -= 0.15
    
    logger.debug(f"Clarity check: score={score}")
    return max(0.0, score), issues

def _check_plan_efficiency(plan: Dict[str, Any]) -> tuple[float, List[str]]:
    """Verifica se o plano não contém redundâncias."""
    issues = []
    score = 1.0
    
    steps = plan.get("steps", [])
    if not steps:
        return 1.0, []  # Plano vazio não tem redundâncias
    
    # Verificar descrições similares (indicativo de redundância)
    descriptions = [step.get("description", "").lower() for step in steps]
    
    for i, desc1 in enumerate(descriptions):
        for j, desc2 in enumerate(descriptions[i+1:], i+1):
            # Verificar similaridade básica (pode ser refinado)
            if len(desc1) > 10 and len(desc2) > 10:
                # Contar palavras em comum
                words1 = set(desc1.split())
                words2 = set(desc2.split())
                common_words = words1.intersection(words2)
                
                # Se mais de 60% das palavras são comuns, pode ser redundante
                if len(common_words) / max(len(words1), len(words2)) > 0.6:
                    issues.append(f"Possível redundância entre passos {i+1} e {j+1}")
                    score -= 0.2
    
    logger.debug(f"Efficiency check: score={score}")
    return max(0.0, score), issues