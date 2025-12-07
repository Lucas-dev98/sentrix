#!/usr/bin/env python3
"""
Verificador de Contas Instagram - FUNCIONA COM QUALQUER CONTA PÚBLICA
Sem necessidade de API oficial ou autorização do alvo

Método: Web Scraping via instagrapi
- Funciona com contas públicas e privadas (se você segue)
- Coleta: seguidores, posts, engagement, bio, etc
- Sem custo (não usa Graph API)
"""

import json
from datetime import datetime
from typing import Dict, Optional
import os
import sys

def install_instagrapi():
    """Instalar instagrapi se não estiver disponível"""
    try:
        import instagrapi
        return True
    except ImportError:
        print("📦 Instalando instagrapi...")
        os.system("pip install instagrapi --quiet")
        return True


def main():
    """Main execution"""
    
    # Instalar dependência
    print("🔄 Preparando dependências...")
    install_instagrapi()
    
    from instagrapi import Client
    from instagrapi.exceptions import UserNotFound, PrivateError
    
    print("\n" + "="*70)
    print("📊 VERIFICADOR DE CONTAS INSTAGRAM - QUALQUER CONTA".center(70))
    print("="*70 + "\n")
    
    # Solicitar username
    username = input("Qual conta você quer verificar? (ex: uvvoficial, instagram, elonmusk): ").strip()
    
    if not username:
        print("✗ Username inválido")
        return
    
    # Remover @ se incluído
    username = username.lstrip("@")
    
    try:
        print(f"\n🔍 Buscando informações de @{username}...")
        
        # Criar cliente (sem login - apenas dados públicos)
        client = Client()
        
        # Buscar usuário
        print("[1] Obtendo dados do perfil...")
        user_info = client.user_info_by_username(username)
        
        if not user_info:
            print(f"✗ Usuário @{username} não encontrado")
            return
        
        print("✓ Perfil encontrado!\n")
        
        # Extrair informações
        user_data = {
            "pk": user_info.pk,
            "username": user_info.username,
            "full_name": user_info.full_name,
            "biography": user_info.biography,
            "followers": user_info.follower_count,
            "following": user_info.following_count,
            "media_count": user_info.media_count,
            "is_verified": user_info.is_verified,
            "is_private": user_info.is_private,
            "profile_pic_url": user_info.profile_pic_url,
            "website": user_info.external_url,
            "category": str(user_info.category) if hasattr(user_info, 'category') else None
        }
        
        # Construir análise
        analysis = {
            "username": user_info.username,
            "analysis_date": datetime.now().isoformat(),
            "profile": {
                "name": user_data["full_name"],
                "bio": user_data["biography"],
                "verified": user_data["is_verified"],
                "private": user_data["is_private"],
                "website": user_data["website"],
                "category": user_data["category"],
                "profile_picture": user_data["profile_pic_url"]
            },
            "metrics": {
                "followers": user_data["followers"],
                "following": user_data["following"],
                "posts": user_data["media_count"],
                "engagement_type": classify_account(user_data["followers"])
            },
            "status": "success"
        }
        
        print("\n📊 INFORMAÇÕES DO PERFIL:")
        print(f"   Nome: {user_data['full_name']}")
        print(f"   Bio: {user_data['biography']}")
        print(f"   Verificado: {'✓' if user_data['is_verified'] else '✗'}")
        print(f"   Privado: {'✓' if user_data['is_private'] else '✗'}")
        print(f"   Website: {user_data['website'] or 'Não informado'}")
        
        print("\n📈 MÉTRICAS:")
        print(f"   Seguidores: {user_data['followers']:,}")
        print(f"   Seguindo: {user_data['following']:,}")
        print(f"   Posts: {user_data['media_count']:,}")
        print(f"   Tipo: {analysis['metrics']['engagement_type']}")
        
        # Se não for privado, tentar pegar dados de posts
        if not user_data["is_private"]:
            print(f"\n[2] Analisando posts...")
            try:
                # Pegar últimos 3 posts
                medias = client.user_medias(user_info.pk, amount=3)
                
                posts_data = []
                for media in medias:
                    post_info = {
                        "caption": media.caption[:100] if media.caption else "",
                        "likes": media.like_count,
                        "comments": media.comment_count,
                        "date": media.taken_at.isoformat() if media.taken_at else None
                    }
                    posts_data.append(post_info)
                
                analysis["recent_posts"] = posts_data
                print(f"✓ Análise de {len(posts_data)} posts concluída")
                
            except Exception as e:
                print(f"ℹ Não foi possível analisar posts: {e}")
        else:
            print("\nℹ Conta privada - dados de posts não disponíveis")
            analysis["note"] = "Conta privada - dados limitados"
        
        # Salvar resultado
        print("\n[3] Salvando resultado...")
        filename = f"verificacao_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Resultado salvo em: {filename}")
        
        print("\n" + "="*70)
        print("✓ VERIFICAÇÃO CONCLUÍDA!".center(70))
        print("="*70)
        
    except UserNotFound:
        print(f"✗ Usuário @{username} não encontrado")
    except PrivateError as e:
        print(f"⚠️  Conta privada e sem acesso: {e}")
    except Exception as e:
        print(f"✗ Erro: {e}")
        print("\n💡 Solução:")
        print("   Se receber erro de rate limit, tente:")
        print("   - Aguardar alguns minutos")
        print("   - Usar VPN (algumas regiões têm limitações)")
        print("   - Usar conta Instagram existente (login)")


def classify_account(followers: int) -> str:
    """Classificar tipo de influenciador"""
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


if __name__ == "__main__":
    main()
