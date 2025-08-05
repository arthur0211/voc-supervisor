#!/usr/bin/env python3
"""Script de teste para validar a estrutura básica do VoC Supervisor Agent

Este script testa se todos os módulos podem ser importados corretamente
e se a configuração básica está funcionando.
"""

import sys
import traceback
from typing import Dict, Any

def test_imports() -> Dict[str, bool]:
    """Testa se todos os módulos podem ser importados."""
    results = {}
    
    # Testar importação do config
    try:
        from config import MODEL, MAX_REFINEMENT_ATTEMPTS, validate_config
        results["config"] = True
        print("OK Config importado com sucesso")
    except Exception as e:
        results["config"] = False
        print(f"ERRO ao importar config: {e}")
    
    # Testar importação do prompt
    try:
        from prompt import SUPERVISOR_PROMPT
        results["prompt"] = True
        print("OK Prompt importado com sucesso")
    except Exception as e:
        results["prompt"] = False
        print(f"ERRO ao importar prompt: {e}")
    
    # Testar importação das tools
    try:
        from tools import (
            call_planner_clarifier,
            validate_plan,
            call_quali_analysis,
            call_quanti_agent,
            call_reporter_agent,
            generate_pdf_report
        )
        results["tools"] = True
        print("OK Tools importadas com sucesso")
    except Exception as e:
        results["tools"] = False
        print(f"ERRO ao importar tools: {e}")
        traceback.print_exc()
    
    # Testar importação do agent principal
    try:
        from agent import root_agent, get_agent_info, test_agent_setup
        results["agent"] = True
        print("OK Agent principal importado com sucesso")
    except Exception as e:
        results["agent"] = False
        print(f"ERRO ao importar agent principal: {e}")
        traceback.print_exc()
    
    return results

def test_configuration() -> bool:
    """Testa se a configuração está válida."""
    try:
        from config import validate_config
        is_valid = validate_config()
        if is_valid:
            print("OK Configuracao validada com sucesso")
        else:
            print("ERRO Configuracao invalida")
        return is_valid
    except Exception as e:
        print(f"ERRO ao validar configuracao: {e}")
        return False

def test_agent_setup() -> bool:
    """Testa se o agent está configurado corretamente."""
    try:
        from agent import test_agent_setup, get_agent_info
        
        # Executar teste de setup
        setup_ok = test_agent_setup()
        
        if setup_ok:
            print("OK Agent setup validado com sucesso")
            
            # Mostrar informações do agent
            agent_info = get_agent_info()
            print(f"   Model: {agent_info['model']}")
            print(f"   Tools: {agent_info['tools_count']}")
            print(f"   Callbacks: {agent_info['has_callbacks']}")
        else:
            print("ERRO Problemas no agent setup")
        
        return setup_ok
    except Exception as e:
        print(f"ERRO ao testar agent setup: {e}")
        traceback.print_exc()
        return False

def test_tool_structure() -> bool:
    """Testa se as tools têm a estrutura correta."""
    try:
        from tools.state_utils import initialize_session_state, get_session_state
        from tools.planner_tools import call_planner_clarifier, validate_plan
        
        print("OK Estrutura das tools verificada")
        return True
    except Exception as e:
        print(f"ERRO na estrutura das tools: {e}")
        return False

def main():
    """Executa todos os testes."""
    print("Iniciando testes da estrutura basica do VoC Supervisor Agent")
    print("=" * 60)
    
    all_passed = True
    
    # Teste 1: Importacoes
    print("\nTestando importacoes...")
    import_results = test_imports()
    imports_ok = all(import_results.values())
    all_passed &= imports_ok
    
    if not imports_ok:
        print("\nAlguns modulos nao puderam ser importados. Interrompendo testes.")
        return False
    
    # Teste 2: Configuracao
    print("\nTestando configuracao...")
    config_ok = test_configuration()
    all_passed &= config_ok
    
    # Teste 3: Agent setup
    print("\nTestando agent setup...")
    agent_ok = test_agent_setup()
    all_passed &= agent_ok
    
    # Teste 4: Estrutura das tools
    print("\nTestando estrutura das tools...")
    tools_ok = test_tool_structure()
    all_passed &= tools_ok
    
    # Resultado final
    print("\n" + "=" * 60)
    if all_passed:
        print("TODOS OS TESTES PASSARAM!")
        print("A estrutura basica esta funcionando corretamente")
        print("Ready para proxima fase: integracao com sub-agentes")
    else:
        print("ALGUNS TESTES FALHARAM")
        print("Corrija os problemas antes de prosseguir")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)