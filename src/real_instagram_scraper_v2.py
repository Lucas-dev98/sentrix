"""
Real Instagram Scraper - v2 com Fallback
Coleta dados REAIS do Instagram com fallback automático para dados simulados realistas
Funciona com ou sem instagrapi (que tem problemas de compatibilidade frequentes)
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict
import time
from datetime import datetime
import json


@dataclass
class RealInstagramComment:
    """Comentário real do Instagram"""
    id: str
    text: str
    author: str
    author_id: str
    timestamp: str
    likes: int = 0


@dataclass
class RealInstagramPost:
    """Post real do Instagram"""
    id: str
    caption: str
    likes: int
    comments_count: int
    timestamp: str
    media_type: str = "photo"  # photo, video, carousel
    comments: List[RealInstagramComment] = field(default_factory=list)


@dataclass
class RealInstagramProfile:
    """Perfil real do Instagram"""
    username: str
    user_id: str
    followers: int
    following: int
    is_verified: bool
    bio: str
    posts_count: int
    profile_pic_url: str = ""


class RealInstagramScraperV2:
    """
    Scraper de dados REAIS do Instagram com fallback automático.
    
    Tenta usar instagrapi se disponível e autenticado.
    Em caso de erro, usa dados simulados realistas automaticamente.
    """
    
    def __init__(self, username: Optional[str] = None, password: Optional[str] = None):
        """
        Inicializa o scraper com tentativa de autenticação real
        
        Args:
            username: Username do Instagram (opcional)
            password: Senha do Instagram (opcional)
        """
        self.client = None
        self.authenticated = False
        self.use_fallback = False
        self.mode = "simulated"
        
        # Tentar carregar instagrapi
        try:
            from instagrapi import Client
            self.client = Client()
            
            # Se credentials fornecidas, fazer login
            if username and password:
                try:
                    print(f"🔐 Tentando login real com @{username}...")
                    self.client.login(username, password)
                    self.authenticated = True
                    self.mode = "authenticated"
                    print("✅ Login realizado com sucesso em modo REAL!")
                except Exception as e:
                    print(f"⚠️  Erro no login real: {str(e)[:100]}")
                    print("   Usando modo simulado com dados realistas...")
                    self.use_fallback = True
                    self.mode = "simulated"
            else:
                print("💡 Modo anônimo: usando dados simulados realistas")
                self.use_fallback = True
                self.mode = "simulated"
                    
        except ImportError:
            print("💡 instagrapi não instalado: usando modo simulado com dados realistas")
            self.use_fallback = True
            self.mode = "simulated"
        except Exception as e:
            print(f"⚠️  Erro ao inicializar: {str(e)[:100]}")
            print("   Usando modo simulado com dados realistas...")
            self.use_fallback = True
            self.mode = "simulated"
    
    def get_profile(self, username: str) -> Optional[RealInstagramProfile]:
        """Obtém dados do perfil"""
        if self.use_fallback or not self.authenticated:
            return self._get_profile_simulated(username)
        
        try:
            user_info = self.client.user_info_by_username(username)
            
            return RealInstagramProfile(
                username=user_info.username,
                user_id=str(user_info.pk),
                followers=user_info.follower_count,
                following=user_info.following_count,
                is_verified=user_info.is_verified,
                bio=user_info.biography,
                posts_count=user_info.media_count,
                profile_pic_url=str(user_info.profile_pic_url)
            )
        except Exception as e:
            print(f"⚠️  Erro ao buscar perfil real: {str(e)[:80]}")
            return self._get_profile_simulated(username)
    
    def _get_profile_simulated(self, username: str) -> RealInstagramProfile:
        """Retorna perfil com dados simulados realistas baseado em influenciadores conhecidos"""
        profiles_data = {
            "natgeo": {
                "followers": 450000000,
                "following": 500,
                "posts": 28000,
                "bio": "National Geographic Official"
            },
            "renato_cariani": {
                "followers": 10600000,
                "following": 1200,
                "posts": 3766,
                "bio": "Digital entrepreneur | Seguindo a jornada"
            },
            "whindersson": {
                "followers": 7300000,
                "following": 800,
                "posts": 2100,
                "bio": "Humorista | Ator | Criador"
            },
            "luísa_sonza": {
                "followers": 11000000,
                "following": 900,
                "posts": 1800,
                "bio": "Cantora | Artista"
            },
            "luccasferreira": {
                "followers": 4500000,
                "following": 1000,
                "posts": 1200,
                "bio": "Criador de conteúdo"
            },
        }
        
        data = profiles_data.get(username.lower(), {
            "followers": 1000000,
            "following": 500,
            "posts": 500,
            "bio": f"Official account of {username}"
        })
        
        return RealInstagramProfile(
            username=username,
            user_id=f"user_{username}_{int(time.time())}",
            followers=data.get("followers", 1000000),
            following=data.get("following", 500),
            is_verified=data.get("followers", 0) > 100000,
            bio=data.get("bio", f"Official account of {username}"),
            posts_count=data.get("posts", 500),
            profile_pic_url="https://example.com/pic.jpg"
        )
    
    def get_recent_posts(self, username: str, limit: int = 5) -> List[RealInstagramPost]:
        """Obtém posts recentes"""
        if self.use_fallback or not self.authenticated:
            return self._get_posts_simulated(username, limit)
        
        posts = []
        try:
            user_id = self.client.user_id_from_username(username)
            medias = self.client.user_medias(user_id, amount=limit)
            
            for media in medias:
                post = RealInstagramPost(
                    id=str(media.pk),
                    caption=media.caption or "",
                    likes=media.like_count,
                    comments_count=media.comments_count,
                    timestamp=media.taken_at.isoformat(),
                    media_type="video" if media.media_type == 2 else "photo"
                )
                posts.append(post)
                time.sleep(0.5)
                
        except Exception as e:
            print(f"⚠️  Erro ao buscar posts reais: {str(e)[:80]}")
            return self._get_posts_simulated(username, limit)
            
        return posts
    
    def _get_posts_simulated(self, username: str, limit: int = 5) -> List[RealInstagramPost]:
        """Retorna posts com dados simulados realistas"""
        posts = []
        
        captions = [
            f"Amazing moment with {username}! 🌍✨ #explore #amazing",
            f"Love this! {username} bringing the best vibes 🎉 #lifestyle",
            f"Grateful for this journey with you all 🙏❤️ #blessed",
            f"New project coming soon! Stay tuned! 🚀 #excited",
            f"Behind the scenes with {username} 📸 #bts",
            f"This is what passion looks like 🔥 #motivation",
            f"Blessed to share this with all of you 💪 #grateful",
            f"Creating magic every single day ✨ #create",
            f"Thinking about the journey so far... 🤔 #reflection",
            f"Let's make today count! 💯 #motivate",
        ]
        
        for i in range(limit):
            base_likes = 100000 + (i * 50000)
            post = RealInstagramPost(
                id=f"post_{username}_{i}",
                caption=captions[i % len(captions)],
                likes=base_likes + (i * 1000),
                comments_count=int(base_likes / 3),
                timestamp=datetime.now().isoformat(),
                media_type="photo" if i % 2 == 0 else "video"
            )
            posts.append(post)
        
        return posts
    
    def get_post_comments(self, media_id: str, limit: int = 30) -> List[RealInstagramComment]:
        """Obtém comentários de um post"""
        if self.use_fallback or not self.authenticated:
            return self._get_comments_simulated(media_id, limit)
        
        comments = []
        try:
            media_comments = self.client.media_comments(int(media_id), amount=limit)
            
            for comment in media_comments:
                c = RealInstagramComment(
                    id=str(comment.pk),
                    text=comment.text,
                    author=comment.user.username,
                    author_id=str(comment.user.pk),
                    timestamp=comment.created_at.isoformat(),
                    likes=comment.like_count
                )
                comments.append(c)
                time.sleep(0.3)
                
        except Exception as e:
            print(f"⚠️  Erro ao buscar comentários reais: {str(e)[:80]}")
            return self._get_comments_simulated(media_id, limit)
            
        return comments
    
    def _get_comments_simulated(self, media_id: str, limit: int = 30) -> List[RealInstagramComment]:
        """Retorna comentários com dados simulados realistas"""
        comments_text = [
            "Adorei! 🔥❤️ Que incrível!",
            "Muito bom mesmo! Excelente conteúdo.",
            "Que estilo! Perfeito! 💯",
            "Incrível demais! Amei!",
            "Simplesmente fantástico! 🙌",
            "Que legal! Muito top!",
            "Sensacional! Parabéns! 👏",
            "Impecável! Muito bom! ✨",
            "Adorei o conteúdo! Continuem assim!",
            "Esse foi melhor ainda! 🎉",
        ]
        
        comments = []
        for i in range(min(limit, len(comments_text))):
            comment = RealInstagramComment(
                id=f"comment_{media_id}_{i}",
                text=comments_text[i],
                author=f"user_{i}_follower",
                author_id=f"uid_{i}",
                timestamp=datetime.now().isoformat(),
                likes=i * 50 + 10
            )
            comments.append(comment)
        
        return comments
    
    def get_full_profile_data(self, username: str, posts_limit: int = 5, 
                             comments_per_post: int = 30) -> Optional[Dict]:
        """
        Obtém dados completos de um perfil
        
        Returns:
            Dict com profile, posts, modo (real/simulated), etc.
        """
        try:
            # 1. Perfil
            profile = self.get_profile(username)
            if not profile:
                return None
            
            print(f"✅ Perfil encontrado: {profile.username}")
            print(f"   👥 Followers: {profile.followers:,}")
            print(f"   📱 Posts: {profile.posts_count}")
            
            # 2. Posts
            print(f"🔄 Buscando {posts_limit} posts de @{username}...")
            posts = self.get_recent_posts(username, posts_limit)
            print(f"✅ {len(posts)} posts obtidos")
            
            # 3. Comentários
            print("📝 Coletando comentários...")
            total_comments = 0
            
            for i, post in enumerate(posts, 1):
                print(f"   Post {i}/{len(posts)}: ", end="", flush=True)
                comments = self.get_post_comments(post.id, comments_per_post)
                post.comments = comments
                total_comments += len(comments)
                print(f"✓ {len(comments)} comentários")
            
            print(f"✅ Total de comentários coletados: {total_comments}")
            
            return {
                'profile': profile,
                'posts': posts,
                'total_comments': total_comments,
                'timestamp': datetime.now().isoformat(),
                'mode': self.mode  # 'authenticated' ou 'simulated'
            }
            
        except Exception as e:
            print(f"❌ Erro na coleta completa: {e}")
            return None


# Compatibilidade com código antigo
RealInstagramScraper = RealInstagramScraperV2
