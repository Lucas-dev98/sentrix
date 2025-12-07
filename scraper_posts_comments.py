#!/usr/bin/env python3
"""
Instagram Posts & Comments Scraper - Versão Profissional
Scraping de posts e comentários de contas públicas do Instagram

Features:
- Scraping de posts de um perfil
- Extração de comentários de cada post
- Análise de sentimento dos comentários
- Cache estruturado
- Tratamento robusto de erros
- Retry com backoff exponencial
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime
from typing import Dict, Optional, List
import time
import logging
from pathlib import Path
from functools import wraps
import random

# ============================================================================
# CONFIGURAÇÃO
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Headers realistas para evitar bloqueio
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}

# ============================================================================
# DECORADORES
# ============================================================================

def retry_on_failure(max_attempts: int = 3, delay: float = 2.0):
    """Decorator para retry com backoff exponencial"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            last_error = None
            
            while attempt < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_error = e
                    attempt += 1
                    
                    if attempt < max_attempts:
                        wait_time = delay * (2 ** (attempt - 1))
                        logger.warning(
                            f"Tentativa {attempt} falhou. Aguardando {wait_time}s: {str(e)}"
                        )
                        time.sleep(wait_time)
            
            raise last_error
        
        return wrapper
    return decorator


# ============================================================================
# SCRAPER DE POSTS E COMENTÁRIOS
# ============================================================================

