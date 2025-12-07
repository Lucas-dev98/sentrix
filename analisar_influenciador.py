#!/usr/bin/env python3
"""
Script para Analisar Qualquer Influenciador do Instagram
Sincroniza dados e gera análises completas
"""

import requests
import json
import sys
from typing import Optional, Dict
from datetime import datetime

# Cores ANSI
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

def print_data(data: dict):
    print(json.dumps(data, indent=2, ensure_ascii=False))

# ============================================================================
# MAIN FLOW
# ============================================================================

def main():
    print_header("📊 ANALISADOR DE INFLUENCIADORES - SENTRIX")
    print_info("Sistema de análise de contas Instagram em tempo real")
    print_info("Extrai dados, analisa sentimento e gera relatórios")
    
    # Step 1: Obter dados do usuário
    print_step(1, "Informações do Influenciador")
    
    username = input(f"\n{Colors.CYAN}Qual influenciador você quer analisar? (ex: uvvoficial): {Colors.END}").strip()
    
    if not username:
        print_error("Você precisa fornecer um nome de usuário!")
        sys.exit(1)
    
    print_info(f"Analisando: @{username}")
    
    # Step 2: Conectar ao backend
    print_step(2, "Conectando ao Backend SENTRIX")
    
    api_url = "http://localhost:8000/api"
    
    # Verificar se backend está rodando
    try:
        response = requests.get(f"{api_url}/health", timeout=5)
        if response.status_code == 200:
            print_success("Backend está rodando!")
        else:
            print_error(f"Backend retornou status {response.status_code}")
            print_info("Inicie o backend com: python -m uvicorn backend.main:app --reload")
            sys.exit(1)
    except requests.exceptions.ConnectionError:
        print_error("Não consegui conectar ao backend!")
        print_info("Inicie em outro terminal: python -m uvicorn backend.main:app --reload")
        sys.exit(1)
    
    # Step 3: Fazer login
    print_step(3, "Autenticação")
    
    # Credenciais de teste (ou pedir ao usuário)
    email = "test@sentrix.ai"
    password = "TestPass@2024"
    
    login_data = {
        "email": email,
        "password": password
    }
    
    try:
        response = requests.post(f"{api_url}/auth/login", json=login_data, timeout=10)
        
        if response.status_code == 200:
            tokens = response.json()
            access_token = tokens.get("access_token")
            print_success(f"Autenticado como: {email}")
        else:
            print_error(f"Erro ao fazer login: {response.status_code}")
            print_info("Registrando novo usuário...")
            
            # Registrar novo usuário
            register_data = {
                "username": "analyzer_bot",
                "email": email,
                "password": password
            }
            response = requests.post(f"{api_url}/auth/register", json=register_data, timeout=10)
            
            if response.status_code in [200, 201]:
                print_success("Usuário criado!")
                # Fazer login
                response = requests.post(f"{api_url}/auth/login", json=login_data, timeout=10)
                tokens = response.json()
                access_token = tokens.get("access_token")
            else:
                print_error("Erro ao criar usuário")
                sys.exit(1)
    
    except Exception as e:
        print_error(f"Erro de autenticação: {e}")
        sys.exit(1)
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 4: Validar token do Instagram
    print_step(4, "Validando Credenciais Instagram")
    
    try:
        response = requests.post(f"{api_url}/instagram/validate-token", headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("token_valid"):
                print_success("Token do Instagram é válido!")
                print_info(f"Autenticado como: {data.get('name', 'N/A')}")
            else:
                print_error("Token do Instagram está inválido!")
                print_info("Atualize o token no .env")
                sys.exit(1)
        else:
            print_error(f"Erro ao validar token: {response.status_code}")
            sys.exit(1)
    except Exception as e:
        print_error(f"Erro na validação: {e}")
        sys.exit(1)
    
    # Step 5: Sincronizar dados
    print_step(5, "Sincronizando Dados do Instagram")
    
    print_info(f"Obtendo dados de @{username}...")
    print_info("Isso pode levar alguns minutos (máx 5min)...")
    
    try:
        sync_data = {
            "instagram_username": username,
            "posts_limit": 20,  # Limitar para não demorar muito
            "comments_per_post": 15
        }
        
        response = requests.post(
            f"{api_url}/instagram/sync/{username}",
            headers=headers,
            json=sync_data,
            timeout=300  # 5 minutos
        )
        
        if response.status_code == 200:
            result = response.json()
            print_success("Sincronização concluída!")
            print_info(f"Posts sincronizados: {result.get('posts_synced', 0)}")
            print_info(f"Comentários sincronizados: {result.get('comments_synced', 0)}")
        else:
            print_error(f"Erro na sincronização: {response.status_code}")
            if response.text:
                print_data(response.json())
            sys.exit(1)
    except requests.exceptions.Timeout:
        print_error("Timeout! A sincronização demorou muito.")
        print_info("Tente com menos posts (reduzir posts_limit)")
    except Exception as e:
        print_error(f"Erro na sincronização: {e}")
        sys.exit(1)
    
    # Step 6: Recuperar Análises
    print_step(6, "Análises Disponíveis")
    
    print_info("Recuperando dados sincronizados...")
    
    try:
        response = requests.get(
            f"{api_url}/instagram/influencer/{username}/real-data",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            
            print_success("Dados recuperados com sucesso!")
            
            # Exibir resumo
            posts = data.get("posts", [])
            comments = data.get("comments", [])
            
            print(f"\n{Colors.BOLD}📈 RESUMO:{Colors.END}")
            print(f"  Total de Posts: {len(posts)}")
            print(f"  Total de Comentários: {len(comments)}")
            
            if posts:
                total_likes = sum(p.get("like_count", 0) for p in posts)
                total_comments_count = sum(p.get("comments_count", 0) for p in posts)
                avg_engagement = (total_likes + total_comments_count) / len(posts) if posts else 0
                
                print(f"  Total de Likes: {total_likes}")
                print(f"  Engagement Médio: {avg_engagement:.0f}")
            
            # Análises de sentimento
            if comments:
                sentiments = {}
                for comment in comments:
                    sentiment = comment.get("sentiment_label", "neutral")
                    sentiments[sentiment] = sentiments.get(sentiment, 0) + 1
                
                print(f"\n{Colors.BOLD}😊 ANÁLISE DE SENTIMENTO:{Colors.END}")
                for sentiment, count in sentiments.items():
                    percentage = (count / len(comments)) * 100
                    print(f"  {sentiment.upper()}: {count} ({percentage:.1f}%)")
            
            # Salvar relatório
            print(f"\n{Colors.BOLD}💾 SALVANDO RELATÓRIO:{Colors.END}")
            
            report_filename = f"relatorio_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(report_filename, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print_success(f"Relatório salvo: {report_filename}")
            
        else:
            print_error(f"Erro ao recuperar dados: {response.status_code}")
            print_data(response.json())
    
    except Exception as e:
        print_error(f"Erro ao recuperar análises: {e}")
        sys.exit(1)
    
    # Step 7: Próximas ações
    print_step(7, "Próximas Ações")
    
    print_info("Você pode:")
    print_info("  1. Analisar outra conta: python analisar_influenciador.py")
    print_info(f"  2. Ver relatório completo: cat {report_filename}")
    print_info("  3. Acessar dashboard: http://localhost:8000/docs")
    print_info("  4. Visualizar dados em tempo real")
    
    print(f"\n{Colors.BOLD}{Colors.GREEN}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.GREEN}✓ ANÁLISE DE @{username} CONCLUÍDA COM SUCESSO!{Colors.END}")
    print(f"{Colors.BOLD}{Colors.GREEN}{'='*70}{Colors.END}\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Análise interrompida pelo usuário{Colors.END}")
        sys.exit(0)
    except Exception as e:
        print_error(f"Erro inesperado: {e}")
        sys.exit(1)
