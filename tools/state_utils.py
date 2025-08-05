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

"""Utilitários para gerenciamento de estado da sessão."""

import logging
from typing import Dict, Any, Optional
from copy import deepcopy
from google.adk.tools import ToolContext

from config import DEFAULT_SESSION_STATE

logger = logging.getLogger(__name__)

def initialize_session_state(tool_context: ToolContext) -> Dict[str, Any]:
    """Inicializa session_state com valores padrão se não existir.
    
    Esta função deve ser chamada no início de cada sessão para garantir
    que o estado esteja devidamente configurado.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        
    Returns:
        Dict com o session_state inicializado
    """
    try:
        if "session_state" not in tool_context.state:
            # Criar novo session_state baseado no template padrão
            session_state = deepcopy(DEFAULT_SESSION_STATE)
            tool_context.state["session_state"] = session_state
            logger.info("Session state inicializado com valores padrão")
        else:
            session_state = tool_context.state["session_state"]
            # Garantir que todas as chaves obrigatórias existam
            for key, default_value in DEFAULT_SESSION_STATE.items():
                if key not in session_state:
                    session_state[key] = deepcopy(default_value)
                    logger.info(f"Chave '{key}' adicionada ao session_state")
        
        return tool_context.state["session_state"]
        
    except Exception as e:
        logger.error(f"Erro ao inicializar session_state: {str(e)}")
        # Fallback para estado padrão
        tool_context.state["session_state"] = deepcopy(DEFAULT_SESSION_STATE)
        return tool_context.state["session_state"]

def get_session_state(tool_context: ToolContext) -> Dict[str, Any]:
    """Obtém o session_state atual, inicializando se necessário.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        
    Returns:
        Dict com o session_state atual
    """
    if "session_state" not in tool_context.state:
        return initialize_session_state(tool_context)
    
    return tool_context.state["session_state"]

def update_session_state(
    tool_context: ToolContext, 
    updates: Dict[str, Any],
    merge_lists: bool = True
) -> Dict[str, Any]:
    """Atualiza session_state com novos valores.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        updates: Dict com as atualizações a serem aplicadas
        merge_lists: Se True, listas serão mescladas em vez de substituídas
        
    Returns:
        Dict com o session_state atualizado
    """
    try:
        session_state = get_session_state(tool_context)
        
        for key, value in updates.items():
            if merge_lists and key in session_state and isinstance(session_state[key], list) and isinstance(value, list):
                # Mesclar listas (útil para errors, warnings, etc.)
                session_state[key].extend(value)
            else:
                # Substituir valor
                session_state[key] = deepcopy(value)
        
        tool_context.state["session_state"] = session_state
        logger.debug(f"Session state atualizado com chaves: {list(updates.keys())}")
        
        return session_state
        
    except Exception as e:
        logger.error(f"Erro ao atualizar session_state: {str(e)}")
        return get_session_state(tool_context)

def get_session_value(
    tool_context: ToolContext, 
    key: str, 
    default: Any = None
) -> Any:
    """Obtém um valor específico do session_state.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        key: Chave do valor a ser obtido
        default: Valor padrão se a chave não existir
        
    Returns:
        Valor da chave ou valor padrão
    """
    session_state = get_session_state(tool_context)
    return session_state.get(key, default)

def set_session_value(
    tool_context: ToolContext, 
    key: str, 
    value: Any
) -> None:
    """Define um valor específico no session_state.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        key: Chave do valor a ser definido
        value: Valor a ser armazenado
    """
    update_session_state(tool_context, {key: value}, merge_lists=False)

def add_error(tool_context: ToolContext, error_message: str) -> None:
    """Adiciona uma mensagem de erro ao session_state.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        error_message: Mensagem de erro a ser adicionada
    """
    session_state = get_session_state(tool_context)
    errors = session_state.get("errors", [])
    errors.append(error_message)
    update_session_state(tool_context, {"errors": errors})
    logger.error(f"Erro adicionado ao session_state: {error_message}")

def add_warning(tool_context: ToolContext, warning_message: str) -> None:
    """Adiciona uma mensagem de aviso ao session_state.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        warning_message: Mensagem de aviso a ser adicionada
    """
    session_state = get_session_state(tool_context)
    warnings = session_state.get("warnings", [])
    warnings.append(warning_message)
    update_session_state(tool_context, {"warnings": warnings})
    logger.warning(f"Aviso adicionado ao session_state: {warning_message}")

def get_workflow_step(tool_context: ToolContext) -> str:
    """Obtém o passo atual do workflow.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        
    Returns:
        String indicando o passo atual do workflow
    """
    return get_session_value(tool_context, "current_step", "initial")

def set_workflow_step(tool_context: ToolContext, step: str) -> None:
    """Define o passo atual do workflow.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        step: Passo do workflow a ser definido
    """
    set_session_value(tool_context, "current_step", step)
    logger.info(f"Workflow step atualizado para: {step}")

def is_analysis_available(tool_context: ToolContext, analysis_type: str) -> bool:
    """Verifica se uma análise específica está disponível e sem erros.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        analysis_type: Tipo de análise ("qualitative_analysis" ou "quantitative_analysis")
        
    Returns:
        True se a análise estiver disponível e sem erros
    """
    analysis_data = get_session_value(tool_context, analysis_type)
    
    if not analysis_data:
        return False
    
    # Verificar se não há erro marcado
    if isinstance(analysis_data, dict) and analysis_data.get("error"):
        return False
    
    return True

