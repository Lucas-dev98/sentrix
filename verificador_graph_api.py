#!/usr/bin/env python3
"""
API REST para Verificar Qualquer Conta Instagram
Método: Instagram Graph API + dados públicos

IMPORTANTE: Para acessar dados públicos de qualquer conta, use este endpoint
na API do backend que está rodando localmente
"""

import requests
import json
from datetime import datetime
from typing import Dict, Optional
import os
from dotenv import load_dotenv

load_dotenv()


class InstagramAPIChecker:
    """Verificador usando Instagram Graph API"""
    
    def __init__(self):
        self.access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')
        self.base_url = "https://graph.instagram.com/v21.0"
        self.session = requests.Session()
    
    def check_token(self) -> bool:
        """Verificar se token é válido"""
        try:
            url = f"{self.base_url}/me"
            params = {"access_token": self.access_token}
            response = self.session.get(url, params=params, timeout=10)
            return response.status_code == 200
        except:
            return False
    
    def get_business_account_info(self, username: str) -> Optional[Dict]:
        """
        Obter informações de uma conta Business/Creator do Instagram
        
        Args:
            username: Username do Instagram
            
        Returns:
            Dados da conta ou None
        """
        try:
            # Este endpoint funciona se você tem acesso à conta como admin
            # ou se a conta é uma Business Account que você gerencia
            
            print(f"🔍 Buscando @{username}...")
            
            # Primeiro, obter seu ID
            my_id_url = f"{self.base_url}/me"
            my_id_params = {"access_token": self.access_token}
            my_response = self.session.get(my_id_url, params=my_id_params, timeout=10)
            
            if my_response.status_code != 200:
                print("✗ Token inválido")
                return None
            
            my_user_id = my_response.json().get("id")
            print(f"✓ Seu ID: {my_user_id}")
            
            # Agora tentar buscar a conta
            # Opção 1: Se você conhecer o user ID
            search_url = f"{self.base_url}/{my_user_id}/ig_user_search"
            search_params = {
                "username": username,
                "access_token": self.access_token
            }
            
            search_response = self.session.get(search_url, params=search_params, timeout=10)
            
            if search_response.status_code == 200:
                data = search_response.json()
                if data.get("data"):
                    user_data = data["data"][0]
                    return {
                        "id": user_data.get("id"),
                        "username": user_data.get("username"),
                        "name": user_data.get("name"),
                        "biography": user_data.get("biography"),
                        "followers": user_data.get("followers_count"),
                        "posts": user_data.get("media_count"),
                        "verified": user_data.get("is_verified"),
                        "profile_picture": user_data.get("profile_picture_url")
                    }
            
            print(f"⚠️  Resposta: {search_response.status_code}")
            return None
            
        except Exception as e:
            print(f"✗ Erro: {e}")
            return None
    
    def analyze_any_account(self, username: str) -> Dict:
        """
        Analisar qualquer conta
        
        Nota: Funciona melhor com:
        - Contas Business que você administra
        - Contas Creator conectadas a você
        - Sua própria conta
        """
        
        print("\n" + "="*70)
        print(f"📊 ANALISADOR DE CONTAS - @{username}".center(70))
        print("="*70 + "\n")
        
        # Verificar token
        print("[1] Validando credenciais...")
        if not self.check_token():
            print("✗ Token inválido")
            return {
                "status": "error",
                "message": "Token de acesso inválido ou expirado"
            }
        print("✓ Token válido\n")
        
        # Buscar conta
        print("[2] Buscando conta...")
        account = self.get_business_account_info(username)
        
        if not account:
            print("\n⚠️  INFORMAÇÕES IMPORTANTES:")
            print("\n❌ Não foi possível acessar @{} com as credenciais atuais".format(username))
            print("\n📚 Por que isso aconteceu?")
            print("  A API Graph do Instagram tem limitações:")
            print("  • Precisa de permissões explícitas da conta alvo")
            print("  • A conta alvo deve ser Business ou Creator")
            print("  • Você precisa ser admin/gerenciador da conta")
            print("\n✅ SOLUÇÕES DISPONÍVEIS:")
            print("\n1️⃣  USE A API PÚBLICA (Recomendado para qualquer conta):")
            print("   Endpoint: POST /api/instagram/public-account")
            print("   Corpo: {\"username\": \"uvvoficial\"}")
            print("   Retorna: Dados públicos sem autorização")
            print("\n2️⃣  UPGRADE PARA BUSINESS API:")
            print("   • Criar Business Account no Meta")
            print("   • Conectar conta Instagram")
            print("   • Gerar token com instagram_business_basic_access")
            print("   • Link: https://developers.facebook.com/docs/instagram-api")
            print("\n3️⃣  USÉ O ENDPOINT NO BACKEND:")
            print("   curl -X POST http://localhost:8000/api/instagram/public-account \\")
            print("        -H 'Content-Type: application/json' \\")
            print("        -d '{\"username\": \"uvvoficial\"}'")
            
            return {
                "status": "limited",
                "username": username,
                "message": "Conta não acessível com credenciais atuais",
                "recommendation": "Use POST /api/instagram/public-account"
            }
        
        print("✓ Conta encontrada!\n")
        
        # Construir análise
        print("[3] Gerando análise...")
        analysis = {
            "username": account.get("username"),
            "analysis_date": datetime.now().isoformat(),
            "status": "success",
            "profile": {
                "name": account.get("name"),
                "bio": account.get("biography"),
                "verified": account.get("verified"),
                "profile_picture": account.get("profile_picture")
            },
            "metrics": {
                "followers": account.get("followers"),
                "posts": account.get("posts"),
                "engagement_type": self._classify(account.get("followers", 0))
            }
        }
        
        # Exibir
        print(json.dumps(analysis, indent=2, ensure_ascii=False))
        
        # Salvar
        print("\n[4] Salvando resultado...")
        filename = f"analise_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, "w") as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)
        print(f"✓ Salvo em: {filename}")
        
        return analysis
    
    @staticmethod
    def _classify(followers: int) -> str:
        if followers >= 1000000:
            return "🔥 Mega (1M+)"
        elif followers >= 100000:
            return "⭐ Macro (100K+)"
        elif followers >= 10000:
            return "📈 Mid (10K+)"
        else:
            return "🎯 Micro (<10K)"


def main():
    print("\n" + "="*70)
    print("📱 VERIFICADOR DE CONTAS INSTAGRAM".center(70))
    print("="*70 + "\n")
    
    checker = InstagramAPIChecker()
    
    username = input("Qual conta você quer verificar? (ex: uvvoficial): ").strip()
    if not username:
        print("Username inválido")
        return
    
    username = username.lstrip("@")
    checker.analyze_any_account(username)


if __name__ == "__main__":
    main()
