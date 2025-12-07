#!/usr/bin/env python3
"""
Script para gerar Long-Lived Instagram Access Token
Mais detalhado e automático
"""

import requests
import json
from typing import Optional

# Cores ANSI
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_step(num: int, title: str):
    print(f"\n{Colors.BOLD}{Colors.CYAN}[PASSO {num}] {title}{Colors.END}")

def print_success(msg: str):
    print(f"{Colors.GREEN}✓ {msg}{Colors.END}")

def print_error(msg: str):
    print(f"{Colors.RED}✗ {msg}{Colors.END}")

def print_info(msg: str):
    print(f"{Colors.BLUE}ℹ {msg}{Colors.END}")

def main():
    print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}🎫 GERAR LONG-LIVED INSTAGRAM ACCESS TOKEN{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.END}\n")
    
    # Passo 1: Instruções iniciais
    print_step(1, "Abrir Graph API Explorer")
    print_info("Vá para: https://developers.facebook.com/tools/explorer/")
    print_info("Máximo 3 minutos de pausa. Pressione ENTER quando estiver lá...")
    input()
    
    # Passo 2: Configuração
    print_step(2, "Configurar o Explorer")
    print_info("1. Dropdown 'App' → Selecione 'Sentrix'")
    print_info("2. Dropdown 'Usuário ou Página' → Clique 'Generate Access Token'")
    print_info("3. Autorize a conta @notfre01")
    print_info("\nPressione ENTER quando tiver um token gerado...")
    input()
    
    # Passo 3: Copiar token
    print_step(3, "Copiar Token Temporário")
    print_info("O token gerado começa com 'EAAZ...' ou 'EAA...'")
    print_info("Você tem 2 horas para convertê-lo")
    
    temp_token = input(f"\n{Colors.CYAN}Cole o token aqui: {Colors.END}").strip()
    
    if not temp_token or len(temp_token) < 50:
        print_error("Token inválido ou muito curto!")
        return
    
    print_success(f"Token temporário recebido: {temp_token[:50]}...")
    
    # Passo 4: Converter para long-lived
    print_step(4, "Converter para Long-Lived (60 dias)")
    print_info("Enviando requisição para o Instagram Graph API...")
    
    try:
        url = "https://graph.instagram.com/access_token"
        params = {
            "grant_type": "ig_refresh_access_token",
            "access_token": temp_token
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            long_lived_token = data.get("access_token")
            
            if long_lived_token:
                print_success("Token Long-Lived gerado com sucesso!")
                print(f"\n{Colors.BOLD}NOVO TOKEN (válido por 60 dias):{Colors.END}")
                print(f"{Colors.YELLOW}{long_lived_token}{Colors.END}\n")
                
                # Passo 5: Atualizar .env
                print_step(5, "Atualizar .env")
                print_info("Atualizando arquivo .env...")
                
                update_env(long_lived_token)
                print_success(".env atualizado com o novo token!")
                
                # Resumo final
                print(f"\n{Colors.BOLD}{Colors.GREEN}{'='*70}{Colors.END}")
                print(f"{Colors.BOLD}{Colors.GREEN}✓ SUCESSO!{Colors.END}")
                print(f"{Colors.BOLD}{Colors.GREEN}{'='*70}{Colors.END}\n")
                
                print_info("Próximos passos:")
                print_info("1. Terminal 1: python -m uvicorn backend.main:app --reload")
                print_info("2. Terminal 2: python3 test_instagram_real.py")
                print_info("\nVocê deve ver: '✓ Token do Instagram é válido!'")
                
            else:
                print_error("Resposta não contém 'access_token'")
                print(json.dumps(data, indent=2))
        else:
            error_data = response.json() if response.text else {}
            error_msg = error_data.get("error", {}).get("message", response.text)
            print_error(f"Erro ao converter token: {error_msg}")
            print_info(f"Status Code: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print_error(f"Erro de conexão: {e}")
    except Exception as e:
        print_error(f"Erro inesperado: {e}")


def update_env(token: str):
    """Atualizar .env com novo token"""
    try:
        with open(".env", "r") as f:
            lines = f.readlines()
        
        # Encontrar e atualizar a linha com INSTAGRAM_ACCESS_TOKEN
        for i, line in enumerate(lines):
            if line.startswith("INSTAGRAM_ACCESS_TOKEN="):
                lines[i] = f"INSTAGRAM_ACCESS_TOKEN={token}\n"
                break
        
        with open(".env", "w") as f:
            f.writelines(lines)
            
    except Exception as e:
        print_error(f"Erro ao atualizar .env: {e}")


if __name__ == "__main__":
    main()
