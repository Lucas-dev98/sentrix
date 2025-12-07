#!/usr/bin/env python3
"""
Scraper de Dados Públicos do Instagram
Coleta dados sem precisar de Business API
"""

import requests
import json
import re
from typing import Optional, Dict, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InstagramPublicScraper:
    """
    Scraper de dados públicos do Instagram
    Funciona sem credenciais de API
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
    
    def get_user_info(self, username: str) -> Optional[Dict]:
        """
        Obter informações públicas do usuário
        """
        try:
            # Tentar com a API pública não-autenticada
            url = f"https://www.instagram.com/{username}/"
            
            response = self.session.get(url, timeout=10)
            
            if response.status_code != 200:
                logger.error(f"Erro ao acessar perfil: {response.status_code}")
                return None
            
            # Extrair JSON do página HTML
            # Instagram carrega dados iniciais em uma tag <script>
            pattern = r'window\._sharedData\s*=\s*({.*?});'
            match = re.search(pattern, response.text)
            
            if not match:
                logger.warning("Não consegui extrair dados da página")
                return None
            
            data = json.loads(match.group(1))
            
            # Navegar até os dados do usuário
            try:
                user_data = data['entry_data']['ProfilePage'][0]['graphql']['user']
                
                return {
                    "username": user_data.get("username"),
                    "full_name": user_data.get("full_name"),
                    "biography": user_data.get("biography"),
                    "followers_count": user_data.get("edge_followed_by", {}).get("total_count"),
                    "follows_count": user_data.get("edge_follow", {}).get("total_count"),
                    "profile_picture_url": user_data.get("profile_pic_url_hd"),
                    "is_verified": user_data.get("is_verified"),
                    "is_private": user_data.get("is_private"),
                }
            except (KeyError, IndexError) as e:
                logger.error(f"Erro ao processar dados: {e}")
                return None
        
        except Exception as e:
            logger.error(f"Erro no scraper: {e}")
            return None
    
    def get_posts(self, username: str, limit: int = 12) -> List[Dict]:
        """
        Obter últimos posts do usuário
        """
        try:
            url = f"https://www.instagram.com/{username}/"
            response = self.session.get(url, timeout=10)
            
            if response.status_code != 200:
                return []
            
            pattern = r'window\._sharedData\s*=\s*({.*?});'
            match = re.search(pattern, response.text)
            
            if not match:
                return []
            
            data = json.loads(match.group(1))
            
            posts = []
            try:
                edges = data['entry_data']['ProfilePage'][0]['graphql']['user']['edge_owner_to_timeline_media']['edges']
                
                for edge in edges[:limit]:
                    node = edge.get('node', {})
                    posts.append({
                        "id": node.get("id"),
                        "caption": node.get("edge_media_to_caption", {}).get("edges", [{}])[0].get("node", {}).get("text"),
                        "like_count": node.get("edge_liked_by", {}).get("total_count"),
                        "comments_count": node.get("edge_media_to_comment", {}).get("total_count"),
                        "taken_at_timestamp": node.get("taken_at_timestamp"),
                        "media_type": "IMAGE" if node.get("is_video") == False else "VIDEO",
                        "shortcode": node.get("shortcode"),
                    })
            except (KeyError, IndexError):
                pass
            
            return posts
        
        except Exception as e:
            logger.error(f"Erro ao obter posts: {e}")
            return []


def main():
    """Teste do scraper"""
    
    print("\n" + "="*70)
    print("📸 SCRAPER DE DADOS PÚBLICOS DO INSTAGRAM")
    print("="*70 + "\n")
    
    username = input("Qual conta você quer analisar? (ex: uvvoficial): ").strip()
    
    if not username:
        print("❌ Você precisa fornecer um nome!")
        return
    
    scraper = InstagramPublicScraper()
    
    print(f"\n🔍 Coletando dados de @{username}...")
    
    # Obter informações do usuário
    print("\n📋 Informações do Perfil:")
    user_info = scraper.get_user_info(username)
    
    if user_info:
        print(json.dumps(user_info, indent=2, ensure_ascii=False))
        
        # Obter posts
        print("\n📸 Obtendo últimos posts...")
        posts = scraper.get_posts(username, limit=10)
        
        if posts:
            print(f"✓ {len(posts)} posts encontrados!\n")
            
            for i, post in enumerate(posts[:5], 1):
                print(f"Post {i}:")
                print(f"  Likes: {post.get('like_count')}")
                print(f"  Comentários: {post.get('comments_count')}")
                if post.get('caption'):
                    caption = post['caption'][:80] + "..." if len(post['caption']) > 80 else post['caption']
                    print(f"  Caption: {caption}")
                print()
        else:
            print("⚠️  Nenhum post encontrado")
    else:
        print("❌ Não consegui acessar o perfil")
        print("⚠️  A conta pode ser privada ou o nome estar errado")


if __name__ == "__main__":
    main()
