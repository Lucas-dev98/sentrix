#!/usr/bin/env python3
"""
Instagram Web Scraper - Versão Profissional
Scraping de contas públicas do Instagram com tratamento robusto de erros
Padrão: Similar ao ICLearningWebScreating mas para Instagram

Baseado em:
- BeautifulSoup para parsing HTML
- Requests para HTTP
- JSON para estrutura de dados
- Tratamento de cache e retry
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

# ============================================================================
# CONFIGURAÇÃO
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Headers para evitar bloqueio
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}

SELETORES = {
    'username': ['h2 span', '.x1 span'],
    'followers': ['.-cx-1h68llh', '[aria-label*="seguidores"]'],
    'bio': ['.x1qvk3xz', '.x193iq5w'],
    'posts_count': ['[aria-label*="posts"]', '.x1qvk3xz'],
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
                            f"Tentativa {attempt} falhou. Aguardando {wait_time}s "
                            f"antes de retry: {str(e)}"
                        )
                        time.sleep(wait_time)
            
            raise last_error
        
        return wrapper
    return decorator


# ============================================================================
# SCRAPER PRINCIPAL
# ============================================================================

class InstagramWebScraper:
    """
    Web Scraper profissional para Instagram
    
    Features:
    - Scraping de contas públicas
    - Tratamento robusto de erros
    - Retry com backoff exponencial
    - Cache local
    - JSON estruturado
    - Logging detalhado
    """
    
    def __init__(self, cache_dir: str = "cache_instagram"):
        """
        Inicializar scraper
        
        Args:
            cache_dir: Diretório para armazenar cache
        """
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.seletores = SELETORES
        
        logger.info(f"InstagramWebScraper inicializado com cache em {cache_dir}")
    
    @retry_on_failure(max_attempts=3, delay=2.0)
    def fetch_profile_page(self, username: str) -> Optional[BeautifulSoup]:
        """
        Buscar página do perfil do Instagram
        
        Args:
            username: Username sem @
            
        Returns:
            BeautifulSoup object ou None
        """
        url = f"https://www.instagram.com/{username}/"
        
        logger.info(f"Buscando perfil de @{username}...")
        
        try:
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
            
            logger.info(f"✓ Página obtida com sucesso (tamanho: {len(response.text)} bytes)")
            return BeautifulSoup(response.text, 'html.parser')
        
        except requests.exceptions.Timeout:
            logger.error("Timeout ao buscar página")
            raise Exception("Timeout - Instagram não respondeu a tempo")
        
        except Exception as e:
            logger.error(f"Erro ao buscar página: {e}")
            raise
    
    def extract_json_data(self, soup: BeautifulSoup) -> Optional[Dict]:
        """
        Extrair dados JSON embutidos na página
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Dicionário com dados ou None
        """
        try:
            # Instagram coloca dados em tags script com type=application/ld+json
            scripts = soup.find_all('script', {'type': 'application/ld+json'})
            
            logger.info(f"Encontradas {len(scripts)} tags script com JSON")
            
            for script in scripts:
                try:
                    data = json.loads(script.string)
                    
                    if isinstance(data, dict) and data.get('@type') == 'Person':
                        logger.info("✓ Dados JSON estruturados encontrados")
                        return data
                    
                except (json.JSONDecodeError, TypeError):
                    continue
            
            return None
        
        except Exception as e:
            logger.warning(f"Erro ao extrair JSON: {e}")
            return None
    
    def extract_via_regex(self, html_text: str) -> Dict:
        """
        Extrair dados via regex (fallback)
        
        Args:
            html_text: HTML da página
            
        Returns:
            Dicionário com dados extraídos
        """
        data = {}
        
        # Padrões de regex para Instagram
        patterns = {
            'followers': [
                r'"edge_followed_by":\s*{\s*"count":\s*(\d+)',
                r'"follower_count":\s*(\d+)',
            ],
            'following': [
                r'"edge_follow":\s*{\s*"count":\s*(\d+)',
                r'"following_count":\s*(\d+)',
            ],
            'posts': [
                r'"edge_owner_to_timeline_media":\s*{\s*"count":\s*(\d+)',
                r'"posts_count":\s*(\d+)',
                r'"media_count":\s*(\d+)',
            ],
            'username': [
                r'"username":"([^"]+)"',
            ],
            'full_name': [
                r'"full_name":"([^"]*)"',
            ],
            'biography': [
                r'"biography":"([^"]*)"',
            ],
            'is_verified': [
                r'"is_verified":(true|false)',
            ],
        }
        
        logger.info("Extraindo dados via regex...")
        
        for field, pattern_list in patterns.items():
            for pattern in pattern_list:
                match = re.search(pattern, html_text)
                
                if match:
                    value = match.group(1)
                    
                    # Converter tipos
                    if field == 'is_verified':
                        data[field] = value == 'true'
                    elif field in ['followers', 'following', 'posts']:
                        data[field] = int(value)
                    else:
                        data[field] = value
                    
                    logger.debug(f"  ✓ {field}: {data[field]}")
                    break
        
        return data
    
    def parse_profile(self, soup: BeautifulSoup, username: str) -> Dict:
        """
        Parse completo do perfil
        
        Args:
            soup: BeautifulSoup object
            username: Username
            
        Returns:
            Dicionário com dados do perfil
        """
        logger.info(f"[PARSE] Analisando perfil de @{username}...")
        
        # Tentar JSON estruturado primeiro
        json_data = self.extract_json_data(soup)
        if json_data:
            profile = {
                "username": username,
                "name": json_data.get("name"),
                "bio": json_data.get("description"),
                "profile_picture": json_data.get("image"),
                "source": "json_structured"
            }
            logger.info("✓ Dados extraídos de JSON estruturado")
            return profile
        
        # Fallback: regex
        logger.info("JSON estruturado não encontrado, usando regex...")
        regex_data = self.extract_via_regex(soup.prettify())
        
        profile = {
            "username": regex_data.get("username", username),
            "full_name": regex_data.get("full_name"),
            "bio": regex_data.get("biography"),
            "followers": regex_data.get("followers"),
            "following": regex_data.get("following"),
            "posts": regex_data.get("posts"),
            "verified": regex_data.get("is_verified", False),
            "source": "regex_fallback"
        }
        
        logger.info(f"✓ Dados extraídos via regex")
        return profile
    
    def save_to_cache(self, username: str, data: Dict):
        """
        Salvar dados em cache
        
        Args:
            username: Username
            data: Dados do perfil
        """
        cache_file = self.cache_dir / f"{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✓ Dados salvos em cache: {cache_file}")
        
        except Exception as e:
            logger.error(f"Erro ao salvar cache: {e}")
    
    def classify_account(self, followers: Optional[int]) -> str:
        """Classificar tipo de influenciador"""
        if not followers:
            return "❓ Dados indisponíveis"
        
        if followers >= 1000000:
            return "🔥 Mega Influencer (1M+)"
        elif followers >= 100000:
            return "⭐ Macro Influencer (100K+)"
        elif followers >= 10000:
            return "📈 Mid-tier Influencer (10K+)"
        elif followers >= 1000:
            return "🎯 Micro Influencer (1K+)"
        else:
            return "👥 Nano Influencer (<1K)"
    
    def scrape_profile(self, username: str) -> Dict:
        """
        Scrape completo de um perfil
        
        Args:
            username: Username do Instagram (sem @)
            
        Returns:
            Dicionário com dados do perfil
        """
        print("\n" + "="*70)
        print(f"📊 WEB SCRAPER - INSTAGRAM @{username}".center(70))
        print("="*70 + "\n")
        
        username = username.lstrip("@").strip()
        
        # Validação
        if not username:
            logger.error("Username inválido")
            return {"status": "error", "message": "Username inválido"}
        
        try:
            # [1] Buscar página
            print("[1] Buscando página do perfil...")
            soup = self.fetch_profile_page(username)
            
            if not soup:
                return {
                    "status": "error",
                    "message": f"Perfil @{username} não encontrado"
                }
            
            # [2] Parse dos dados
            print("[2] Analisando conteúdo da página...")
            profile_data = self.parse_profile(soup, username)
            
            # [3] Estruturar resultado
            print("[3] Estruturando resultado...")
            result = {
                "status": "success",
                "username": profile_data.get("username"),
                "analysis_date": datetime.now().isoformat(),
                "profile": {
                    "name": profile_data.get("full_name"),
                    "bio": profile_data.get("bio"),
                    "verified": profile_data.get("verified"),
                    "profile_picture": profile_data.get("profile_picture")
                },
                "metrics": {
                    "followers": profile_data.get("followers"),
                    "following": profile_data.get("following"),
                    "posts": profile_data.get("posts"),
                    "engagement_type": self.classify_account(profile_data.get("followers"))
                },
                "scraping_info": {
                    "method": "web_scraping",
                    "source": profile_data.get("source"),
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            # [4] Salvar cache
            print("[4] Salvando em cache...")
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
    print("🌐 WEB SCRAPER INSTAGRAM - VERSÃO PROFISSIONAL".center(70))
    print("="*70 + "\n")
    
    # Criar scraper
    scraper = InstagramWebScraper(cache_dir="cache_instagram")
    
    # Solicitar username
    username = input("Qual perfil você quer fazer scraping? (ex: instagram, elonmusk): ").strip()
    
    if not username:
        print("❌ Username inválido")
        return
    
    # Executar scraping
    result = scraper.scrape_profile(username)
    
    # Exibir resultado
    if result.get("status") == "success":
        print("\n" + "="*70)
        print("📋 RESULTADO DO SCRAPING".center(70))
        print("="*70 + "\n")
        
        print("📊 Perfil:")
        print(f"  Nome: {result['profile'].get('name') or 'N/A'}")
        print(f"  Bio: {result['profile'].get('bio') or 'N/A'}")
        print(f"  Verificado: {'✓' if result['profile'].get('verified') else '✗'}")
        
        print("\n📈 Métricas:")
        metrics = result['metrics']
        followers = metrics.get('followers')
        following = metrics.get('following')
        posts = metrics.get('posts')
        
        print(f"  Seguidores: {followers if followers else 'N/A'}")
        print(f"  Seguindo: {following if following else 'N/A'}")
        print(f"  Posts: {posts if posts else 'N/A'}")
        print(f"  Tipo: {metrics.get('engagement_type')}")
        
        print("\n💾 Informações do Scraping:")
        print(f"  Método: {result['scraping_info']['method']}")
        print(f"  Fonte: {result['scraping_info']['source']}")
        print(f"  Data: {result['scraping_info']['timestamp']}")
        
        # Salvar resultado final
        filename = f"scraping_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Resultado salvo em: {filename}")
        
        # Exibir JSON completo
        print("\n" + "="*70)
        print("📄 RESULTADO COMPLETO (JSON)".center(70))
        print("="*70 + "\n")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    else:
        print(f"\n❌ Erro durante scraping:")
        print(f"   {result.get('message')}")
        print(f"   Tipo: {result.get('error_type')}")


if __name__ == "__main__":
    main()
