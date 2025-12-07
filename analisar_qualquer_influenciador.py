#!/usr/bin/env python3
"""
Analisador de Influenciadores - Versão com Instagrapi
Coleta dados públicos de qualquer conta Instagram
"""

import json
import sys
from datetime import datetime
from typing import Dict, List, Optional

try:
    from instagrapi import Client
except ImportError:
    print("❌ Instalando dependências...")
    import subprocess
    subprocess.run(["pip", "install", "instagrapi"], check=True)
    from instagrapi import Client

# Cores
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(text: str):
    print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}{text.center(70)}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.END}\n")

def print_step(num: int, text: str):
    print(f"{Colors.BOLD}{Colors.BLUE}[PASSO {num}] {text}{Colors.END}")

def print_success(msg: str):
    print(f"{Colors.GREEN}✓ {msg}{Colors.END}")

def print_error(msg: str):
    print(f"{Colors.RED}✗ {msg}{Colors.END}")

def print_info(msg: str):
    print(f"{Colors.CYAN}ℹ {msg}{Colors.END}")

def analyze_influencer(username: str) -> Optional[Dict]:
    """
    Analisar influenciador usando dados públicos
    """
    
    print_header(f"📊 ANALISANDO @{username}")
    
    # Step 1: Conectar ao Instagram
    print_step(1, "Conectando ao Instagram")
    
    try:
        client = Client()
        print_success("Conectado!")
    except Exception as e:
        print_error(f"Erro ao conectar: {e}")
        return None
    
    # Step 2: Obter informações do usuário
    print_step(2, "Obtendo Informações do Perfil")
    
    try:
        print_info(f"Buscando @{username}...")
        user = client.user_info_by_username(username)
        
        user_data = {
            "username": user.username,
            "full_name": user.full_name,
            "biography": user.biography,
            "followers_count": user.follower_count,
            "following_count": user.following_count,
            "posts_count": user.media_count,
            "is_verified": user.is_verified,
            "is_private": user.is_private,
            "profile_picture_url": user.profile_pic_url,
        }
        
        print_success("Informações do perfil obtidas!")
        print(f"  👤 Nome: {user_data['full_name']}")
        print(f"  📱 Seguidores: {user_data['followers_count']:,}")
        print(f"  📮 Seguindo: {user_data['following_count']:,}")
        print(f"  📸 Posts: {user_data['posts_count']}")
        print(f"  ✅ Verificado: {'Sim' if user_data['is_verified'] else 'Não'}")
        
    except Exception as e:
        print_error(f"Erro ao obter informações: {e}")
        return None
    
    # Step 3: Obter posts
    print_step(3, "Coletando Posts")
    
    try:
        print_info("Obtendo últimos 15 posts...")
        medias = client.user_medias(user.pk, amount=15)
        
        posts_data = []
        
        for i, media in enumerate(medias, 1):
            post = {
                "id": media.pk,
                "caption": media.caption[:100] if media.caption else "",
                "likes_count": media.like_count,
                "comments_count": media.comment_count,
                "media_type": "VIDEO" if media.media_type == 2 else "IMAGE",
                "posted_at": media.taken_at.isoformat() if media.taken_at else None,
            }
            posts_data.append(post)
            
            print(f"  Post {i}: {post['likes_count']} likes, {post['comments_count']} comentários")
        
        print_success(f"{len(posts_data)} posts coletados!")
        
    except Exception as e:
        print_error(f"Erro ao coletar posts: {e}")
        posts_data = []
    
    # Step 4: Análises
    print_step(4, "Gerando Análises")
    
    if posts_data:
        total_likes = sum(p["likes_count"] for p in posts_data)
        total_comments = sum(p["comments_count"] for p in posts_data)
        avg_engagement = (total_likes + total_comments) / len(posts_data) if posts_data else 0
        
        print(f"\n{Colors.BOLD}📈 ESTATÍSTICAS:{Colors.END}")
        print(f"  Total de Likes: {total_likes:,}")
        print(f"  Total de Comentários: {total_comments:,}")
        print(f"  Engagement Médio: {avg_engagement:.0f}")
        print(f"  Taxa de Engajamento: {(avg_engagement/user_data['followers_count']*100):.2f}%")
        
        # Post com mais engajamento
        best_post = max(posts_data, key=lambda p: p["likes_count"] + p["comments_count"])
        print(f"\n{Colors.BOLD}🏆 POST COM MAIS ENGAJAMENTO:{Colors.END}")
        print(f"  Likes: {best_post['likes_count']}")
        print(f"  Comentários: {best_post['comments_count']}")
        if best_post['caption']:
            caption = best_post['caption'][:60] + "..." if len(best_post['caption']) > 60 else best_post['caption']
            print(f"  Caption: {caption}")
    
    # Step 5: Salvar relatório
    print_step(5, "Salvando Relatório")
    
    report = {
        "user": user_data,
        "posts": posts_data,
        "generated_at": datetime.now().isoformat(),
    }
    
    filename = f"relatorio_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print_success(f"Relatório salvo: {filename}")
    except Exception as e:
        print_error(f"Erro ao salvar relatório: {e}")
    
    # Step 6: Resultado final
    print_step(6, "Resumo")
    
    print(f"\n{Colors.BOLD}{Colors.GREEN}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.GREEN}✓ ANÁLISE DE @{username} CONCLUÍDA!{Colors.END}")
    print(f"{Colors.BOLD}{Colors.GREEN}{'='*70}{Colors.END}\n")
    
    print(f"📊 Relatório salvo em: {filename}")
    print(f"📖 Para ler os dados: cat {filename} | python3 -m json.tool\n")
    
    return report


def main():
    """Ponto de entrada"""
    
    print_header("📊 ANALISADOR DE INFLUENCIADORES - SENTRIX v2")
    print_info("Análise de contas públicas do Instagram")
    print_info("Sem necessidade de credenciais de Business API\n")
    
    while True:
        username = input(f"{Colors.CYAN}Qual influenciador você quer analisar? (ou 'sair'): {Colors.END}").strip()
        
        if username.lower() == "sair":
            print(f"{Colors.YELLOW}Até logo!{Colors.END}\n")
            break
        
        if not username:
            print_error("Forneça um nome de usuário!")
            continue
        
        # Remover @ se incluído
        username = username.lstrip("@")
        
        analyze_influencer(username)
        
        print("\n" + "-"*70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Análise interrompida{Colors.END}\n")
        sys.exit(0)
    except Exception as e:
        print_error(f"Erro inesperado: {e}\n")
        sys.exit(1)
