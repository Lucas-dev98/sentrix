#!/usr/bin/env python3
"""
Script Interativo para Obter Credenciais do Instagram
Guia passo-a-passo para App Secret e Long-lived Access Token
"""

import os
import sys
import json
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
    UNDERLINE = '\033[4m'

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}\n")

def print_step(num, title):
    print(f"{Colors.BLUE}{Colors.BOLD}[PASSO {num}] {title}{Colors.ENDC}\n")

def print_action(text):
    print(f"{Colors.CYAN}➜ {text}{Colors.ENDC}")

def print_success(text):
    print(f"{Colors.GREEN}✅ {text}{Colors.ENDC}")

def print_info(text):
    print(f"{Colors.YELLOW}ℹ️  {text}{Colors.ENDC}")

def print_warning(text):
    print(f"{Colors.RED}⚠️  {text}{Colors.ENDC}")

def save_credentials(app_secret, access_token):
    """Salvar credenciais no .env"""
    env_path = "/home/lucasbastos/sentrix/.env"
    
    try:
        with open(env_path, 'r') as f:
            lines = f.readlines()
        
        # Encontrar e atualizar linhas
        for i, line in enumerate(lines):
            if line.startswith('INSTAGRAM_APP_SECRET='):
                lines[i] = f'INSTAGRAM_APP_SECRET={app_secret}\n'
            elif line.startswith('INSTAGRAM_ACCESS_TOKEN='):
                lines[i] = f'INSTAGRAM_ACCESS_TOKEN={access_token}\n'
        
        # Escrever de volta
        with open(env_path, 'w') as f:
            f.writelines(lines)
        
        return True
    except Exception as e:
        print_warning(f"Erro ao salvar credenciais: {e}")
        return False

