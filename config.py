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

"""Configurações do VoC Supervisor Agent - Avenue."""

import logging
import os
from typing import Dict, Any

# =============================================================================
# CONFIGURAÇÕES DO MODELO ADK
# =============================================================================

# Modelo principal do Google ADK
MODEL = "gemini-2.5-pro"

# Configuração de temperatura para consistência
TEMPERATURE = 0.1

# =============================================================================
# LIMITES OPERACIONAIS E GOVERNANÇA
# =============================================================================

# Máximo de tentativas de refinement do plano (conforme PRD SUP-003)
MAX_REFINEMENT_ATTEMPTS = 2

# Timeouts em segundos
AGENT_TIMEOUT = 300  # 5 minutos para execução de sub-agentes
TOOL_TIMEOUT = 120   # 2 minutos para ferramentas
PLAN_VALIDATION_TIMEOUT = 30  # 30 segundos para validação de plano

# =============================================================================
# CONFIGURAÇÕES DE LOGGING
# =============================================================================

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Configurar logging global
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL.upper()),
    format=LOG_FORMAT,
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("voc_supervisor.log")
    ]
)

# =============================================================================
# ESTADO PADRÃO DA SESSÃO
# =============================================================================

DEFAULT_SESSION_STATE: Dict[str, Any] = {
    "plan": None,
    "qualitative_analysis": None,
    "quantitative_analysis": None,
    "final_report_markdown": None,
    "refinement_attempts": 0,
    "user_query": None,
    "current_step": "initial",
    "errors": [],
    "warnings": []
}

# =============================================================================
# CONFIGURAÇÕES DE VALIDAÇÃO DE PLANO
# =============================================================================

# Critérios de validação baseados no PRD
PLAN_VALIDATION_CRITERIA = {
    "completeness": {
        "weight": 0.3,
        "description": "Plano aborda todas as partes da solicitação"
    },
    "attribution": {
        "weight": 0.25,
        "description": "Tarefas estão nos agentes corretos"
    },
    "clarity": {
        "weight": 0.25,
        "description": "Passos são claros e acionáveis"
    },
    "efficiency": {
        "weight": 0.2,
        "description": "Sem redundâncias desnecessárias"
    }
}

# Threshold mínimo para aprovação do plano (0.0 a 1.0)
PLAN_APPROVAL_THRESHOLD = 0.75

# =============================================================================
# MENSAGENS PADRÃO
# =============================================================================

MESSAGES = {
    "initial_acknowledgment": (
        "Entendido. Estou analisando sua solicitação e montando um plano "
        "de ação. Em instantes, prosseguirei com a execução."
    ),
    "plan_refinement": (
        "O plano inicial precisou de um ajuste para incluir todos os pontos "
        "da sua solicitação. Já estou prosseguindo com a versão refinada."
    ),
    "pdf_offer": "Você gostaria de receber este relatório em formato PDF?",
    "qa_invitation": (
        "Estou à disposição para responder a quaisquer perguntas sobre "
        "este relatório."
    ),
    "max_attempts_reached": (
        "Não foi possível criar um plano válido após múltiplas tentativas. "
        "Por favor, reformule sua solicitação de forma mais específica."
    ),
    "critical_error": (
        "Ocorreu um erro crítico durante o processamento. "
        "Por favor, tente novamente ou contate o suporte."
    )
}

# =============================================================================
# CONFIGURAÇÕES DE SEGURANÇA E PRIVACIDADE
# =============================================================================

# Dados sensíveis que devem ser anonimizados
SENSITIVE_DATA_PATTERNS = [
    r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
    r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b',  # Credit card
    r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email
    r'\b\d{3}[- ]?\d{3}[- ]?\d{4}\b'  # Phone
]

# =============================================================================
# CONFIGURAÇÕES DE AGENTES E FERRAMENTAS
# =============================================================================

# Mapeamento de tipos de análise para agentes
AGENT_MAPPING = {
    "qualitative": "quali_analysis_agent",
    "quantitative": "quanti_agent", 
    "planning": "planner_clarifier_agent",
    "reporting": "reporter_agent"
}

# Tipos de tarefas válidas por agente
VALID_TASK_TYPES = {
    "quali_analysis_agent": [
        "sentiment_analysis",
        "topic_modeling", 
        "text_classification",
        "conversation_analysis",
        "feedback_categorization"
    ],
    "quanti_agent": [
        "sql_query",
        "data_aggregation",
        "kpi_calculation",
        "statistical_analysis",
        "chart_generation",
        "table_creation"
    ]
}

# =============================================================================
# CONFIGURAÇÕES DE AMBIENTE
# =============================================================================

# Ambiente de execução
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG_MODE = ENVIRONMENT == "development"

# URLs e endpoints (adaptar conforme necessário)
PDF_GENERATION_ENDPOINT = os.getenv("PDF_ENDPOINT", "https://api.avenue.com/pdf")
REPORT_STORAGE_URL = os.getenv("REPORT_URL", "https://reports.avenue.com")

# =============================================================================
# VALIDAÇÃO DE CONFIGURAÇÃO
# =============================================================================

def validate_config() -> bool:
    """Valida se todas as configurações estão corretas."""
    try:
        # Verificar configurações críticas
        assert MAX_REFINEMENT_ATTEMPTS > 0, "MAX_REFINEMENT_ATTEMPTS deve ser > 0"
        assert 0 <= PLAN_APPROVAL_THRESHOLD <= 1, "PLAN_APPROVAL_THRESHOLD deve estar entre 0 e 1"
        assert sum(PLAN_VALIDATION_CRITERIA[k]["weight"] for k in PLAN_VALIDATION_CRITERIA) == 1.0, "Pesos de validação devem somar 1.0"
        
        return True
    except AssertionError as e:
        logging.error(f"Erro na validação da configuração: {e}")
        return False

# Validar configuração na importação
if not validate_config():
    raise RuntimeError("Configuração inválida. Verifique os logs para detalhes.")