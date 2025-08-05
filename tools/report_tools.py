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

"""Ferramentas para geração de relatórios e PDF."""

import logging
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
from google.adk.tools import ToolContext
from google.adk.tools.agent_tool import AgentTool

from config import AGENT_TIMEOUT, PDF_GENERATION_ENDPOINT, REPORT_STORAGE_URL
from tools.state_utils import get_session_state, update_session_state

logger = logging.getLogger(__name__)

async def call_reporter_agent(tool_context: ToolContext) -> str:
    """Gera relatório final consolidado através do reporter_agent."""
    try:
        print("\n📝 call_reporter_agent: iniciando geração do relatório")
        logger.info("Iniciando geração do relatório final")
        
        session_state = get_session_state(tool_context)
        qualitative_data = session_state.get("qualitative_analysis")
        quantitative_data = session_state.get("quantitative_analysis")
        
        # Verificar disponibilidade das análises (graceful degradation)
        quali_available = qualitative_data and not qualitative_data.get("error")
        quanti_available = quantitative_data and not quantitative_data.get("error")
        
        if not quali_available and not quanti_available:
            error_msg = "ERRO CRÍTICO: Nenhuma análise disponível para gerar relatório."
            logger.error(error_msg)
            update_session_state(tool_context, {"errors": [error_msg]})
            return error_msg
        
        # Log de warnings sobre dados não disponíveis
        warnings = []
        if not quali_available:
            warning = "Análise qualitativa não disponível"
            warnings.append(warning)
            logger.warning(warning)
        
        if not quanti_available:
            warning = "Análise quantitativa não disponível"
            warnings.append(warning)
            logger.warning(warning)
        
        # TODO: Substituir por importação real do sub-agente quando estiver disponível
        # from ..sub_agents.reporter import reporter_agent
        # agent_tool = AgentTool(agent=reporter_agent)
        
        # Por enquanto, simulamos a resposta do reporter (para desenvolvimento)
        logger.warning("Usando simulação do reporter_agent")
        
        # Preparar argumentos para o sub-agente
        args = {
            "qualitative_data": qualitative_data,
            "quantitative_data": quantitative_data,
            "user_query": session_state.get("user_query", ""),
            "context": {
                "warnings": warnings,
                "timestamp": datetime.now().isoformat()
            }
        }
        
        # TODO: Descomente quando sub-agente estiver disponível
        # result = await asyncio.wait_for(
        #     agent_tool.run_async(args=args, tool_context=tool_context),
        #     timeout=AGENT_TIMEOUT
        # )
        
        # Simulação temporária da resposta do reporter
        simulated_report = await _simulate_reporter_response(args, tool_context)
        
        # Atualizar session_state com o relatório final
        session_state["final_report_markdown"] = simulated_report
        session_state["current_step"] = "report_generated"
        session_state["report_metadata"] = {
            "generated_at": datetime.now().isoformat(),
            "has_qualitative": quali_available,
            "has_quantitative": quanti_available,
            "warnings": warnings
        }
        update_session_state(tool_context, session_state)
        
        # Construir mensagem de sucesso com warnings se necessário
        success_msg = "Relatório final gerado com sucesso."
        if warnings:
            warning_text = "; ".join(warnings)
            success_msg = f"AVISOS: {warning_text}. {success_msg}"
        
        logger.info(success_msg)
        return success_msg
        
    except asyncio.TimeoutError:
        error_msg = f"TIMEOUT na geração de relatório após {AGENT_TIMEOUT}s"
        logger.error(error_msg)
        update_session_state(tool_context, {"errors": [error_msg]})
        return error_msg
        
    except Exception as e:
        error_msg = f"ERRO ao gerar relatório: {str(e)}"
        logger.error(error_msg, exc_info=True)
        update_session_state(tool_context, {"errors": [error_msg]})
        return error_msg

