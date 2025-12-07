"""
RDF/Semantic Web Module
Cria ontologia e representação em RDF para dados de influenciadores
"""

from rdflib import Graph, Namespace, RDF, RDFS, Literal, URIRef
from rdflib.namespace import FOAF, XSD
from typing import Optional, Dict, List
from pathlib import Path
import json


class InfluencerOntology:
    """Cria e gerencia ontologia RDF para influenciadores"""
    
    def __init__(self):
        """Inicializa o grafo RDF"""
        self.g = Graph()
        self._setup_namespaces()
        self._create_ontology()
    
    def _setup_namespaces(self):
        """Define namespaces"""
        self.SENTRIX = Namespace("http://sentrix.ai/ontology/")
        self.INFLUENCER = Namespace("http://sentrix.ai/influencer/")
        self.SENTIMENT = Namespace("http://sentrix.ai/sentiment/")
        self.POST = Namespace("http://sentrix.ai/post/")
        self.COMMENT = Namespace("http://sentrix.ai/comment/")
        
        self.g.bind("sentrix", self.SENTRIX)
        self.g.bind("influencer", self.INFLUENCER)
        self.g.bind("sentiment", self.SENTIMENT)
        self.g.bind("post", self.POST)
        self.g.bind("comment", self.COMMENT)
        self.g.bind("foaf", FOAF)
    
    def _create_ontology(self):
        """Define classes e propriedades da ontologia"""
        
        # Classes
        self.g.add((self.SENTRIX.Influencer, RDF.type, RDFS.Class))
        self.g.add((self.SENTRIX.Post, RDF.type, RDFS.Class))
        self.g.add((self.SENTRIX.Comment, RDF.type, RDFS.Class))
        self.g.add((self.SENTRIX.Sentiment, RDF.type, RDFS.Class))
        self.g.add((self.SENTRIX.Entity, RDF.type, RDFS.Class))
        self.g.add((self.SENTRIX.Topic, RDF.type, RDFS.Class))
        self.g.add((self.SENTRIX.Keyword, RDF.type, RDFS.Class))
        
        # Propriedades de Influenciador
        self.g.add((self.SENTRIX.hasUsername, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasFollowers, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasFollowing, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.isVerified, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasBio, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.createdPost, RDF.type, RDF.Property))
        
        # Propriedades de Post
        self.g.add((self.SENTRIX.hasCaption, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasLikes, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasCommentCount, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasTimestamp, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasComment, RDF.type, RDF.Property))
        
        # Propriedades de Comment
        self.g.add((self.SENTRIX.hasText, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasAuthor, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasSentiment, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasSentimentScore, RDF.type, RDF.Property))
        
        # Propriedades de Sentimento
        self.g.add((self.SENTRIX.hasLabel, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasConfidence, RDF.type, RDF.Property))
        
        # Propriedades de Entidade
        self.g.add((self.SENTRIX.mentionsBrand, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.mentionsProduct, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasTopic, RDF.type, RDF.Property))
        self.g.add((self.SENTRIX.hasKeyword, RDF.type, RDF.Property))
    
    def add_influencer(self, username: str, followers: int, following: int, 
                      bio: str, is_verified: bool) -> URIRef:
        """Adiciona influenciador ao grafo RDF"""
        
        influencer_uri = self.INFLUENCER[username]
        
        self.g.add((influencer_uri, RDF.type, self.SENTRIX.Influencer))
        self.g.add((influencer_uri, self.SENTRIX.hasUsername, Literal(username)))
        self.g.add((influencer_uri, self.SENTRIX.hasFollowers, Literal(followers, datatype=XSD.integer)))
        self.g.add((influencer_uri, self.SENTRIX.hasFollowing, Literal(following, datatype=XSD.integer)))
        self.g.add((influencer_uri, self.SENTRIX.hasBio, Literal(bio)))
        self.g.add((influencer_uri, self.SENTRIX.isVerified, Literal(is_verified, datatype=XSD.boolean)))
        
        return influencer_uri
    
    def add_post(self, influencer_uri: URIRef, post_id: str, caption: str, 
                likes: int, comments_count: int, timestamp: str) -> URIRef:
        """Adiciona post ao grafo RDF"""
        
        post_uri = self.POST[post_id]
        
        self.g.add((post_uri, RDF.type, self.SENTRIX.Post))
        self.g.add((post_uri, self.SENTRIX.hasCaption, Literal(caption)))
        self.g.add((post_uri, self.SENTRIX.hasLikes, Literal(likes, datatype=XSD.integer)))
        self.g.add((post_uri, self.SENTRIX.hasCommentCount, Literal(comments_count, datatype=XSD.integer)))
        self.g.add((post_uri, self.SENTRIX.hasTimestamp, Literal(timestamp, datatype=XSD.dateTime)))
        
        # Link post to influencer
        self.g.add((influencer_uri, self.SENTRIX.createdPost, post_uri))
        
        return post_uri
    
    def add_comment(self, post_uri: URIRef, comment_id: str, text: str, 
                   author: str, sentiment_label: str, sentiment_score: float,
                   confidence: float) -> URIRef:
        """Adiciona comentário ao grafo RDF"""
        
        comment_uri = self.COMMENT[comment_id]
        sentiment_uri = self.SENTIMENT[f"{comment_id}_sentiment"]
        
        # Comment
        self.g.add((comment_uri, RDF.type, self.SENTRIX.Comment))
        self.g.add((comment_uri, self.SENTRIX.hasText, Literal(text)))
        self.g.add((comment_uri, self.SENTRIX.hasAuthor, Literal(author)))
        self.g.add((comment_uri, self.SENTRIX.hasSentiment, sentiment_uri))
        
        # Sentiment
        self.g.add((sentiment_uri, RDF.type, self.SENTRIX.Sentiment))
        self.g.add((sentiment_uri, self.SENTRIX.hasLabel, Literal(sentiment_label)))
        self.g.add((sentiment_uri, self.SENTRIX.hasSentimentScore, Literal(sentiment_score, datatype=XSD.float)))
        self.g.add((sentiment_uri, self.SENTRIX.hasConfidence, Literal(confidence, datatype=XSD.float)))
        
        # Link comment to post
        self.g.add((post_uri, self.SENTRIX.hasComment, comment_uri))
        
        return comment_uri
    
    def add_entity(self, uri: URIRef, entity_type: str, entity_name: str):
        """Adiciona entidade nomeada ao grafo"""
        
        if entity_type == "BRAND":
            self.g.add((uri, self.SENTRIX.mentionsBrand, Literal(entity_name)))
        elif entity_type == "PRODUCT":
            self.g.add((uri, self.SENTRIX.mentionsProduct, Literal(entity_name)))
    
    def add_topic(self, uri: URIRef, topic_name: str, score: float):
        """Adiciona tópico ao grafo"""
        topic_uri = self.SENTIMENT[f"topic_{topic_name}_{score}"]
        self.g.add((topic_uri, RDF.type, self.SENTRIX.Topic))
        self.g.add((topic_uri, RDFS.label, Literal(topic_name)))
        self.g.add((topic_uri, self.SENTRIX.hasSentimentScore, Literal(score, datatype=XSD.float)))
        self.g.add((uri, self.SENTRIX.hasTopic, topic_uri))
    
    def add_keyword(self, uri: URIRef, keyword: str, frequency: int):
        """Adiciona keyword ao grafo"""
        kw_uri = self.SENTIMENT[f"keyword_{keyword}_{frequency}"]
        self.g.add((kw_uri, RDF.type, self.SENTRIX.Keyword))
        self.g.add((kw_uri, RDFS.label, Literal(keyword)))
        self.g.add((kw_uri, self.SENTRIX.hasCommentCount, Literal(frequency, datatype=XSD.integer)))
        self.g.add((uri, self.SENTRIX.hasKeyword, kw_uri))
    
    def query_sparql(self, query: str) -> List:
        """Executa query SPARQL"""
        results = self.g.query(query)
        return list(results)
    
    def export_rdf(self, format: str = "turtle", filename: Optional[str] = None) -> str:
        """
        Exporta grafo RDF
        
        Args:
            format: "turtle", "xml", "json-ld"
            filename: Se fornecido, salva em arquivo
            
        Returns:
            String RDF no formato especificado
        """
        rdf_str = self.g.serialize(format=format)
        
        if filename:
            Path(filename).write_text(rdf_str)
            print(f"✅ RDF exportado para: {filename}")
        
        return rdf_str
    
    def export_json_ld(self, filename: Optional[str] = None) -> Dict:
        """Exporta como JSON-LD"""
        json_ld = json.loads(self.g.serialize(format="json-ld"))
        
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(json_ld, f, ensure_ascii=False, indent=2)
            print(f"✅ JSON-LD exportado para: {filename}")
        
        return json_ld
    
    def get_statistics(self) -> Dict:
        """Retorna estatísticas do grafo"""
        return {
            'triples': len(self.g),
            'subjects': len(set(s for s, p, o in self.g)),
            'predicates': len(set(p for s, p, o in self.g)),
            'objects': len(set(o for s, p, o in self.g))
        }


