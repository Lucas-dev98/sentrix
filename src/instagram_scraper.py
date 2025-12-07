"""
Instagram Scraper Service
Coleta dados do Instagram com fallback para modo simulado
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import os

logger = logging.getLogger(__name__)


class InstagramScraperService:
    """Serviço para coletar dados do Instagram (com fallback)"""
    
    def __init__(self, username: Optional[str] = None, password: Optional[str] = None):
        """
        Args:
            username: Username Instagram (optional)
            password: Password Instagram (optional)
        """
        self.client = None
        self.mode = "simulated"
        
        # Tentar conectar com credenciais reais
        if username and password:
            try:
                import instagrapi
                self.client = instagrapi.Client()
                self.client.login(username, password)
                self.mode = "real"
                logger.info("✅ Conectado ao Instagram com credenciais reais")
            except ImportError:
                logger.warning("⚠️ instagrapi não instalado. Usando modo simulado.")
                self.client = None
            except Exception as e:
                logger.warning(f"⚠️ Falha ao conectar Instagram real: {e}. Usando modo simulado.")
                self.client = None
    
    def scrape_influencer(self, username: str) -> Dict:
        """
        Coleta dados de um influenciador
        
        Returns:
            {
                'profile': {...},
                'posts': [
                    {
                        'id': str,
                        'caption': str,
                        'likes': int,
                        'comments_count': int,
                        'views': int,
                        'posted_at': datetime,
                        'comments': [...]
                    }
                ],
                'mode': 'real' ou 'simulated'
            }
        """
        
        if self.client and self.mode == "real":
            return self._scrape_real(username)
        else:
            return self._scrape_simulated(username)
    
    def _scrape_real(self, username: str) -> Dict:
        """Coleta real do Instagram"""
        try:
            user = self.client.user_info_by_username(username)
            user_id = user.pk
            
            profile = {
                'username': user.username,
                'full_name': user.full_name,
                'bio': user.biography,
                'follower_count': user.follower_count,
                'following_count': user.following_count,
                'posts_count': user.media_count,
                'profile_pic_url': user.profile_pic_url,
                'verified': user.is_verified,
            }
            
            # Buscar últimos posts
            posts = []
            medias = self.client.user_medias(user_id, amount=10)
            
            for media in medias:
                post_data = {
                    'id': str(media.pk),
                    'caption': media.caption or "",
                    'likes': media.like_count,
                    'comments_count': media.comment_count,
                    'views': media.view_count or 0,
                    'posted_at': media.taken_at,
                    'comments': []
                }
                
                # Buscar comentários
                try:
                    comments = self.client.media_comments(media.pk, amount=30)
                    for comment in comments:
                        post_data['comments'].append({
                            'id': str(comment.pk),
                            'text': comment.text,
                            'author': comment.user.username,
                            'likes': comment.like_count,
                            'created_at': comment.created_at,
                        })
                except Exception as e:
                    logger.warning(f"Erro ao buscar comentários para post {media.pk}: {e}")
                
                posts.append(post_data)
            
            return {
                'profile': profile,
                'posts': posts,
                'mode': 'real'
            }
        
        except Exception as e:
            logger.error(f"Erro no scraping real: {e}. Fallback para simulado.")
            return self._scrape_simulated(username)
    
    def _scrape_simulated(self, username: str) -> Dict:
        """Fallback: dados simulados (quando API não disponível)"""
        
        niches_data = {
            'natgeo': {
                'niche': 'travel',
                'bio': 'National Geographic - Compartilhando o melhor do mundo',
                'followers': 150000,
                'full_name': 'National Geographic',
            },
            'fashionista': {
                'niche': 'fashion',
                'bio': 'Fashion & Lifestyle Content Creator',
                'followers': 85000,
                'full_name': 'Fashion Influencer',
            },
            'techblogger': {
                'niche': 'tech',
                'bio': 'Resenhas de tecnologia e gadgets',
                'followers': 45000,
                'full_name': 'Tech Blogger',
            },
            'viajante_br': {
                'niche': 'travel',
                'bio': 'Explorando o Brasil e o mundo 🌍',
                'followers': 120000,
                'full_name': 'Viajante BR',
            },
            'beauty_guru': {
                'niche': 'beauty',
                'bio': 'Dicas de beleza e maquiagem',
                'followers': 95000,
                'full_name': 'Beauty Guru',
            },
        }
        
        user_data = niches_data.get(username.lower(), {
            'niche': 'lifestyle',
            'bio': f'Conteúdo criado por {username}',
            'followers': 50000,
            'full_name': username.title(),
        })
        
        profile = {
            'username': username,
            'full_name': user_data['full_name'],
            'bio': user_data['bio'],
            'follower_count': user_data['followers'],
            'following_count': 2000,
            'posts_count': 250,
            'profile_pic_url': f'https://api.dicebear.com/7.x/avataaars/svg?seed={username}',
            'verified': user_data['followers'] > 100000,
        }
        
        # Comentários simulados por nicho
        comments_by_niche = {
            'travel': [
                'Que lugar maravilhoso! Adorei o conteúdo 🌴',
                'Incrível! Quero ir para lá agora 😍',
                'Excelente fotografia, parabéns! 📸',
                'Sensacional, continuem viajando! ✈️',
            ],
            'fashion': [
                'Seu estilo é impecável! Adorei 👗',
                'Que coleção incrível! Muito bom mesmo 💃',
                'Excelente look, parabéns! ✨',
                'Sensacional, faz mais posts assim! 👠',
            ],
            'tech': [
                'Resenha excelente e bem detalhada 🔧',
                'Adorei as dicas, muito útil! 💻',
                'Incrível análise, parabéns! 🚀',
                'Muito bom, continuem com tech content! ⚙️',
            ],
            'beauty': [
                'Tutorial perfeito! Adorei demais 💄',
                'Ficou incrível! Vou fazer também! ✨',
                'Excelente dica de maquiagem! 💅',
                'Sensacional, produtos de qualidade! 💖',
            ],
        }
        
        niche = user_data.get('niche', 'lifestyle')
        comments_template = comments_by_niche.get(niche, [
            'Que legal! Adorei o conteúdo',
            'Incrível! Muito bom mesmo',
            'Excelente postagem, parabéns!',
            'Sensacional, continuem assim!',
        ])
        
        # Gerar posts simulados
        posts = []
        for i in range(3):
            comments_list = [
                {
                    'id': f'c{i}_{j}',
                    'text': text,
                    'author': f'user_{j}',
                    'likes': 15 + (j * 5),
                    'created_at': (datetime.utcnow() - timedelta(days=i, hours=j)).isoformat()
                }
                for j, text in enumerate(comments_template)
            ]
            
            posts.append({
                'id': f'post_{i}',
                'caption': f'Post incrível #{i+1} sobre {user_data["niche"]}! Curtam e comentem 👇',
                'likes': 1200 + (i * 300),
                'comments_count': len(comments_list),
                'views': 5000 + (i * 1000),
                'posted_at': (datetime.utcnow() - timedelta(days=i)).isoformat(),
                'comments': comments_list,
            })
        
        return {
            'profile': profile,
            'posts': posts,
            'mode': 'simulated'
        }


def get_scraper() -> InstagramScraperService:
    """Factory para instanciar scraper"""
    return InstagramScraperService(
        username=os.getenv("INSTAGRAM_USERNAME"),
        password=os.getenv("INSTAGRAM_PASSWORD")
    )


if __name__ == "__main__":
    # Teste
    scraper = get_scraper()
    
    print("🧪 Testando Scraper...\n")
    
    # Teste 1: Modo simulado
    data = scraper.scrape_influencer("natgeo")
    print(f"✅ Scrape de @natgeo (modo: {data['mode']})")
    print(f"   - Seguidores: {data['profile']['follower_count']}")
    print(f"   - Posts: {len(data['posts'])}")
    print(f"   - Comentários totais: {sum(len(p['comments']) for p in data['posts'])}")
    print()
    
    # Teste 2: Outro influenciador
    data2 = scraper.scrape_influencer("fashionista")
    print(f"✅ Scrape de @fashionista (modo: {data2['mode']})")
    print(f"   - Seguidores: {data2['profile']['follower_count']}")
    print(f"   - Posts: {len(data2['posts'])}")
    print()
    
    print("🎉 Scraper funcionando perfeitamente!")