async def generate_pdf_report(tool_context: ToolContext) -> str:
    """Gera PDF do relatório final após confirmação do usuário."""
    try:
        logger.info("Iniciando geração de PDF")
        
        session_state = get_session_state(tool_context)
        markdown_content = session_state.get("final_report_markdown")
        
        if not markdown_content:
            error_msg = "ERRO: Relatório markdown não disponível para conversão."
            logger.error(error_msg)
            return error_msg
        
        # Preparar metadata para o PDF
        metadata = session_state.get("report_metadata", {})
        pdf_metadata = {
            "title": "Relatório de Voice of Customer - Avenue",
            "generated_at": metadata.get("generated_at", datetime.now().isoformat()),
            "user_query": session_state.get("user_query", ""),
            "has_qualitative": metadata.get("has_qualitative", False),
            "has_quantitative": metadata.get("has_quantitative", False)
        }
        
        # TODO: Implementar integração real com serviço de PDF
        # pdf_result = await _call_pdf_service(markdown_content, pdf_metadata)
        
        # Por enquanto, simulamos a geração de PDF
        logger.warning("Usando simulação da geração de PDF")
        pdf_url = await _simulate_pdf_generation(markdown_content, pdf_metadata, tool_context)
        
        # Atualizar session_state com informações do PDF
        session_state["pdf_generated"] = {
            "url": pdf_url,
            "generated_at": datetime.now().isoformat(),
            "metadata": pdf_metadata
        }
        session_state["current_step"] = "pdf_generated"
        update_session_state(tool_context, session_state)
        
        success_msg = f"PDF gerado com sucesso. Link: {pdf_url}"
        logger.info(success_msg)
        return success_msg
        
    except Exception as e:
        error_msg = f"ERRO ao gerar PDF: {str(e)}"
        logger.error(error_msg, exc_info=True)
        update_session_state(tool_context, {"errors": [error_msg]})
        return error_msg

def format_report_for_user(tool_context: ToolContext) -> str:
    """Formata o relatório final para apresentação ao usuário.
    
    Esta função implementa o formato de resposta final conforme Step 5 do workflow.
    
    Args:
        tool_context: Contexto da ferramenta com acesso ao estado
        
    Returns:
        String com o relatório formatado para apresentação
    """
    try:
        session_state = get_session_state(tool_context)
        report_content = session_state.get("final_report_markdown", "")
        metadata = session_state.get("report_metadata", {})
        
        if not report_content:
            return "ERRO: Relatório não disponível para formatação."
        
        # Construir cabeçalho com metadata
        header_lines = [
            "# 📊 Relatório de Voice of Customer - Avenue",
            "",
            f"**Gerado em:** {metadata.get('generated_at', 'N/A')}",
            f"**Consulta original:** {session_state.get('user_query', 'N/A')}",
        ]
        
        # Adicionar informações sobre dados disponíveis
        data_status = []
        if metadata.get("has_qualitative"):
            data_status.append("✅ Análise Qualitativa")
        else:
            data_status.append("❌ Análise Qualitativa (não disponível)")
            
        if metadata.get("has_quantitative"):
            data_status.append("✅ Análise Quantitativa")
        else:
            data_status.append("❌ Análise Quantitativa (não disponível)")
        
        header_lines.extend([
            f"**Dados analisados:** {' | '.join(data_status)}",
            ""
        ])
        
        # Adicionar warnings se houver
        if metadata.get("warnings"):
            header_lines.extend([
                "⚠️ **Avisos:**",
                *[f"- {warning}" for warning in metadata["warnings"]],
                ""
            ])
        
        # Combinar header com conteúdo do relatório
        formatted_report = "\n".join(header_lines) + report_content
        
        logger.info("Relatório formatado para apresentação")
        return formatted_report
        
    except Exception as e:
        logger.error(f"Erro ao formatar relatório: {str(e)}")
        return f"ERRO na formatação do relatório: {str(e)}"

# =============================================================================
# FUNÇÕES PRIVADAS E UTILITÁRIAS
# =============================================================================