def main():
    os.system('clear' if os.name == 'posix' else 'cls')
    
    print_header("🔐 OBTENÇÃO DE CREDENCIAIS DO INSTAGRAM")
    print(f"{Colors.BOLD}SENTRIX - Advanced Influencer Analysis{Colors.ENDC}")
    print(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
    
    print(f"{Colors.BOLD}Dados já configurados:{Colors.ENDC}")
    print(f"  • Username: @notfre01")
    print(f"  • User ID: 17841479270734444")
    print(f"  • App ID: 4335303270088707")
    print(f"  • Owner: Sentrix\n")
    
    print(f"{Colors.BOLD}Você precisa obter:{Colors.ENDC}")
    print(f"  1. App Secret")
    print(f"  2. Long-lived Access Token\n")
    
    input(f"{Colors.BOLD}Pressione ENTER para começar...{Colors.ENDC}")
    
    # ========================================================================
    # PASSO 1: APP SECRET
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("PASSO 1: OBTER APP SECRET")
    
    print_step(1, "Acessar Meta Developer Console")
    print_action("Abra em seu navegador:")
    print(f"   {Colors.CYAN}https://developers.facebook.com/{Colors.ENDC}\n")
    print_action("Passos:")
    print("   1. Faça login com sua conta Meta/Facebook")
    print("   2. Clique em 'Meus Apps' (canto superior direito)")
    print("   3. Selecione o app 'Sentrix' (ID: 4335303270088707)")
    print("   4. Clique em 'Configurações' → 'Básicas'")
    print("   5. Role para baixo até encontrar 'App Secret'\n")
    
    print_info("O App Secret é um código longo que parece com isso:")
    print(f"   {Colors.YELLOW}a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6{Colors.ENDC}\n")
    
    input(f"{Colors.BOLD}Pressione ENTER quando tiver o App Secret...{Colors.ENDC}\n")
    
    print_step(2, "Colar App Secret")
    print_action("Cole o App Secret que você copiou:")
    app_secret = input(f"{Colors.CYAN}App Secret: {Colors.ENDC}").strip()
    
    if not app_secret:
        print_warning("App Secret não foi fornecido!")
        return False
    
    if len(app_secret) < 20:
        print_warning("App Secret parece muito curto. Verifique se copiou corretamente.")
    
    print_success(f"App Secret recebido: {app_secret[:10]}...{app_secret[-10:]}")
    
    # ========================================================================
    # PASSO 2: LONG-LIVED ACCESS TOKEN
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("PASSO 2: OBTER LONG-LIVED ACCESS TOKEN")
    
    print_step(3, "Acessar Graph API Explorer")
    print_action("Abra em seu navegador:")
    print(f"   {Colors.CYAN}https://developers.facebook.com/tools/explorer{Colors.ENDC}\n")
    print_action("Ou use este link direto do seu app:")
    print(f"   {Colors.CYAN}https://developers.facebook.com/apps/4335303270088707/tools/explorer{Colors.ENDC}\n")
    
    print_step(4, "Configurar Token")
    print_action("Passos:")
    print("   1. Na parte superior direita, clique em 'Get Token'")
    print("   2. Selecione 'Get User Access Token'")
    print("   3. Verifique as permissões (desça se necessário):")
    print("      • instagram_business_basic_access ✓")
    print("      • instagram_business_manage_messages ✓")
    print("      • pages_manage_posts ✓")
    print("      • pages_read_engagement ✓")
    print("   4. Clique em 'Generate' ou 'Get Token'")
    print("   5. Uma janela abrirá - confirme as permissões")
    print("   6. Você receberá um token (muito longo)")
    print("   7. Copie o token\n")
    
    print_info("O Access Token é um código MUITO LONGO que parece com isso:")
    print(f"   {Colors.YELLOW}IGAxxxxxxxxxxxxxxxxxx...{Colors.ENDC}\n")
    print_warning("⚠️  O token é sensível - nunca compartilhe públicamente!")
    print_warning("⚠️  Válido por 60 dias - após isso, será necessário renovar\n")
    
    input(f"{Colors.BOLD}Pressione ENTER quando tiver o Access Token...{Colors.ENDC}\n")
    
    print_step(5, "Colar Access Token")
    print_action("Cole o Access Token que você copiou:")
    access_token = input(f"{Colors.CYAN}Access Token: {Colors.ENDC}").strip()
    
    if not access_token:
        print_warning("Access Token não foi fornecido!")
        return False
    
    if len(access_token) < 50:
        print_warning("Access Token parece muito curto. Verifique se copiou corretamente.")
    
    print_success(f"Access Token recebido: {access_token[:20]}...{access_token[-20:]}")
    
    # ========================================================================
    # VALIDAÇÃO
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("VALIDAÇÃO E SALVAMENTO")
    
    print_step(6, "Revisar Credenciais")
    print(f"  {Colors.BOLD}App ID:{Colors.ENDC} 4335303270088707")
    print(f"  {Colors.BOLD}App Secret:{Colors.ENDC} {app_secret[:10]}...{app_secret[-10:]}")
    print(f"  {Colors.BOLD}Access Token:{Colors.ENDC} {access_token[:20]}...{access_token[-20:]}")
    print(f"  {Colors.BOLD}Instagram User ID:{Colors.ENDC} 17841479270734444")
    print(f"  {Colors.BOLD}Instagram Username:{Colors.ENDC} @notfre01\n")
    
    confirm = input(f"{Colors.BOLD}Deseja salvar essas credenciais no .env? (s/n): {Colors.ENDC}").strip().lower()
    
    if confirm != 's':
        print_warning("Operação cancelada!")
        return False
    
    # Salvar credenciais
    if save_credentials(app_secret, access_token):
        print_success("Credenciais salvas no .env com sucesso!")
    else:
        print_warning("Erro ao salvar credenciais no .env")
        return False
    
    # ========================================================================
    # PRÓXIMOS PASSOS
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("✅ CREDENCIAIS CONFIGURADAS COM SUCESSO")
    
    print(f"{Colors.GREEN}{Colors.BOLD}Todas as credenciais foram adicionadas ao .env!{Colors.ENDC}\n")
    
    print(f"{Colors.BOLD}Próximas etapas:{Colors.ENDC}\n")
    
    print("1. Iniciar o Backend:")
    print(f"   {Colors.CYAN}python -m uvicorn backend.main:app --reload{Colors.ENDC}\n")
    
    print("2. Testar Sincronização:")
    print(f"   {Colors.CYAN}python test_instagram_real.py{Colors.ENDC}\n")
    
    print("3. Ou sincronizar manualmente:")
    print(f"   {Colors.CYAN}curl -X POST http://localhost:8000/api/instagram/sync/17841479270734444 \\{Colors.ENDC}")
    print(f"   {Colors.CYAN}  -H \"Authorization: Bearer <SEU_JWT_TOKEN>\" \\{Colors.ENDC}")
    print(f"   {Colors.CYAN}  -H \"Content-Type: application/json\" \\{Colors.ENDC}")
    print(f"   {Colors.CYAN}  -d '{{'posts_limit': 10}}{Colors.ENDC}\n")
    
    print(f"{Colors.BOLD}O que você verá:{Colors.ENDC}")
    print("  ✅ Sincronização de posts do @notfre01")
    print("  ✅ Sincronização de comentários")
    print("  ✅ Análise automática de sentimento")
    print("  ✅ Cálculo de engajamento")
    print("  ✅ Detecção de trends\n")
    
    print(f"{Colors.GREEN}{Colors.BOLD}Você está pronto para testar com dados reais! 🎉{Colors.ENDC}\n")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Operação cancelada pelo usuário{Colors.ENDC}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}Erro: {e}{Colors.ENDC}")
        sys.exit(1)
