"""
RAG (Retrieval-Augmented Generation) Module
Combina recuperação de informações com análise de influenciadores
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path


@dataclass
class Document:
    """Documento armazenado no índice RAG"""
    id: str
    content: str
    metadata: Dict
    timestamp: str
    source: str  # "comment", "post", "profile"
    embedding: Optional[List[float]] = None


class RAGVector:
    """Vector store simples para RAG (sem FAISS/Pinecone)"""
    
    def __init__(self):
        """Inicializa o vector store"""
        self.documents: Dict[str, Document] = {}
        self.index: List[str] = []
        print("✅ Vector store RAG inicializado")
    
    def add_document(self, doc_id: str, content: str, metadata: Dict, 
                     source: str, embedding: Optional[List[float]] = None) -> Document:
        """Adiciona documento ao índice"""
        
        doc = Document(
            id=doc_id,
            content=content,
            metadata=metadata,
            timestamp=datetime.now().isoformat(),
            source=source,
            embedding=embedding
        )
        
        self.documents[doc_id] = doc
        self.index.append(doc_id)
        
        return doc
    
    def search_text(self, query: str, top_k: int = 5) -> List[Tuple[Document, float]]:
        """
        Busca por similaridade de texto (BM25-like)
        
        Args:
            query: Query de texto
            top_k: Número de resultados
            
        Returns:
            Lista de (Document, score)
        """
        
        query_terms = set(query.lower().split())
        results = []
        
        for doc_id in self.index:
            doc = self.documents[doc_id]
            doc_terms = set(doc.content.lower().split())
            
            # Calcular similaridade simples (Jaccard)
            intersection = len(query_terms & doc_terms)
            union = len(query_terms | doc_terms)
            score = intersection / union if union > 0 else 0
            
            if score > 0:
                results.append((doc, score))
        
        # Ordenar por score
        results.sort(key=lambda x: x[1], reverse=True)
        
        return results[:top_k]
    
    def search_by_metadata(self, metadata_filter: Dict, top_k: int = 5) -> List[Document]:
        """Busca por metadados"""
        
        results = []
        for doc_id in self.index:
            doc = self.documents[doc_id]
            
            # Verificar se todos os filtros correspondem
            if all(doc.metadata.get(k) == v for k, v in metadata_filter.items()):
                results.append(doc)
        
        return results[:top_k]
    
    def get_all_by_source(self, source: str) -> List[Document]:
        """Retorna todos os documentos de uma fonte"""
        return [self.documents[doc_id] for doc_id in self.index 
                if self.documents[doc_id].source == source]
    
    def export_index(self, filename: str):
        """Exporta índice para arquivo JSON"""
        data = {
            doc_id: {
                'content': doc.content,
                'metadata': doc.metadata,
                'timestamp': doc.timestamp,
                'source': doc.source
            }
            for doc_id, doc in self.documents.items()
        }
        
        Path(filename).write_text(json.dumps(data, ensure_ascii=False, indent=2))
        print(f"✅ Índice RAG exportado para: {filename}")


class RAGPipeline:
    """Pipeline RAG completo"""
    
    def __init__(self):
        """Inicializa o pipeline RAG"""
        self.vector_store = RAGVector()
        self.retrieval_history: List[Dict] = []
        print("✅ Pipeline RAG inicializado")
    
    def index_analysis_result(self, analysis_result):
        """Indexa resultado de análise de influenciador"""
        
        print(f"\n📑 INDEXANDO DADOS PARA RAG...")
        print("=" * 70)
        
        # 1. Indexar perfil
        profile_content = f"""
        Influenciador: {analysis_result.username}
        Followers: {analysis_result.followers:,}
        Posts analisados: {analysis_result.total_posts_analyzed}
        Comentários analisados: {analysis_result.total_comments_analyzed}
        Sentimento médio: {analysis_result.average_sentiment_score:.2f}
        Tendência: {analysis_result.sentiment_trend.direction.value}
        Marcas mencionadas: {', '.join(analysis_result.top_brands.keys())}
        Tópicos principais: {', '.join([t.name for t in analysis_result.top_topics[:5]])}
        """
        
        self.vector_store.add_document(
            doc_id=f"profile_{analysis_result.username}",
            content=profile_content,
            metadata={
                'username': analysis_result.username,
                'followers': analysis_result.followers,
                'type': 'profile'
            },
            source="profile"
        )
        
        print(f"✓ Perfil indexado")
        
        # 2. Indexar comentários
        for idx, comment in enumerate(analysis_result.processed_comments):
            self.vector_store.add_document(
                doc_id=f"comment_{idx}_{comment.comment_id}",
                content=comment.text,
                metadata={
                    'username': analysis_result.username,
                    'sentiment': comment.sentiment.sentiment.label.value,
                    'score': comment.sentiment.sentiment.score,
                    'author': comment.author_id,
                    'entities': [e.text for e in comment.semantic.entities],
                    'topics': [t.name for t in comment.semantic.topics]
                },
                source="comment"
            )
        
        print(f"✓ {len(analysis_result.processed_comments)} comentários indexados")
        
        # 3. Indexar insights agregados
        insights_content = f"""
        Distribuição de sentimentos:
        - Positivos: {analysis_result.sentiment_distribution.positive_percentage:.1f}%
        - Negativos: {analysis_result.sentiment_distribution.negative_percentage:.1f}%
        - Neutros: {analysis_result.sentiment_distribution.neutral_percentage:.1f}%
        
        Brands mencionadas: {json.dumps(analysis_result.top_brands, ensure_ascii=False)}
        Produtos mencionados: {json.dumps(analysis_result.top_products, ensure_ascii=False)}
        Keywords principais: {', '.join([kw.word for kw in analysis_result.top_keywords[:10]])}
        """
        
        self.vector_store.add_document(
            doc_id=f"insights_{analysis_result.username}",
            content=insights_content,
            metadata={
                'username': analysis_result.username,
                'type': 'insights',
                'timestamp': analysis_result.processing_timestamp
            },
            source="profile"
        )
        
        print(f"✓ Insights indexados")
        print(f"✅ Total de documentos: {len(self.vector_store.documents)}")
    
    def retrieve_context(self, query: str, top_k: int = 5) -> List[Tuple[Document, float]]:
        """
        Recupera contexto relevante para uma query
        
        Args:
            query: Query do usuário
            top_k: Número de resultados
            
        Returns:
            Lista de documentos relevantes com scores
        """
        
        print(f"\n🔍 RECUPERANDO CONTEXTO...")
        print(f"Query: {query}")
        
        results = self.vector_store.search_text(query, top_k=top_k)
        
        # Guardar no histórico
        self.retrieval_history.append({
            'query': query,
            'timestamp': datetime.now().isoformat(),
            'results_count': len(results)
        })
        
        return results
    
    def generate_insights(self, query: str, context_docs: List[Tuple[Document, float]]) -> str:
        """
        Gera insights baseado em documentos recuperados
        
        Args:
            query: Query original
            context_docs: Documentos relevantes recuperados
            
        Returns:
            String com insights gerados
        """
        
        if not context_docs:
            return "Nenhum documento relevante encontrado para a query."
        
        insight = f"""
