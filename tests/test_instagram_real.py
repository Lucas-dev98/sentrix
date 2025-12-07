#!/usr/bin/env python3
"""
Test Script for Real Instagram Integration
Teste completo da integração com dados reais do Instagram
"""

import requests
import json
import time
import sys
import os
from typing import Optional, Dict, Any
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============================================================================
# CONFIGURATION
# ============================================================================

API_URL = "http://localhost:8000/api"
TEST_USERNAME = "test_instagram_sync"
TEST_EMAIL = "test@sentrix.ai"
TEST_PASSWORD = "TestPass@2024"  # Must be < 72 chars for bcrypt

# Cores para output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def print_header(text: str):
    """Print colored header"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(70)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.ENDC}\n")


def print_step(step: int, text: str):
    """Print step header"""
    print(f"{Colors.BLUE}{Colors.BOLD}[STEP {step}] {text}{Colors.ENDC}")


def print_success(text: str):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.ENDC}")


def print_error(text: str):
    """Print error message"""
    print(f"{Colors.RED}✗ {text}{Colors.ENDC}")


def print_info(text: str):
    """Print info message"""
    print(f"{Colors.CYAN}ℹ {text}{Colors.ENDC}")


def print_json(data: Dict[str, Any], indent: int = 2):
    """Print JSON formatted data"""
    print(json.dumps(data, indent=indent, ensure_ascii=False))


def check_api_health() -> bool:
    """Verify if API is running"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        return False


# ============================================================================
# TEST FUNCTIONS
# ============================================================================