def get_analysis_summary(tool_context: ToolContext) -> Dict[str, bool]:
    """Obtém resumo da disponibilidade das análises.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        
    Returns:
        Dict com status de disponibilidade de cada análise
    """
    return {
        "qualitative_available": is_analysis_available(tool_context, "qualitative_analysis"),
        "quantitative_available": is_analysis_available(tool_context, "quantitative_analysis"),
        "plan_available": get_session_value(tool_context, "plan") is not None,
        "report_available": get_session_value(tool_context, "final_report_markdown") is not None
    }

def get_refinement_count(tool_context: ToolContext) -> int:
    """Obtém o número atual de tentativas de refinement.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        
    Returns:
        Número de tentativas de refinement realizadas
    """
    return get_session_value(tool_context, "refinement_attempts", 0)

def increment_refinement_count(tool_context: ToolContext) -> int:
    """Incrementa o contador de tentativas de refinement.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        
    Returns:
        Novo valor do contador após incremento
    """
    current_count = get_refinement_count(tool_context)
    new_count = current_count + 1
    set_session_value(tool_context, "refinement_attempts", new_count)
    logger.info(f"Refinement count incrementado para: {new_count}")
    return new_count

def reset_session_state(tool_context: ToolContext) -> Dict[str, Any]:
    """Reseta o session_state para valores padrão.
    
    Útil para iniciar nova análise na mesma sessão.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        
    Returns:
        Dict com o novo session_state resetado
    """
    tool_context.state["session_state"] = deepcopy(DEFAULT_SESSION_STATE)
    logger.info("Session state resetado para valores padrão")
    return tool_context.state["session_state"]

def validate_session_state(tool_context: ToolContext) -> tuple[bool, list[str]]:
    """Valida a integridade do session_state.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        
    Returns:
        Tupla com (is_valid: bool, issues: list[str])
    """
    issues = []
    session_state = get_session_state(tool_context)
    
    # Verificar chaves obrigatórias
    for key in DEFAULT_SESSION_STATE.keys():
        if key not in session_state:
            issues.append(f"Chave obrigatória '{key}' não encontrada")
    
    # Verificar tipos de dados
    if "refinement_attempts" in session_state:
        if not isinstance(session_state["refinement_attempts"], int):
            issues.append("refinement_attempts deve ser int")
    
    if "errors" in session_state:
        if not isinstance(session_state["errors"], list):
            issues.append("errors deve ser list")
    
    if "warnings" in session_state:
        if not isinstance(session_state["warnings"], list):
            issues.append("warnings deve ser list")
    
    # Verificar consistência dos dados
    current_step = session_state.get("current_step", "")
    if current_step == "plan_validated" and not session_state.get("plan"):
        issues.append("Step 'plan_validated' mas plan não está disponível")
    
    is_valid = len(issues) == 0
    
    if not is_valid:
        logger.warning(f"Session state inválido: {'; '.join(issues)}")
    
    return is_valid, issues

def log_session_state_summary(tool_context: ToolContext) -> None:
    """Registra um resumo do session_state atual nos logs.
    
    Útil para debugging e monitoramento.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
    """
    try:
        session_state = get_session_state(tool_context)
        summary = get_analysis_summary(tool_context)
        
        logger.info(f"=== SESSION STATE SUMMARY ===")
        logger.info(f"Current step: {session_state.get('current_step', 'N/A')}")
        logger.info(f"Refinement attempts: {session_state.get('refinement_attempts', 0)}")
        logger.info(f"Plan available: {summary['plan_available']}")
        logger.info(f"Qualitative analysis: {summary['qualitative_available']}")
        logger.info(f"Quantitative analysis: {summary['quantitative_available']}")
        logger.info(f"Report available: {summary['report_available']}")
        logger.info(f"Errors: {len(session_state.get('errors', []))}")
        logger.info(f"Warnings: {len(session_state.get('warnings', []))}")
        logger.info(f"=============================")
        
    except Exception as e:
        logger.error(f"Erro ao gerar resumo do session_state: {str(e)}")

# =============================================================================
# CONTEXTO MANAGER PARA GERENCIAMENTO AUTOMÁTICO DE ESTADO
# =============================================================================

class SessionStateManager:
    """Context manager para gerenciamento automático do session_state."""
    
    def __init__(self, tool_context: ToolContext, step_name: str = None):
        self.tool_context = tool_context
        self.step_name = step_name
        self.initial_step = None
    
    def __enter__(self):
        self.initial_step = get_workflow_step(self.tool_context)
        if self.step_name:
            set_workflow_step(self.tool_context, self.step_name)
        return get_session_state(self.tool_context)
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            # Houve erro - registrar no session_state
            error_msg = f"Erro em {self.step_name or self.initial_step}: {str(exc_val)}"
            add_error(self.tool_context, error_msg)
        
        # Log do resumo do estado (se debugging habilitado)
        if logger.isEnabledFor(logging.DEBUG):
            log_session_state_summary(self.tool_context)