📊 INSIGHTS GERADOS PARA: "{query}"

Documentos relevantes encontrados: {len(context_docs)}

CONTEXTO RECUPERADO:
-------------------
"""
        
        for doc, score in context_docs:
            insight += f"\n[Relevância: {score:.1%}] [{doc.source.upper()}]\n"
            insight += f"{doc.content[:200]}...\n"
            if doc.metadata:
                insight += f"Metadados: {json.dumps(doc.metadata, ensure_ascii=False)}\n"
        
        insight += """

ANÁLISE:
--------
Com base nos documentos recuperados:
- Os comentários mostram padrões de sentimento específicos
- Marcas e produtos principais foram identificados
- Tópicos relevantes emergem da análise semântica
- A tendência de sentimento pode ser usada para previsões futuras
"""
        
        return insight
    
    def query_influencer(self, username: str, question: str) -> Dict:
        """
        Query completa sobre um influenciador
        
        Args:
            username: Nome do influenciador
            question: Pergunta do usuário
            
        Returns:
            Dict com resposta e contexto
        """
        
        print(f"\n💬 PERGUNTA: {question}")
        print("=" * 70)
        
        # 1. Recuperar contexto
        context_docs = self.retrieve_context(
            query=f"{username} {question}",
            top_k=5
        )
        
        # 2. Gerar insights
        insights = self.generate_insights(question, context_docs)
        
        # 3. Retornar resposta estruturada
        response = {
            'question': question,
            'influencer': username,
            'context_documents': [
                {
                    'source': doc.source,
                    'relevance': score,
                    'content': doc.content[:200]
                }
                for doc, score in context_docs
            ],
            'insights': insights,
            'timestamp': datetime.now().isoformat()
        }
        
        return response
    
    def export_retrieval_log(self, filename: str):
        """Exporta log de recuperações"""
        Path(filename).write_text(json.dumps(self.retrieval_history, indent=2))
        print(f"✅ Log de recuperações exportado: {filename}")


class RAGQueryBuilder:
    """Construtor de queries RAG com templates"""
    
    @staticmethod
    def sentiment_analysis_query(username: str) -> str:
        return f"""
        Para o influenciador @{username}:
        - Qual é a distribuição de sentimentos nos comentários?
        - Qual é a tendência geral?
        - Como os sentimentos variam por tipo de post?
        """
    
    @staticmethod
    def brand_affinity_query(username: str, brand: str) -> str:
        return f"""
        Para o influenciador @{username}:
        - Como é a relação com a marca {brand}?
        - Qual é o sentimento dos comentários que mencionam {brand}?
        - Qual é a frequência de menções?
        """
    
    @staticmethod
    def topic_analysis_query(username: str, topic: str) -> str:
        return f"""
        Para o influenciador @{username}:
        - Qual é o engajamento em posts sobre {topic}?
        - Qual é o sentimento em relação a {topic}?
        - Quais são as palavras-chave associadas?
        """


if __name__ == "__main__":
    print("✅ Módulo RAG carregado e pronto")