async def _simulate_reporter_response(args: Dict[str, Any], tool_context: ToolContext) -> str:
    """Simulação temporária da resposta do reporter_agent.
    
    Esta função será removida quando o sub-agente real estiver implementado.
    """
    # Simular delay realístico
    await asyncio.sleep(2)
    
    qualitative_data = args.get("qualitative_data", {})
    quantitative_data = args.get("quantitative_data", {})
    user_query = args.get("user_query", "")
    
    # Construir relatório simulado baseado nos dados disponíveis
    report_sections = []
    
    # Seção executiva
    report_sections.append("""
## 🎯 Resumo Executivo

Este relatório apresenta uma análise abrangente da Voice of Customer (VoC) da Avenue, 
fornecendo insights acionáveis para melhoria da experiência do cliente.
""")
    
    # Seção quantitativa (se disponível)
    if quantitative_data and not quantitative_data.get("error"):
        kpis = quantitative_data.get("analysis", {}).get("kpis", {})
        report_sections.append(f"""
## 📈 Análise Quantitativa

### Indicadores-Chave de Performance (KPIs)
- **NPS Score:** {kpis.get("nps_score", "N/A")}
- **CSAT Score:** {kpis.get("csat_score", "N/A")}/5.0
- **Taxa de Resposta:** {kpis.get("response_rate", 0)*100:.1f}%
- **Total de Respostas:** {kpis.get("total_responses", "N/A")}

### Satisfação por Segmento
Os clientes Premium apresentaram maior satisfação (4.5/5.0), seguidos pelos Gold (4.1/5.0) e Silver (3.9/5.0).
""")
    
    # Seção qualitativa (se disponível)
    if qualitative_data and not qualitative_data.get("error"):
        sentiment = qualitative_data.get("sentiment_analysis", {})
        topics = qualitative_data.get("topic_modeling", {}).get("main_topics", [])
        
        report_sections.append(f"""
## 💬 Análise Qualitativa

### Análise de Sentimento
- **Sentimento Geral:** {sentiment.get("overall_sentiment", "Não disponível").title()}
- **Distribuição:** {sentiment.get("sentiment_distribution", {}).get("positive", 0)*100:.0f}% Positivo, {sentiment.get("sentiment_distribution", {}).get("neutral", 0)*100:.0f}% Neutro, {sentiment.get("sentiment_distribution", {}).get("negative", 0)*100:.0f}% Negativo

### Principais Tópicos Mencionados
""")
        
        for topic in topics[:3]:  # Top 3 topics
            report_sections.append(f"- **{topic.get('topic', '').title()}:** {topic.get('frequency', 0)*100:.0f}% das menções ({topic.get('sentiment', '').title()})")
    
    # Insights e recomendações
    report_sections.append("""
## 🔍 Insights e Recomendações

### Principais Descobertas
1. **Atendimento Elogiado:** Clientes consistentemente elogiam a qualidade do atendimento
2. **Interface Precisa Melhorar:** App necessita de refinamentos na usabilidade
3. **Transparência nas Taxas:** Oportunidade de melhoria na comunicação de custos

### Recomendações Estratégicas
1. **Manter Excelência no Atendimento:** Continuar investindo em treinamento da equipe
2. **Priorizar UX do App:** Implementar melhorias baseadas no feedback dos usuários
3. **Comunicação Transparente:** Desenvolver comunicação mais clara sobre estrutura de taxas

## 📊 Metodologia
Este relatório foi gerado através de análise automatizada combinando:
- Análise quantitativa de métricas de satisfação
- Processamento de linguagem natural para análise qualitativa
- Modelagem de tópicos e análise de sentimento
""")
    
    return "\n".join(report_sections)

async def _simulate_pdf_generation(
    markdown_content: str, 
    metadata: Dict[str, Any], 
    tool_context: ToolContext
) -> str:
    """Simulação temporária da geração de PDF.
    
    Esta função será substituída pela integração real com serviço de PDF.
    """
    # Simular delay de processamento
    await asyncio.sleep(1)
    
    # Gerar URL simulada baseada no timestamp e contexto
    session_id = getattr(tool_context, 'session_id', 'demo_session')
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    pdf_filename = f"voc_report_{session_id}_{timestamp}.pdf"
    pdf_url = f"{REPORT_STORAGE_URL}/pdf/{pdf_filename}"
    
    logger.info(f"PDF simulado gerado: {pdf_url}")
    return pdf_url

async def _call_pdf_service(markdown_content: str, metadata: Dict[str, Any]) -> str:
    """Chama serviço real de geração de PDF (implementar quando disponível).
    
    Args:
        markdown_content: Conteúdo markdown do relatório
        metadata: Metadata para o PDF
        
    Returns:
        URL do PDF gerado
    """
    # TODO: Implementar chamada real para serviço de PDF
    # Exemplo de implementação:
    # 
    # import aiohttp
    # async with aiohttp.ClientSession() as session:
    #     payload = {
    #         "content": markdown_content,
    #         "metadata": metadata,
    #         "format": "pdf"
    #     }
    #     async with session.post(PDF_GENERATION_ENDPOINT, json=payload) as response:
    #         result = await response.json()
    #         return result["pdf_url"]
    
    raise NotImplementedError("Serviço de PDF ainda não implementado")

def _sanitize_for_pdf(content: str) -> str:
    """Sanitiza conteúdo markdown para geração segura de PDF."""
    # TODO: Implementar sanitização conforme políticas de segurança
    # Por exemplo: remover scripts, validar URLs, etc.
    return content