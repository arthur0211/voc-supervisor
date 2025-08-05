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

"""Teste do workflow condicional inteligente."""

import asyncio
import sys
import logging
from pathlib import Path

# Adicionar o diretório raiz ao Python path
sys.path.insert(0, str(Path(__file__).parent.absolute()))

from tools.workflow_manager import _determine_execution_mode, ExecutionMode

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def test_execution_mode_detection():
    """Testa detecção de modo de execução para diferentes tipos de query."""
    
    test_cases = [
        # Casos QUANTITATIVE_ONLY
        {
            "query": "Quantos casos sobre depósito BRL tivemos ao longo do ano?",
            "plan": {
                "steps": [
                    {"type": "quantitative", "agent": "quanti_agent", "description": "Contar casos de depósito BRL"}
                ]
            },
            "expected": ExecutionMode.QUANTITATIVE_ONLY
        },
        
        # Casos QUALITATIVE_ONLY
        {
            "query": "Qual o sentimento dos clientes sobre o novo app?",
            "plan": {
                "steps": [
                    {"type": "qualitative", "agent": "quali_analysis_agent", "description": "Análise de sentimento sobre app"}
                ]
            },
            "expected": ExecutionMode.QUALITATIVE_ONLY
        },
        
        # Casos BOTH_PARALLEL
        {
            "query": "Analise a satisfação dos clientes premium",
            "plan": {
                "steps": [
                    {"type": "quantitative", "agent": "quanti_agent", "description": "KPIs de satisfação premium"},
                    {"type": "qualitative", "agent": "quali_analysis_agent", "description": "Comentários clientes premium"}
                ]
            },
            "expected": ExecutionMode.BOTH_PARALLEL
        },
        
        # Casos PLANNING_ONLY
        {
            "query": "Como faríamos uma análise de churn dos clientes?",
            "plan": {
                "steps": []
            },
            "expected": ExecutionMode.PLANNING_ONLY
        },
    ]
    
    print("=== TESTE DE DETECÇÃO DE MODO DE EXECUÇÃO ===\n")
    
    all_passed = True
    for i, case in enumerate(test_cases, 1):
        try:
            result_mode, reasoning = _determine_execution_mode(case["plan"], case["query"])
            
            print(f"Teste {i}:")
            print(f"  Query: '{case['query']}'")
            print(f"  Esperado: {case['expected'].value}")
            print(f"  Resultado: {result_mode.value}")
            print(f"  Reasoning: {reasoning}")
            
            if result_mode == case["expected"]:
                print(f"  Status: PASSOU\n")
            else:
                print(f"  Status: FALHOU\n")
                all_passed = False
                
        except Exception as e:
            print(f"  Status: ERRO: {str(e)}\n")
            all_passed = False
    
    print(f"=== RESULTADO GERAL: {'TODOS PASSARAM' if all_passed else 'ALGUNS FALHARAM'} ===")
    return all_passed

def test_query_analysis():
    """Testa análise específica de queries em português."""
    
    queries = [
        # Quantitativas
        "Quantos tickets de suporte tivemos este mês?",
        "Qual o volume total de depósitos em USD?",
        "Qual a média de satisfação por segmento?",
        
        # Qualitativas  
        "O que os clientes falam sobre o atendimento?",
        "Quais os principais temas nos comentários?",
        "Como está o sentimento sobre as novas funcionalidades?",
        
        # Planejamento
        "Como fazer uma análise de NPS?",
        "Qual seria nossa estratégia para analisar churn?",
        "Que processo usar para análise de satisfação?",
        
        # Mistas
        "Analise satisfação dos clientes - métricas e percepções",
        "Quero entender o NPS: números e comentários"
    ]
    
    print("\n=== TESTE DE ANÁLISE DE QUERIES ===\n")
    
    for query in queries:
        # Plan vazio para testar fallback baseado em query
        empty_plan = {"steps": []}
        mode, reasoning = _determine_execution_mode(empty_plan, query)
        
        print(f"Query: '{query}'")
        print(f"Modo: {mode.value}")
        print(f"Reasoning: {reasoning}\n")

if __name__ == "__main__":
    print("Testando sistema de workflow condicional inteligente...\n")
    
    # Executar testes
    success = test_execution_mode_detection()
    test_query_analysis()
    
    if success:
        print("\nTodos os testes principais passaram!")
        print("Sistema pronto para execucao condicional inteligente.")
    else:
        print("\nAlguns testes falharam. Revisar implementacao.")
        sys.exit(1)