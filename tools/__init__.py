"""Tools package para o VoC Supervisor Agent

Este package contém todas as ferramentas (tools) utilizadas pelo Supervisor Agent
para orquestrar os sub-agentes e gerenciar o fluxo de análise de VoC.

Módulos disponíveis:
- planner_tools: Ferramentas para planejamento e validação
- analysis_tools: Ferramentas para análises qualitativa e quantitativa  
- report_tools: Ferramentas para geração de relatórios e PDF
- state_utils: Utilitários para gerenciamento de estado
"""

from .planner_tools import call_planner_clarifier, validate_plan
from .analysis_tools import call_quali_analysis, call_quanti_agent
from .report_tools import call_reporter_agent, generate_pdf_report
from .state_utils import initialize_session_state, get_session_state, update_session_state
from .workflow_manager import analyze_plan_requirements, execute_conditional_workflow

__all__ = [
    # Planner tools
    "call_planner_clarifier",
    "validate_plan",
    
    # Analysis tools
    "call_quali_analysis", 
    "call_quanti_agent",
    
    # Report tools
    "call_reporter_agent",
    "generate_pdf_report",
    
    # Workflow management
    "analyze_plan_requirements",
    "execute_conditional_workflow",
    
    # State utilities
    "initialize_session_state",
    "get_session_state", 
    "update_session_state"
]