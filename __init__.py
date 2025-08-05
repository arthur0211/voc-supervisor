"""VoC Avenue - Sistema de Análise de Voice of Customer

Este package implementa o sistema completo de análise de Voice of Customer (VoC)
da Avenue, incluindo o Root Agent (Supervisor) e todas as ferramentas necessárias.

Módulos principais:
- agent: Root Agent (Supervisor) principal
- config: Configurações centralizadas
- prompt: Prompts do sistema
- tools: Ferramentas para orquestração dos sub-agentes

Exemplo de uso:
    from voc_avenue import root_agent
    
    # O root_agent pode ser usado diretamente com o ADK
"""

from .agent import root_agent, supervisor_agent, voc_agent
from .config import MODEL, MAX_REFINEMENT_ATTEMPTS
from .prompt import SUPERVISOR_PROMPT

__version__ = "1.0.0"
__author__ = "Avenue VoC Team"

__all__ = [
    "root_agent",
    "supervisor_agent", 
    "voc_agent",
    "MODEL",
    "MAX_REFINEMENT_ATTEMPTS",
    "SUPERVISOR_PROMPT"
]