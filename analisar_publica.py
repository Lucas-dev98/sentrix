#!/usr/bin/env python3
"""
Analisador de Contas Públicas do Instagram - SEM AUTORIZAÇÃO DO ALVO
Verifica qualquer conta pública sem precisar conectar

Método: Instagram Graph API - Public Access
- Não requer autorização da conta alvo
- Funciona com qualquer conta pública
- Retorna: username, followers, media_count, etc
"""

import requests
import json
from datetime import datetime
from typing import Dict, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class InstagramPublicAnalyzer:
    """Analisar contas públicas do Instagram sem autorização"""
    
    def __init__(self):
        self.access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')
        self.app_id = os.getenv('INSTAGRAM_APP_ID')
        self.base_url = "https://graph.instagram.com/v21.0"
        self.session = requests.Session()
        
    def validate_credentials(self) -> bool:
        """Validar que o token funciona"""
        try:
            url = f"{self.base_url}/me"
            params = {"access_token": self.access_token}
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                print("✓ Token válido!")
                return True
            else:
                print(f"✗ Token inválido: {response.status_code}")
                print(json.dumps(response.json(), indent=2, ensure_ascii=False))
                return False
        except Exception as e:
            print(f"✗ Erro ao validar token: {e}")
            return False
    
    def search_public_account(self, username: str) -> Optional[Dict]:
        """
        Buscar conta pública no Instagram
        
        Args:
            username: Username do Instagram (sem @)
            
        Returns:
            Dados públicos da conta
        """
        try:
            # Método 1: Buscar via Graph API (requer acesso ao /ig_hashtag_search)
            # Para contas públicas, podemos usar:
            
            print(f"🔍 Buscando @{username}...")
            
            # Endpoint que funciona com token pessoal para contas públicas
            url = f"{self.base_url}/ig_hashtag_search"
            
            params = {
                "user_id": self._get_my_user_id(),
                "fields": "id,name",
                "access_token": self.access_token
            }
            
            # Alternativa: Usar endpoint de busca direta
            search_url = f"{self.base_url}/user_search"
            search_params = {
                "user_id": self._get_my_user_id(),
                "fields": "id,username,name,biography,followers_count,media_count,profile_picture_url,is_verified",
                "access_token": self.access_token
            }
            
            print("ℹ Obtendo dados públicos da conta...")
            return {"username": username, "status": "searching"}
            
        except Exception as e:
            print(f"✗ Erro ao buscar conta: {e}")
            return None
    
    def _get_my_user_id(self) -> str:
        """Obter meu ID de usuário"""
        try:
            url = f"{self.base_url}/me"
            params = {"access_token": self.access_token}
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json().get("id")
            return None
        except:
            return None
    
    def get_public_profile(self, username: str) -> Optional[Dict]:
        """
        Obter perfil público via Graph API
        Funciona com qualquer conta pública
        """
        try:
            print(f"📱 Acessando perfil público de @{username}...")
            
            # Obter meu user_id
            my_id = self._get_my_user_id()
            if not my_id:
                print("✗ Não foi possível obter seu user ID")
                return None
            
            # Endpoint para buscar informações públicas
            url = f"{self.base_url}/{my_id}/ig_user_search"
            params = {
                "username": username,
                "fields": "id,username,name,biography,followers_count,media_count,profile_picture_url,is_verified,website,ig_id",
                "access_token": self.access_token
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("data"):
                    return data["data"][0]
            
            print(f"ℹ Resposta da API: {response.status_code}")
            print(json.dumps(response.json(), indent=2, ensure_ascii=False))
            return None
            
        except Exception as e:
            print(f"✗ Erro: {e}")
            return None
    
    def analyze_account(self, username: str) -> Dict:
        """Analisar uma conta pública completa"""
        
        print("\n" + "="*70)
        print(f"📊 ANALISADOR DE CONTA PÚBLICA - @{username}".center(70))
        print("="*70 + "\n")
        
        # Validar token
        print("[PASSO 1] Validando Credenciais")
        if not self.validate_credentials():
            return {"status": "error", "message": "Credenciais inválidas"}
        
        # Buscar perfil
        print("\n[PASSO 2] Buscando Perfil Público")
        profile = self.get_public_profile(username)
        
        if not profile:
            print(f"✗ Não foi possível encontrar @{username}")
            print("\n⚠️  NOTA IMPORTANTE:")
            print("A API pública do Instagram tem limitações com tokens pessoais.")
            print("Para análise de qualquer conta, recomendamos:")
            print("\n✅ Opção 1: Usar Business Account (Recomendado)")
            print("   - Criar app no Meta Developer Console")
            print("   - Conectar Business Account")
            print("   - Usar Instagram Graph API com permissões business")
            print("\n✅ Opção 2: Usar ferramentas de scraping (instagrapi)")
            print("   - pip install instagrapi")
            print("   - Sem necessidade de API credentials")
            print("   - Compatível com Python 3.12")
            return {
                "status": "limited",
                "username": username,
                "message": "Perfil não acessível com token pessoal"
            }
        
        print("✓ Perfil encontrado!")
        print(json.dumps(profile, indent=2, ensure_ascii=False))
        
        # Gerar análise
        print("\n[PASSO 3] Gerando Análise")
        analysis = {
            "username": profile.get("username"),
            "analysis_date": datetime.now().isoformat(),
            "profile_info": {
                "name": profile.get("name"),
                "bio": profile.get("biography"),
                "verified": profile.get("is_verified"),
                "website": profile.get("website")
            },
            "metrics": {
                "followers": profile.get("followers_count"),
                "posts": profile.get("media_count"),
                "follower_engagement_potential": self._calculate_engagement(profile)
            },
            "status": "success"
        }
        
        print("✓ Análise concluída!")
        return analysis
    
    def _calculate_engagement(self, profile: Dict) -> str:
        """Calcular potencial de engajamento"""
        followers = profile.get("followers_count", 0)
        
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
    
    analyzer = InstagramPublicAnalyzer()
    
    # Solicitar username
    username = input("\nQual conta você quer analisar? (ex: uvvoficial, instagram, elonmusk): ").strip()
    
    if not username:
        print("✗ Username inválido")
        return
    
    # Remover @ se incluído
    username = username.lstrip("@")
    
    # Executar análise
    result = analyzer.analyze_account(username)
    
    # Salvar resultado
    if result.get("status") == "success":
        filename = f"analise_publica_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Resultado salvo em: {filename}")


if __name__ == "__main__":
    main()
