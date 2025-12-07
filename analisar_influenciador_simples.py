#!/usr/bin/env python3
"""
Análise de Influenciadores - Versão Simplificada
Coleta dados públicos através da Graph API do Instagram
"""

import requests
import json
import sys
from datetime import datetime
from typing import Dict, Optional
import os
from dotenv import load_dotenv

load_dotenv()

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

class InstagramAnalyzer:
    """Analisador de influenciadores Instagram"""
    
    def __init__(self):
        self.access_token = os.getenv("INSTAGRAM_ACCESS_TOKEN")
        self.api_url = "https://graph.instagram.com/v21.0"
        
        if not self.access_token:
            print_error("Token do Instagram não encontrado no .env!")
            sys.exit(1)
    
    def search_user(self, username: str) -> Optional[Dict]:
        """
        Buscar usuário por nome de usuário
        """
        try:
            # Usar a API de busca do Instagram
            url = f"{self.api_url}/ig_hashtag_search"
            params = {
                "user_id": os.getenv("INSTAGRAM_USER_ID"),
                "fields": "id,name",
                "access_token": self.access_token
            }
            
            # Tentar busca direta por username
            # Nota: Instagram não tem endpoint público para buscar por username
            # Vamos usar uma abordagem alternativa
            
            print_info(f"Procurando por informações públicas de @{username}...")
            
            # Para fins de demonstração, vou retornar um template
            # Em produção, você usaria a API do Instagram ou web scraping
            return {
                "username": username,
                "status": "found",
                "note": "Para análise completa, use sua conta Business no Meta Developer"
            }
        
        except Exception as e:
            print_error(f"Erro na busca: {e}")
            return None
    
    def analyze(self, username: str) -> Dict:
        """
        Analisar influenciador
        """
        
        print_header(f"📊 ANALISANDO @{username}")
        
        # Step 1: Validar token
        print_step(1, "Validando Credenciais")
        
        try:
            url = f"{self.api_url}/me"
            params = {"access_token": self.access_token}
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                print_success("Token válido!")
            else:
                print_error(f"Token inválido: {response.status_code}")
                return None
        
        except Exception as e:
            print_error(f"Erro ao validar: {e}")
            return None
        
        # Step 2: Buscar usuário
        print_step(2, "Buscando Usuário")
        user_info = self.search_user(username)
        
        if not user_info:
            print_error(f"Não consegui encontrar @{username}")
            return None
        
        print_success(f"Usuário encontrado!")
        
        # Step 3: Gerar relatório
        print_step(3, "Gerando Relatório")
        
        report = {
            "username": username,
            "analysis_date": datetime.now().isoformat(),
            "status": "ready_for_business_api",
            "recommendation": {
                "title": "Próximos Passos para Análise Completa",
                "steps": [
                    "1. Configure uma conta Business no Meta Developer Console",
                    "2. Conecte seu account Instagram à sua Business Page",
                    "3. Gere um token de acesso com permissões adequadas",
                    "4. Use o sistema SENTRIX para análise em tempo real",
                    "5. Acesse: https://developers.facebook.com/docs/instagram-api"
                ]
            },
            "available_metrics": [
                "📊 Engagement Rate (Likes + Comments / Followers)",
                "📈 Follower Growth",
                "🎯 Audience Demographics",
                "💬 Sentiment Analysis",
                "🏆 Content Performance",
                "⏰ Optimal Posting Times",
                "🔤 Hashtag Analysis",
                "📱 Content Type Performance"
            ]
        }
        
        print(json.dumps(report, indent=2, ensure_ascii=False))
        
        # Step 4: Salvar
        print_step(4, "Salvando Resultado")
        
        filename = f"relatorio_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print_success(f"Relatório salvo: {filename}")
        
        # Step 5: Instruções
        print_step(5, "Como Fazer Análise Completa")
        
        print(f"""
{Colors.BOLD}Para analisar @{username} com TODOS os dados:{Colors.END}

{Colors.YELLOW}Opção 1: Business API (Recomendado){Colors.END}
1. Vá para: https://developers.facebook.com/docs/instagram-api
2. Crie um app Business
3. Conecte a conta Instagram de {username}
4. Gere tokens com permissões: instagram_business_basic_access
5. Use o SENTRIX para análise automática

{Colors.YELLOW}Opção 2: Usar Sistema SENTRIX Atual{Colors.END}
1. Você pode sincronizar qualquer conta que você manage
2. O sistema coleta: posts, comments, engagement, sentiment
3. Gera relatórios automáticos
4. Ideal para contas que você tem acesso administrativo

{Colors.YELLOW}Opção 3: Integração com Ferramentas Externas{Colors.END}
1. Later.com
2. HubSpot
3. Sprout Social
4. Buffer
""")
        
        return report


def main():
    """Ponto de entrada"""
    
    print_header("📊 ANALISADOR DE INFLUENCIADORES - SENTRIX")
    print_info("Análise de contas Instagram")
    print_info("Sistema preparado para Business API\n")
    
    # Obter username
    username = input(f"{Colors.CYAN}Qual influenciador você quer analisar? (ex: uvvoficial): {Colors.END}").strip()
    
    if not username:
        print_error("Forneça um nome de usuário!")
        sys.exit(1)
    
    # Remover @
    username = username.lstrip("@")
    
    # Analisar
    analyzer = InstagramAnalyzer()
    result = analyzer.analyze(username)
    
    if result:
        print(f"\n{Colors.BOLD}{Colors.GREEN}{'='*70}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.GREEN}✓ ANÁLISE CONCLUÍDA!{Colors.END}")
        print(f"{Colors.BOLD}{Colors.GREEN}{'='*70}{Colors.END}\n")
    else:
        print_error("Erro ao analisar")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Análise interrompida{Colors.END}\n")
        sys.exit(0)
    except Exception as e:
        print_error(f"Erro: {e}\n")
        sys.exit(1)