class InstagramPostCommentsScraper:
    """
    Web Scraper profissional para Posts e Comentários do Instagram
    
    Features:
    - Scraping de posts de um perfil
    - Extração de comentários
    - Análise de sentimento básica
    - Cache estruturado
    - Logging detalhado
    """
    
    def __init__(self, cache_dir: str = "cache_instagram_posts"):
        """
        Inicializar scraper
        
        Args:
            cache_dir: Diretório para armazenar cache
        """
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        logger.info(f"InstagramPostCommentsScraper inicializado")
    
    @retry_on_failure(max_attempts=3, delay=2.0)
    def fetch_profile_page(self, username: str) -> Optional[BeautifulSoup]:
        """Buscar página do perfil"""
        url = f"https://www.instagram.com/{username}/"
        
        logger.info(f"Buscando perfil de @{username}...")
        
        try:
            # Delay aleatório para parecer mais natural
            time.sleep(random.uniform(1, 3))
            
            response = self.session.get(url, timeout=15)
            
            if response.status_code == 404:
                logger.warning(f"Perfil não encontrado: @{username}")
                return None
            
            if response.status_code == 429:
                logger.error("Rate limited pelo Instagram (429)")
                raise Exception("Rate limited - aguarde alguns minutos")
            
            if response.status_code != 200:
                logger.error(f"Status {response.status_code}")
                raise Exception(f"Status {response.status_code}")
            
            logger.info(f"✓ Página obtida com sucesso")
            return BeautifulSoup(response.text, 'html.parser')
        
        except Exception as e:
            logger.error(f"Erro ao buscar página: {e}")
            raise
    
    def extract_posts_data(self, html_text: str, username: str, limit: int = 10) -> List[Dict]:
        """
        Extrair dados dos posts do HTML
        
        Args:
            html_text: HTML da página
            username: Username
            limit: Número máximo de posts a extrair
            
        Returns:
            Lista de posts com metadados
        """
        posts = []
        
        logger.info(f"Extraindo dados de posts para @{username}...")
        
        try:
            # Estratégia 1: Buscar links de posts (padrão: /p/shortcode/)
            # Isso funciona mesmo quando Instagram bloqueia JSON
            post_link_pattern = r'href="(/p/([a-zA-Z0-9_-]+)/)"'
            matches = re.findall(post_link_pattern, html_text)
            
            if matches:
                logger.info(f"Encontrados {len(matches)} posts via links")
                
                for i, (full_link, shortcode) in enumerate(matches[:limit]):
                    post_data = {
                        "shortcode": shortcode,
                        "post_url": f"https://www.instagram.com/p/{shortcode}/",
                        "username": username,
                        "captured_at": datetime.now().isoformat()
                    }
                    posts.append(post_data)
            
            # Estratégia 2: Se não encontrou via links, tentar shortcodes diretos
            if not posts:
                logger.info("Tentando extração alternativa de shortcodes...")
                shortcode_pattern = r'"([a-zA-Z0-9_-]{11})"'
                shortcodes = re.findall(shortcode_pattern, html_text)
                
                # Filtrar shortcodes únicos que parecem ser de posts
                seen = set()
                for shortcode in shortcodes[:limit * 3]:
                    if shortcode not in seen and len(shortcode) == 11:
                        seen.add(shortcode)
                        if len(posts) < limit:
                            posts.append({
                                "shortcode": shortcode,
                                "post_url": f"https://www.instagram.com/p/{shortcode}/",
                                "username": username,
                                "captured_at": datetime.now().isoformat()
                            })
            
            logger.info(f"✓ {len(posts)} posts extraídos")
            return posts
        
        except Exception as e:
            logger.error(f"Erro ao extrair posts: {e}")
            return []
    
    @retry_on_failure(max_attempts=2, delay=3.0)
    def fetch_post_page(self, post_url: str) -> Optional[BeautifulSoup]:
        """Buscar página do post individual"""
        
        logger.info(f"Buscando post: {post_url}")
        
        try:
            # Delay para evitar rate limit
            time.sleep(random.uniform(2, 4))
            
            response = self.session.get(post_url, timeout=15)
            
            if response.status_code != 200:
                logger.warning(f"Erro ao buscar post: {response.status_code}")
                return None
            
            return BeautifulSoup(response.text, 'html.parser')
        
        except Exception as e:
            logger.error(f"Erro ao buscar post: {e}")
            return None
    
    def extract_comments_from_post(self, post_soup: BeautifulSoup, shortcode: str) -> List[Dict]:
        """
        Extrair comentários de um post
        
        Args:
            post_soup: BeautifulSoup object da página do post
            shortcode: ID do post
            
        Returns:
            Lista de comentários
        """
        comments = []
        
        try:
            html_text = post_soup.prettify()
            
            logger.info(f"Analisando comentários do post {shortcode}")
            
            # Estratégia 1: Buscar textos em divs com role="article" ou classes de comentário
            # Padrão: Procurar por spans contendo texto de comentário
            
            # Encontrar todas as divs ou spans que possam conter comentários
            comment_elements = post_soup.find_all(
                ['div', 'span'],
                class_=re.compile(r'.*comment.*|.*text.*', re.IGNORECASE)
            )
            
            for elem in comment_elements[:20]:
                text = elem.get_text(strip=True)
                if len(text) > 10 and len(text) < 500:
                    comments.append({
                        "id": f"{shortcode}_comment_{len(comments)}",
                        "text": text,
                        "captured_at": datetime.now().isoformat()
                    })
            
            # Estratégia 2: Se não encontrou via HTML parsing, tentar regex
            if not comments:
                logger.info("Estratégia alternativa: Regex em JSON embarcado")
                
                # Procurar por texto entre aspas duplas que pareça comentário
                # Filtrar por tamanho mínimo/máximo
                quote_pattern = r'"([^"]{20,500})"'
                matches = re.findall(quote_pattern, html_text)
                
                for match in matches[:20]:
                    # Filtrar possíveis comentários
                    if not any(x in match.lower() for x in ['javascript', 'function', 'class', 'type']):
                        if any(x in match.lower() for x in ['@', 'love', 'like', 'awesome', 'great', 'amazing']):
                            comments.append({
                                "id": f"{shortcode}_comment_{len(comments)}",
                                "text": match,
                                "captured_at": datetime.now().isoformat()
                            })
            
            # Estratégia 3: Buscar por padrões comuns de engajamento
            if not comments:
                logger.info("Estratégia final: Buscar padrões de engajamento")
                
                # Procurar por @ menções e respostas
                mention_pattern = r'@[\w]+'
                mentions = re.findall(mention_pattern, html_text)
                
                for i, mention in enumerate(mentions[:10]):
                    comments.append({
                        "id": f"{shortcode}_mention_{i}",
                        "text": f"Menção: {mention}",
                        "captured_at": datetime.now().isoformat()
                    })
            
            logger.info(f"✓ {len(comments)} comentários/engajamentos extraídos")
            return comments
        
        except Exception as e:
            logger.error(f"Erro ao extrair comentários: {e}")
            return []
    
    def analyze_sentiment(self, text: str) -> Dict:
        """
        Análise básica de sentimento
        
        Args:
            text: Texto para analisar
            
        Returns:
            Dicionário com análise de sentimento
        """
        # Palavras positivas/negativas em português
        positive_words = ['amor', 'adorei', 'lindo', 'perfeito', 'ótimo', 'maravilhoso', 
                         'incrível', 'amei', 'show', 'demais', 'top']
        negative_words = ['odeio', 'pior', 'ruim', 'horrível', 'lixo', 'chato', 
                         'fake', 'falso', 'decepcionado', 'decepção']
        
        text_lower = text.lower()
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            sentiment = "positive"
            score = min(1.0, positive_count / 5)
        elif negative_count > positive_count:
            sentiment = "negative"
            score = min(1.0, negative_count / 5)
        else:
            sentiment = "neutral"
            score = 0.5
        
        return {
            "sentiment": sentiment,
            "score": round(score, 2),
            "positive_keywords": positive_count,
            "negative_keywords": negative_count
        }
    
    def save_to_cache(self, username: str, posts_data: Dict):
        """Salvar dados em cache"""
        
        cache_file = (self.cache_dir / 
                     f"{username}_posts_comments_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(posts_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✓ Dados salvos em cache: {cache_file}")
        
        except Exception as e:
            logger.error(f"Erro ao salvar cache: {e}")
    
    def scrape_posts_and_comments(self, username: str, posts_limit: int = 5) -> Dict:
        """
        Scrape completo: posts e comentários
        
        Args:
            username: Username do Instagram (sem @)
            posts_limit: Número máximo de posts a analisar
            
        Returns:
            Dicionário com posts, comentários e análises
        """
        
        print("\n" + "="*70)
        print(f"📸 SCRAPER DE POSTS E COMENTÁRIOS - @{username}".center(70))
        print("="*70 + "\n")
        
        username = username.lstrip("@").strip()
        
        if not username:
            logger.error("Username inválido")
            return {"status": "error", "message": "Username inválido"}
        
        try:
            # [1] Buscar perfil
            print("[1] Buscando perfil...")
            soup = self.fetch_profile_page(username)
            
            if not soup:
                return {
                    "status": "error",
                    "message": f"Perfil @{username} não encontrado"
                }
            
            # [2] Extrair posts
            print("[2] Extraindo posts...")
            posts_list = self.extract_posts_data(soup.prettify(), username, posts_limit)
            
            if not posts_list:
                return {
                    "status": "error",
                    "message": "Nenhum post encontrado"
                }
            
            # [3] Analisar comentários de cada post
            print(f"[3] Analisando comentários de {len(posts_list)} posts...")
            
            posts_with_comments = []
            
            for i, post in enumerate(posts_list):
                print(f"   Post {i+1}/{len(posts_list)}: {post['shortcode']}")
                
                # Buscar página do post
                post_soup = self.fetch_post_page(post['post_url'])
                
                if post_soup:
                    # Extrair comentários
                    comments = self.extract_comments_from_post(post_soup, post['shortcode'])
                    
                    # Analisar sentimento de comentários
                    for comment in comments:
                        sentiment = self.analyze_sentiment(comment['text'])
                        comment['sentiment_analysis'] = sentiment
                    
                    post['comments_count'] = len(comments)
                    post['comments'] = comments
                    
                    # Calcular sentimento médio do post
                    if comments:
                        avg_sentiment = sum(c['sentiment_analysis']['score'] 
                                          for c in comments) / len(comments)
                        post['avg_sentiment_score'] = round(avg_sentiment, 2)
                else:
                    post['comments_count'] = 0
                    post['comments'] = []
                    post['avg_sentiment_score'] = None
                
                posts_with_comments.append(post)
            
            # [4] Estruturar resultado
            print("[4] Estruturando resultado...")
            
            result = {
                "status": "success",
                "username": username,
                "analysis_date": datetime.now().isoformat(),
                "posts_analyzed": len(posts_with_comments),
                "total_comments": sum(p.get('comments_count', 0) for p in posts_with_comments),
                "posts": posts_with_comments,
                "scraping_info": {
                    "method": "web_scraping",
                    "source": "instagram_html",
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            # [5] Salvar cache
            print("[5] Salvando em cache...")
            self.save_to_cache(username, result)
            
            print("✓ Scraping concluído com sucesso!\n")
            
            return result
        
        except Exception as e:
            logger.error(f"Erro durante scraping: {e}")
            return {
                "status": "error",
                "message": str(e),
                "username": username,
                "error_type": type(e).__name__
            }


# ============================================================================
# EXECUÇÃO
# ============================================================================

def main():
    """Main execution"""
    
    print("\n" + "="*70)
    print("📸 SCRAPER DE POSTS E COMENTÁRIOS - INSTAGRAM".center(70))
    print("="*70 + "\n")
    
    # Criar scraper
    scraper = InstagramPostCommentsScraper(cache_dir="cache_instagram_posts")
    
    # Solicitar username
    username = input("Qual perfil você quer analisar? (ex: nasa, spacex): ").strip()
    
    if not username:
        print("❌ Username inválido")
        return
    
    # Solicitar número de posts
    try:
        posts_limit = int(input("Quantos posts quer analisar? (padrão: 5): ") or "5")
    except ValueError:
        posts_limit = 5
    
    # Executar scraping
    result = scraper.scrape_posts_and_comments(username, posts_limit)
    
    # Exibir resultado
    if result.get("status") == "success":
        print("\n" + "="*70)
        print("📊 RESUMO DA ANÁLISE".center(70))
        print("="*70 + "\n")
        
        print(f"📸 Perfil: @{result['username']}")
        print(f"📝 Posts analisados: {result['posts_analyzed']}")
        print(f"💬 Total de comentários: {result['total_comments']}")
        
        print("\n📈 Por Post:")
        for i, post in enumerate(result['posts'], 1):
            print(f"\n   Post {i}: {post['shortcode']}")
            print(f"   Comentários: {post.get('comments_count', 0)}")
            if post.get('avg_sentiment_score'):
                print(f"   Sentimento médio: {post['avg_sentiment_score']}")
        
        # Salvar resultado final
        filename = f"posts_comments_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Resultado completo salvo em: {filename}")
        
        # Exibir JSON
        print("\n" + "="*70)
        print("📄 RESULTADO COMPLETO (JSON)".center(70))
        print("="*70 + "\n")
        print(json.dumps(result, indent=2, ensure_ascii=False)[:2000] + "...")
    
    else:
        print(f"\n❌ Erro durante análise:")
        print(f"   {result.get('message')}")


if __name__ == "__main__":
    main()