class SemanticWebBuilder:
    """Constrói web semântica a partir de dados de análise"""
    
    def __init__(self):
        self.ontology = InfluencerOntology()
    
    def build_from_analysis(self, analysis_result) -> InfluencerOntology:
        """
        Constrói ontologia RDF a partir de resultado de análise
        
        Args:
            analysis_result: InfluencerAnalysisResult com dados de influenciador
            
        Returns:
            InfluencerOntology preenchida
        """
        
        print(f"\n🔗 CONSTRUINDO WEB SEMÂNTICA RDF...")
        print("=" * 70)
        
        # 1. Adicionar influenciador
        print(f"📌 Adicionando influenciador: @{analysis_result.username}")
        influencer_uri = self.ontology.add_influencer(
            username=analysis_result.username,
            followers=analysis_result.followers,
            following=0,  # Não temos esse dado
            bio="Influenciador analisado",
            is_verified=False
        )
        
        # 2. Adicionar posts e comentários
        total_posts = 0
        total_comments = 0
        
        for processed_comment in analysis_result.processed_comments:
            # Adicionar post (simulado com post_id)
            post_uri = self.ontology.add_post(
                influencer_uri=influencer_uri,
                post_id=processed_comment.source_post_id,
                caption=processed_comment.text[:100],
                likes=0,
                comments_count=1,
                timestamp="2025-12-06T00:00:00Z"
            )
            total_posts += 1
            
            # Adicionar comentário
            comment_uri = self.ontology.add_comment(
                post_uri=post_uri,
                comment_id=processed_comment.comment_id,
                text=processed_comment.text,
                author=processed_comment.author_id,
                sentiment_label=processed_comment.sentiment.sentiment.label.value,
                sentiment_score=processed_comment.sentiment.sentiment.score,
                confidence=processed_comment.sentiment.sentiment.confidence
            )
            total_comments += 1
            
            # Adicionar entidades
            for entity in processed_comment.semantic.entities:
                self.ontology.add_entity(
                    uri=comment_uri,
                    entity_type=entity.label,
                    entity_name=entity.text
                )
            
            # Adicionar tópicos
            for topic in processed_comment.semantic.topics:
                self.ontology.add_topic(
                    uri=comment_uri,
                    topic_name=topic.name,
                    score=topic.score
                )
            
            # Adicionar keywords
            for kw in processed_comment.semantic.keywords:
                self.ontology.add_keyword(
                    uri=comment_uri,
                    keyword=kw.word,
                    frequency=kw.frequency
                )
        
        print(f"✅ Web semântica construída:")
        print(f"   • Posts: {total_posts}")
        print(f"   • Comentários: {total_comments}")
        print(f"   • Triples RDF: {len(self.ontology.g)}")
        
        return self.ontology
    
    def query_influencer_sentiments(self) -> List:
        """Query SPARQL: Todos os sentimentos do influenciador"""
        query = """
        PREFIX sentrix: <http://sentrix.ai/ontology/>
        PREFIX sentiment: <http://sentrix.ai/sentiment/>
        
        SELECT ?comment ?sentiment ?score ?confidence
        WHERE {
            ?comment a sentrix:Comment .
            ?comment sentrix:hasSentiment ?sentiment .
            ?sentiment sentrix:hasLabel ?sentiment .
            ?sentiment sentrix:hasSentimentScore ?score .
            ?sentiment sentrix:hasConfidence ?confidence .
        }
        """
        return self.ontology.query_sparql(query)
    
    def query_mentioned_brands(self) -> List:
        """Query SPARQL: Marcas mencionadas"""
        query = """
        PREFIX sentrix: <http://sentrix.ai/ontology/>
        
        SELECT ?brand (COUNT(?brand) as ?mentions)
        WHERE {
            ?comment a sentrix:Comment .
            ?comment sentrix:mentionsBrand ?brand .
        }
        GROUP BY ?brand
        ORDER BY DESC(?mentions)
        """
        return self.ontology.query_sparql(query)
    
    def query_topics_by_sentiment(self, sentiment: str = "positive") -> List:
        """Query SPARQL: Tópicos por sentimento"""
        query = f"""
        PREFIX sentrix: <http://sentrix.ai/ontology/>
        
        SELECT ?topic ?score
        WHERE {{
            ?comment a sentrix:Comment .
            ?comment sentrix:hasSentiment ?sentiment .
            ?sentiment sentrix:hasLabel "{sentiment}" .
            ?comment sentrix:hasTopic ?topicNode .
            ?topicNode rdfs:label ?topic .
            ?topicNode sentrix:hasSentimentScore ?score .
        }}
        ORDER BY DESC(?score)
        """
        return self.ontology.query_sparql(query)


if __name__ == "__main__":
    print("✅ Módulo RDF/Web Semântica carregado")
