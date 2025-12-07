#!/usr/bin/env python3
"""
Verificador de Contas Instagram - VERSÃO ROBUSTA
Funciona com qualquer conta pública SEM dependências externas complexas

Método: Parsing HTML via requests + regex
- Sem API oficial (Instagram muda frequentemente)
- Funciona com contas públicas
- Dados: seguidores, posts, bio, nome
"""

import requests
import json
import re
from datetime import datetime
from typing import Dict, Optional
import time


class InstagramAccountChecker:
    """Verificador de contas Instagram via parsing"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.session = requests.Session()
    
    def get_account_info(self, username: str) -> Optional[Dict]:
        """
        Obter informações de uma conta pública
        
        Args:
            username: Username do Instagram (sem @)
            
        Returns:
            Dados da conta ou None
        """
        try:
            username = username.lstrip("@").strip()
            
            print(f"🔍 Acessando perfil de @{username}...")
            
            # URL do perfil
            url = f"https://www.instagram.com/{username}/"
            
            # Fazer requisição
            response = self.session.get(url, headers=self.headers, timeout=15)
            
            if response.status_code == 404:
                print(f"✗ Usuário @{username} não encontrado")
                return None
            
            if response.status_code != 200:
                print(f"✗ Erro ao acessar perfil: {response.status_code}")
                return None
            
            # Extrair dados JSON embutido na página
            print("📄 Analisando página...")
            
            # Instagram coloca dados em <script type="application/ld+json">
            json_patterns = [
                r'window\._sharedData\s*=\s*({.*?});',
                r'"user":\s*({.*?})',
                r'"biography":"([^"]*)"',
            ]
            
            # Tentar extrair dados via regex
            data = {}
            
            # Padrão para número de seguidores/posts
            followers_match = re.search(r'"edge_followed_by":\s*{\s*"count":\s*(\d+)', response.text)
            following_match = re.search(r'"edge_follow":\s*{\s*"count":\s*(\d+)', response.text)
            posts_match = re.search(r'"edge_owner_to_timeline_media":\s*{\s*"count":\s*(\d+)', response.text)
            
            # Padrão para nome de usuário e full name
            username_match = re.search(r'"username":"([^"]+)"', response.text)
            full_name_match = re.search(r'"full_name":"([^"]*)"', response.text)
            bio_match = re.search(r'"biography":"([^"]*)"', response.text)
            is_verified_match = re.search(r'"is_verified":(\w+)', response.text)
            
            # Padrão para URL do profile picture
            profile_pic_match = re.search(r'"profile_pic_url":"([^"]+)"', response.text)
            
            if followers_match:
                data['followers'] = int(followers_match.group(1))
            
            if following_match:
                data['following'] = int(following_match.group(1))
            
            if posts_match:
                data['posts'] = int(posts_match.group(1))
            
            if username_match:
                data['username'] = username_match.group(1)
            
            if full_name_match:
                data['full_name'] = full_name_match.group(1)
            
            if bio_match:
                data['biography'] = bio_match.group(1)
            
            if is_verified_match:
                data['is_verified'] = is_verified_match.group(1) == 'true'
            
            if profile_pic_match:
                data['profile_picture'] = profile_pic_match.group(1)
            
            if not data.get('username'):
                data['username'] = username
            
            return data if data else None
            
        except requests.exceptions.Timeout:
            print("⏱️  Timeout - Instagram pode estar bloqueando requisições")
            print("   Tente aguardar alguns minutos e tente novamente")
            return None
        except Exception as e:
            print(f"✗ Erro: {e}")
            return None
    
    def analyze_account(self, username: str) -> Dict:
        """Analisar uma conta completa"""
        
        print("\n" + "="*70)
        print(f"📊 VERIFICADOR DE CONTA - @{username}".center(70))
        print("="*70 + "\n")
        
        # Obter informações
        print("[1] Buscando informações do perfil...")
        account_info = self.get_account_info(username)
        
        if not account_info:
            print("\n⚠️  Não foi possível acessar a conta")
            print("\nPossíveis razões:")
            print("  • Conta privada")
            print("  • Conta deletada ou suspenso")
            print("  • Erro temporário do Instagram")
            print("  • Instagram bloqueando requisições automáticas")
            print("\n💡 Alternativa:")
            print("  Use a API Graph do Instagram com permissões adequadas")
            return {
                "status": "error",
                "username": username,
                "message": "Não foi possível acessar a conta"
            }
        
        print("✓ Perfil obtido com sucesso!\n")
        
        # Exibir informações
        print("📊 INFORMAÇÕES DO PERFIL:")
        print(f"   Username: @{account_info.get('username')}")
        print(f"   Nome: {account_info.get('full_name', 'N/A')}")
        print(f"   Bio: {account_info.get('biography', 'N/A')}")
        print(f"   Verificado: {'✓' if account_info.get('is_verified') else '✗'}")
        
        print("\n📈 MÉTRICAS:")
        followers = account_info.get('followers', 0)
        following = account_info.get('following', 0)
        posts = account_info.get('posts', 0)
        
        print(f"   Seguidores: {followers:,}")
        print(f"   Seguindo: {following:,}")
        print(f"   Posts: {posts:,}")
        print(f"   Tipo: {self._classify_account(followers)}")
        
        # Calcular métricas
        engagement_potential = 0
        if followers > 0:
            engagement_potential = (followers / max(1, following)) if following > 0 else 0
        
        # Construir análise completa
        analysis = {
            "username": account_info.get('username'),
            "analysis_date": datetime.now().isoformat(),
            "status": "success",
            "profile": {
                "name": account_info.get('full_name'),
                "bio": account_info.get('biography'),
                "verified": account_info.get('is_verified', False),
                "profile_picture": account_info.get('profile_picture')
            },
            "metrics": {
                "followers": followers,
                "following": following,
                "posts": posts,
                "follower_following_ratio": round(followers / max(1, following), 2),
                "engagement_type": self._classify_account(followers)
            },
            "data_quality": "good" if all([followers, following, posts]) else "partial"
        }
        
        # Salvar resultado
        print("\n[2] Salvando resultado...")
        filename = f"verificacao_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Resultado salvo em: {filename}")
        
        print("\n" + "="*70)
        print("✓ VERIFICAÇÃO CONCLUÍDA!".center(70))
        print("="*70)
        
        return analysis
    
    @staticmethod
    def _classify_account(followers: int) -> str:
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


def main():
    """Main execution"""
    
    checker = InstagramAccountChecker()
    
    print("\n" + "="*70)
    print("📱 VERIFICADOR DE CONTAS INSTAGRAM".center(70))
    print("Funciona com qualquer conta pública".center(70))
    print("="*70 + "\n")
    
    # Solicitar username
    username = input("Qual conta você quer verificar? (ex: uvvoficial, instagram, elonmusk): ").strip()
    
    if not username:
        print("✗ Username inválido")
        return
    
    # Remover @ se incluído
    username = username.lstrip("@")
    
    # Executar análise
    result = checker.analyze_account(username)
    
    # Exibir JSON
    if result.get("status") == "success":
        print("\n" + "="*70)
        print("📄 RESULTADO COMPLETO (JSON)".center(70))
        print("="*70)
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