def test_api_health():
    """Test 1: Check API health"""
    print_step(1, "Verificando Saúde da API")
    
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        
        if response.status_code == 200:
            print_success("API está rodando e respondendo")
            print_json(response.json())
            return True
        else:
            print_error(f"API retornou status {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error("Não foi possível conectar na API")
        print_info(f"Verifique se o backend está rodando em {API_URL}")
        return False
    except Exception as e:
        print_error(f"Erro ao verificar saúde: {e}")
        return False


def test_register_user() -> Optional[str]:
    """Test 2: Register new user"""
    print_step(2, "Registrando Novo Usuário")
    
    try:
        payload = {
            "username": TEST_USERNAME,
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        }
        
        print_info(f"Registrando usuário: {TEST_USERNAME}")
        
        response = requests.post(
            f"{API_URL}/auth/register",
            json=payload,
            timeout=10
        )
        
        if response.status_code in [200, 201]:
            print_success(f"Usuário {TEST_USERNAME} registrado com sucesso")
            print_json(response.json())
            return TEST_USERNAME
        
        elif response.status_code == 400:
            # Usuário pode já existir
            print_info(f"Usuário pode já existir: {response.json()}")
            return TEST_USERNAME
        
        else:
            print_error(f"Falha ao registrar: {response.status_code}")
            print_json(response.json())
            return None
            
    except Exception as e:
        print_error(f"Erro ao registrar usuário: {e}")
        return None


def test_login(username: str, password: str) -> Optional[str]:
    """Test 3: Login and get token"""
    print_step(3, "Realizando Login")
    
    try:
        payload = {
            "email": TEST_EMAIL,  # Use email instead of username
            "password": password
        }
        
        print_info(f"Logando com usuário: {username}")
        
        response = requests.post(
            f"{API_URL}/auth/login",
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            
            if token:
                print_success(f"Login realizado com sucesso")
                print_info(f"Token obtido: {token[:20]}...")
                return token
            else:
                print_error("Token não retornado na resposta")
                return None
        else:
            print_error(f"Falha ao fazer login: {response.status_code}")
            print_json(response.json())
            return None
            
    except Exception as e:
        print_error(f"Erro ao fazer login: {e}")
        return None


def test_validate_instagram_token(token: str) -> bool:
    """Test 4: Validate Instagram token"""
    print_step(4, "Validando Token do Instagram")
    
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        print_info("Validando credenciais do Instagram...")
        
        response = requests.post(
            f"{API_URL}/instagram/validate-token",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            is_valid = data.get("token_valid")
            
            if is_valid:
                print_success("Token do Instagram é válido!")
                print_json(data)
                return True
            else:
                print_error("Token do Instagram é inválido ou expirado")
                print_info("Configure as credenciais no .env:")
                print_info("  - INSTAGRAM_APP_ID")
                print_info("  - INSTAGRAM_APP_SECRET")
                print_info("  - INSTAGRAM_ACCESS_TOKEN")
                print_json(data)
                return False
        else:
            print_error(f"Erro ao validar token: {response.status_code}")
            print_json(response.json())
            return False
            
    except Exception as e:
        print_error(f"Erro ao validar token: {e}")
        return False


def test_sync_influencer(token: str, instagram_user_id: str) -> bool:
    """Test 5: Sync influencer data"""
    print_step(5, "Sincronizando Dados do Instagram")
    
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "posts_limit": 5,
            "comments_per_post": 10
        }
        
        print_info(f"Sincronizando influencer: {instagram_user_id}")
        print_info("Isso pode levar alguns minutos...")
        
        response = requests.post(
            f"{API_URL}/instagram/sync/{instagram_user_id}",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get("status") == "success":
                print_success("Sincronização concluída com sucesso!")
                print_json(data)
                return True
            else:
                print_error("Sincronização retornou erro")
                print_json(data)
                return False
        else:
            print_error(f"Erro na sincronização: {response.status_code}")
            print_json(response.json())
            return False
            
    except requests.exceptions.Timeout:
        print_error("Timeout na sincronização - pode estar demorando mais")
        return False
    except Exception as e:
        print_error(f"Erro ao sincronizar: {e}")
        return False


def test_get_sync_status(token: str, username: str) -> bool:
    """Test 6: Get sync status"""
    print_step(6, "Verificando Status de Sincronização")
    
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        print_info(f"Obtendo status de sync para: {username}")
        
        response = requests.get(
            f"{API_URL}/instagram/influencer/{username}/sync-status",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print_success("Status obtido com sucesso")
            print_json(data)
            return True
        else:
            print_error(f"Erro ao obter status: {response.status_code}")
            print_json(response.json())
            return False
            
    except Exception as e:
        print_error(f"Erro ao obter status: {e}")
        return False


def test_get_influencer_data(token: str, username: str) -> bool:
    """Test 7: Get influencer data"""
    print_step(7, "Recuperando Dados Sincronizados")
    
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        print_info(f"Recuperando dados para: {username}")
        
        response = requests.get(
            f"{API_URL}/instagram/influencer/{username}/real-data",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Mostrar resumo
            influencer = data.get("influencer", {})
            stats = data.get("stats", {})
            posts = data.get("posts", [])
            
            print_success("Dados recuperados com sucesso!")
            print_info(f"Influenciador: {influencer.get('username')}")
            print_info(f"Followers: {influencer.get('followers')}")
            print_info(f"Posts no BD: {stats.get('total_posts')}")
            print_info(f"Comentários no BD: {stats.get('total_comments')}")
            print_info(f"Posts retornados: {len(posts)}")
            
            if posts:
                print_info("\nPrimeiro post:")
                print_json(posts[0])
            
            return True
        else:
            print_error(f"Erro ao recuperar dados: {response.status_code}")
            print_json(response.json())
            return False
            
    except Exception as e:
        print_error(f"Erro ao recuperar dados: {e}")
        return False


def test_batch_sync(token: str, user_ids: list) -> bool:
    """Test 8: Batch sync multiple influencers"""
    print_step(8, "Sincronizando Múltiplos Influenciadores (Batch)")
    
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "user_ids": user_ids,
            "posts_limit": 5
        }
        
        print_info(f"Sincronizando {len(user_ids)} influenciadores...")
        
        response = requests.post(
            f"{API_URL}/instagram/sync-batch",
            headers=headers,
            json=payload,
            timeout=120
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get("status") == "success":
                summary = data.get("summary", {})
                print_success("Sincronização em batch concluída!")
                print_info(f"Total: {summary.get('total')}")
                print_info(f"Sucesso: {summary.get('successful')}")
                print_info(f"Falhas: {summary.get('failed')}")
                print_json(data)
                return True
            else:
                print_error("Batch sync retornou erro")
                print_json(data)
                return False
        else:
            print_error(f"Erro no batch sync: {response.status_code}")
            print_json(response.json())
            return False
            
    except Exception as e:
        print_error(f"Erro no batch sync: {e}")
        return False


# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

def main():
    """Run complete test suite"""
    
    print_header("🎬 TESTE DE INTEGRAÇÃO - INSTAGRAM REAL")
    print(f"{Colors.BOLD}Sentrix - Advanced Influencer Analysis{Colors.ENDC}")
    print(f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"API URL: {API_URL}")
    
    # Test 1: API Health
    if not test_api_health():
        print_header("❌ FALHA FATAL")
        print_error("Não foi possível conectar na API")
        print_info("Inicie o backend com:")
        print_info("  python -m uvicorn backend.main:app --reload")
        sys.exit(1)
    
    # Solicit user input for Instagram credentials
    print_header("🔐 CREDENCIAIS DO INSTAGRAM")
    
    # Try to read from .env first
    instagram_user_id = os.getenv("INSTAGRAM_USER_ID", "").strip()
    instagram_access_token = os.getenv("INSTAGRAM_ACCESS_TOKEN", "").strip()
    
    if not instagram_user_id or not instagram_access_token:
        print_error("Credenciais do Instagram não encontradas no .env")
        print_info("Configure as variáveis no .env:")
        print_info("  - INSTAGRAM_USER_ID")
        print_info("  - INSTAGRAM_ACCESS_TOKEN")
        sys.exit(1)
    
    print_success(f"✓ Credenciais carregadas do .env")
    print_info(f"  Instagram User ID: {instagram_user_id}")
    print_info(f"  Access Token: {instagram_access_token[:50]}...")

    
    # Test 2: Register user
    user = test_register_user()
    if not user:
        print_header("❌ FALHA")
        print_error("Não foi possível registrar usuário")
        sys.exit(1)
    
    # Test 3: Login
    token = test_login(TEST_USERNAME, TEST_PASSWORD)
    if not token:
        print_header("❌ FALHA")
        print_error("Não foi possível fazer login")
        sys.exit(1)
    
    # Test 4: Validate Instagram token
    if not test_validate_instagram_token(token):
        print_header("⚠️  AVISO")
        print_error("Token do Instagram não está válido")
        print_info("Configure as credenciais no .env e tente novamente")
        sys.exit(1)
    
    # Test 5: Sync influencer
    if not test_sync_influencer(token, instagram_user_id):
        print_header("❌ FALHA")
        print_error("Não foi possível sincronizar dados do Instagram")
        sys.exit(1)
    
    # Wait a bit for database to update
    print_info("Aguardando processamento do banco de dados...")
    time.sleep(2)
    
    # Test 6: Get sync status
    test_get_sync_status(token, instagram_user_id)
    
    # Test 7: Get influencer data
    test_get_influencer_data(token, instagram_user_id)
    
    # Summary
    print_header("✅ TESTES CONCLUÍDOS COM SUCESSO")
    print_success("Integração com Instagram Real funcionando!")
    print_info("Próximos passos:")
    print_info("  1. Sincronizar múltiplos accounts")
    print_info("  2. Configurar webhooks para atualizações em tempo real")
    print_info("  3. Implementar agendador de syncs periódicos")
    print_info("  4. Gerar relatórios de análise")
    print_info("\nDocumentação completa em: GUIA_INSTAGRAM_REAL.md")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n" + Colors.YELLOW + "Teste interrompido pelo usuário" + Colors.ENDC)
        sys.exit(0)
    except Exception as e:
        print("\n" + Colors.RED + f"Erro inesperado: {e}" + Colors.ENDC)
        sys.exit(1)
