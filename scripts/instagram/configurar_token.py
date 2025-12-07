#!/usr/bin/env python3
"""
Converter App Token para User Access Token e depois para Long-lived Token
Para sincronizar dados reais do Instagram @notfre01
"""

import requests
import json
import sys
from datetime import datetime

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}\n")

def print_step(num, title):
    print(f"{Colors.BLUE}{Colors.BOLD}[PASSO {num}] {title}{Colors.ENDC}\n")

def print_action(text):
    print(f"{Colors.CYAN}➜ {text}{Colors.ENDC}")

def print_code(text):
    print(f"{Colors.YELLOW}│ {text}{Colors.ENDC}")

def print_success(text):
    print(f"{Colors.GREEN}✅ {text}{Colors.ENDC}")

def print_error(text):
    print(f"{Colors.RED}❌ {text}{Colors.ENDC}")

def print_info(text):
    print(f"{Colors.CYAN}ℹ️  {text}{Colors.ENDC}")

def print_warning(text):
    print(f"{Colors.RED}⚠️  {text}{Colors.ENDC}")

def get_user_token(app_id, app_secret, short_lived_token):
    """Validar e converter token curto em token longo"""
    
    print_step(1, "Validar Token Fornecido")
    
    print_action("Verificando token no Meta debugger...")
    
    try:
        # Verificar token
        url = "https://graph.facebook.com/debug_token"
        params = {
            "input_token": short_lived_token,
            "access_token": f"{app_id}|{app_secret}"
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        if "error" in data:
            print_error(f"Erro ao validar token: {data['error']['message']}")
            return None
        
        token_info = data.get("data", {})
        
        print_success("Token validado!")
        print_info(f"User ID: {token_info.get('user_id')}")
        print_info(f"App ID: {token_info.get('app_id')}")
        print_info(f"Tipo: {token_info.get('type')}")
        print_info(f"Válido: {token_info.get('is_valid')}")
        
        if not token_info.get('is_valid'):
            print_error("Token não é válido!")
            return None
        
        print()
        return short_lived_token
        
    except Exception as e:
        print_error(f"Erro ao validar: {str(e)}")
        return None

def convert_to_long_lived(app_id, app_secret, short_token):
    """Converter short-lived token em long-lived"""
    
    print_step(2, "Converter em Long-lived Token")
    
    print_action("Convertendo token curto (1 hora) em token longo (60 dias)...")
    
    try:
        url = "https://graph.instagram.com/access_token"
        params = {
            "grant_type": "ig_refresh_token",
            "access_token": short_token,
            "client_secret": app_secret
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        if "error" in data:
            print_error(f"Erro ao converter token: {data['error']['message']}")
            print_info("Este token pode não estar vinculado a uma conta Instagram Business")
            print_info("Tente gerar um novo token no Graph API Explorer")
            return None
        
        long_token = data.get("access_token")
        
        if not long_token:
            print_error("Não foi possível obter o token longo")
            return None
        
        print_success("Token convertido para long-lived!")
        print_info(f"Validade: ~60 dias")
        print()
        
        return long_token
        
    except Exception as e:
        print_error(f"Erro ao converter: {str(e)}")
        return None

def get_instagram_account_info(long_token):
    """Obter informações da conta Instagram"""
    
    print_step(3, "Obter Informações da Conta Instagram")
    
    print_action("Consultando dados da conta...")
    
    try:
        url = "https://graph.instagram.com/me"
        params = {
            "fields": "id,username,name,biography,followers_count,follows_count,ig_metadata_id,profile_picture_url,website,biography_with_entities,is_verified",
            "access_token": long_token
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        if "error" in data:
            print_error(f"Erro ao obter dados: {data['error']['message']}")
            return None
        
        print_success("Dados obtidos com sucesso!")
        print()
        print_info("Informações da Conta:")
        print_code(f"  Username: {data.get('username')}")
        print_code(f"  ID: {data.get('id')}")
        print_code(f"  Nome: {data.get('name')}")
        print_code(f"  Followers: {data.get('followers_count', 'N/A')}")
        print_code(f"  Bio: {data.get('biography', 'N/A')}")
        print()
        
        return data
        
    except Exception as e:
        print_error(f"Erro ao obter dados: {str(e)}")
        return None

def save_to_env(access_token, app_secret):
    """Salvar token no .env"""
    
    print_step(4, "Salvar no .env")
    
    env_path = "/home/lucasbastos/sentrix/.env"
    
    try:
        with open(env_path, 'r') as f:
            lines = f.readlines()
        
        # Atualizar linhas
        for i, line in enumerate(lines):
            if line.startswith('INSTAGRAM_ACCESS_TOKEN='):
                lines[i] = f'INSTAGRAM_ACCESS_TOKEN={access_token}\n'
            elif line.startswith('INSTAGRAM_APP_SECRET='):
                lines[i] = f'INSTAGRAM_APP_SECRET={app_secret}\n'
        
        # Escrever de volta
        with open(env_path, 'w') as f:
            f.writelines(lines)
        
        print_success("Credenciais salvas no .env!")
        print()
        
        return True
    except Exception as e:
        print_error(f"Erro ao salvar: {str(e)}")
        return False

def main():
    import os
    os.system('clear' if os.name == 'posix' else 'cls')
    
    print_header("🔐 CONFIGURAR ACCESS TOKEN")
    
    print(f"{Colors.BOLD}Dados Confirmados:{Colors.ENDC}")
    print_code("  App ID: 4335303270088707")
    print_code("  Username: @notfre01")
    print_code("  User ID: 17841479270734444")
    print_code("  Owner: Sentrix")
    print()
    
    print(f"{Colors.BOLD}Você forneceu um token:{Colors.ENDC}")
    print_code("  4335303270088707|A4Je3jQaAZ1c6z-yQ-VRqlj40lw")
    print()
    
    print_warning("⚠️  Este é um APP TOKEN, não USER TOKEN")
    print_info("Vou converter para um USER ACCESS TOKEN (long-lived)")
    print()
    
    # Valores
    app_id = "4335303270088707"
    app_secret = input(f"{Colors.BOLD}Digite o APP SECRET que você copiou: {Colors.ENDC}").strip()
    
    if not app_secret:
        print_error("App Secret não fornecido!")
        return False
    
    short_token = "4335303270088707|A4Je3jQaAZ1c6z-yQ-VRqlj40lw"
    
    # Processar
    if not get_user_token(app_id, app_secret, short_token):
        return False
    
    long_token = convert_to_long_lived(app_id, app_secret, short_token)
    if not long_token:
        return False
    
    account_info = get_instagram_account_info(long_token)
    if not account_info:
        print_warning("Não foi possível obter informações da conta")
        print_warning("Mas o token pode estar funcionando")
        print()
    
    # Salvar
    if not save_to_env(long_token, app_secret):
        return False
    
    # Resumo final
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("✅ CREDENCIAIS CONFIGURADAS")
    
    print(f"{Colors.GREEN}{Colors.BOLD}Sucesso! Agora você tem:{Colors.ENDC}\n")
    print_code(f"✓ Access Token (long-lived, 60 dias)")
    print_code(f"✓ App Secret")
    print_code(f"✓ Ambos salvos no .env")
    print()
    
    print_step(5, "Próximos Passos")
    
    print_action("1. Iniciar o backend:")
    print_code("   python -m uvicorn backend.main:app --reload")
    print()
    
    print_action("2. Em outro terminal, rodar o teste:")
    print_code("   python test_instagram_real.py")
    print()
    
    print_action("3. Ou sincronizar manualmente:")
    print_code("   # Aguarde o backend iniciar, depois:")
    print_code("   # 1. Registre um usuário")
    print_code("   # 2. Faça login para obter JWT token")
    print_code("   # 3. Sincronize dados:")
    print_code("   curl -X POST http://localhost:8000/api/instagram/sync/17841479270734444 \\")
    print_code("     -H 'Authorization: Bearer <JWT_TOKEN>' \\")
    print_code("     -H 'Content-Type: application/json' \\")
    print_code("     -d '{\"posts_limit\": 10}'")
    print()
    
    print_success("Sistema pronto para sincronizar dados reais! 🎉")
    print()
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Operação cancelada{Colors.ENDC}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}Erro: {str(e)}{Colors.ENDC}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
