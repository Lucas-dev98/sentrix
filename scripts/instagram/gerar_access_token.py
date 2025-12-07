#!/usr/bin/env python3
"""
Guia Interativo para Gerar Long-lived Access Token
Fase 2 da obtenção de credenciais
"""

import os
import sys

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

def print_info(text):
    print(f"{Colors.CYAN}ℹ️  {text}{Colors.ENDC}")

def print_warning(text):
    print(f"{Colors.RED}⚠️  {text}{Colors.ENDC}")

def main():
    os.system('clear' if os.name == 'posix' else 'cls')
    
    print_header("GERAR LONG-LIVED ACCESS TOKEN")
    
    print(f"{Colors.BOLD}Você está no Graph API Explorer{Colors.ENDC}")
    print(f"URL: {Colors.CYAN}https://developers.facebook.com/tools/explorer{Colors.ENDC}\n")
    
    print(f"{Colors.BOLD}Objetivo:{Colors.ENDC} Gerar um token válido por 60 dias para acessar dados do Instagram\n")
    
    print_step(1, "Verificar Se Você Está na Página Correta")
    print_action("Você deveria ver:")
    print_code("┌─ Graph API Explorer")
    print_code("├─ GET                    [v] v24.0")
    print_code("├─ Token de acesso: [Copiar Token]  [Generate Access Token]")
    print_code("├─ App da Meta: Sentrix")
    print_code("└─ Usuário ou Página: [Selecionar]")
    print()
    
    confirm = input(f"{Colors.BOLD}Você vê essa tela? (s/n): {Colors.ENDC}").strip().lower()
    if confirm != 's':
        print_warning("Abra https://developers.facebook.com/tools/explorer")
        return False
    
    print_success("Ótimo! Você está no lugar certo\n")
    
    # ========================================================================
    # PASSO 2: VERIFICAR CONTA INSTAGRAM
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("SELECIONAR INSTAGRAM BUSINESS ACCOUNT")
    
    print_step(2, "Verificar Seleção de Conta")
    print_action("Procure por 'Usuário ou Página' no topo direito:")
    print_code("┌─────────────────────────────────────────┐")
    print_code("│ Usuário ou Página                       │")
    print_code("│ [Seu Perfil Pessoal] [v]               │")
    print_code("└─────────────────────────────────────────┘")
    print()
    
    print_action("Clique no dropdown [v] e procure por:")
    print_code("  • @notfre01 (Instagram Business Account)")
    print_code("  • OU qualquer Instagram Business você tenha acesso")
    print()
    
    print_info("Se não aparecer nenhum Instagram Business Account:")
    print_code("  1. Verifique se suas contas do Instagram estão")
    print_code("     vinculadas ao app Sentrix no Meta Business Manager")
    print_code("  2. Ou verifique se você é admin/editor dessa conta")
    print()
    
    input(f"{Colors.BOLD}Clique em 'Usuário ou Página' e selecione @notfre01{Colors.ENDC}\n{Colors.BOLD}Pressione ENTER quando selecionado...{Colors.ENDC}")
    
    print_success("Instagram Business Account selecionado!\n")
    
    # ========================================================================
    # PASSO 3: DEFINIR PERMISSÕES
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("CONFIGURAR PERMISSÕES")
    
    print_step(3, "Adicionar Permissões Necessárias")
    print_action("Procure por 'Permissões' ou 'Scopes' na página")
    print()
    
    print_warning("Você DEVE selecionar estas permissões:")
    print()
    
    permissions = [
        ("instagram_business_basic_access", "Acesso básico ao business account"),
        ("instagram_business_manage_messages", "Gerenciar mensagens"),
        ("pages_manage_posts", "Gerenciar posts de páginas"),
        ("pages_read_engagement", "Ler engajamento de páginas"),
    ]
    
    for i, (perm, desc) in enumerate(permissions, 1):
        print_code(f"  {i}. {perm}")
        print_code(f"     → {desc}")
        print()
    
    print_action("Como adicionar:")
    print_code("  1. Procure por botão 'Adicionar permissão' ou 'Add Permission'")
    print_code("  2. Clique nele")
    print_code("  3. Procure por cada permissão acima")
    print_code("  4. Marque ✓ cada uma")
    print()
    
    input(f"{Colors.BOLD}Adicione as 4 permissões acima{Colors.ENDC}\n{Colors.BOLD}Pressione ENTER quando terminar...{Colors.ENDC}")
    
    print_success("Permissões configuradas!\n")
    
    # ========================================================================
    # PASSO 4: GERAR TOKEN
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("GERAR O TOKEN")
    
    print_step(4, "Clique em 'Generate Access Token'")
    print_action("Procure pelo botão na parte superior:")
    print()
    print_code("┌────────────────────────────────────────┐")
    print_code("│     [Generate Access Token]            │")
    print_code("└────────────────────────────────────────┘")
    print()
    
    print_warning("Quando você clicar:")
    print_code("  1. Uma janela de login do Instagram pode aparecer")
    print_code("  2. Confirme sua identidade (SMS/Email)")
    print_code("  3. Clique em 'Confirmar'")
    print_code("  4. Você será redirecionado para o Graph API Explorer")
    print()
    
    input(f"{Colors.BOLD}Clique em 'Generate Access Token'{Colors.ENDC}\n{Colors.BOLD}Pressione ENTER após confirmar sua identidade...{Colors.ENDC}")
    
    print_success("Token gerado!\n")
    
    # ========================================================================
    # PASSO 5: COPIAR TOKEN
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("COPIAR O TOKEN")
    
    print_step(5, "Localizar e Copiar o Token")
    print_action("Você verá um novo token em 'Token de acesso':")
    print()
    print_code("┌─────────────────────────────────────────────────┐")
    print_code("│ Token de acesso                                 │")
    print_code("│ [IGAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx...]  [Copiar] │")
    print_code("└─────────────────────────────────────────────────┘")
    print()
    
    print_warning("O token será muito longo (100+ caracteres)")
    print_code("Exemplo: IGAxxxxxxxxxxxxxxxxxx...xxxxx...")
    print()
    
    print_action("Clique em [Copiar] para adicionar à área de transferência")
    print()
    
    input(f"{Colors.BOLD}Clique em 'Copiar' para copiar o token{Colors.ENDC}\n{Colors.BOLD}Pressione ENTER quando copiar...{Colors.ENDC}")
    
    print_success("Token copiado para área de transferência!\n")
    
    # ========================================================================
    # PASSO 6: VALIDAR PERMISSÕES
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("VALIDAR PERMISSÕES")
    
    print_step(6, "Verificar Permissões do Token")
    print_action("Clique na aba 'Permissões' ou 'Scopes' para ver o que o token pode fazer:")
    print()
    print_warning("Verifique se estas permissões estão presentes:")
    for perm, _ in permissions:
        print_code(f"  ✓ {perm}")
    print()
    
    print_info("Se alguma permissão estiver faltando, o token não funcionará corretamente!")
    print()
    
    input(f"{Colors.BOLD}Confirme que todas as permissões estão corretas{Colors.ENDC}\n{Colors.BOLD}Pressione ENTER...{Colors.ENDC}")
    
    print_success("Validação concluída!\n")
    
    # ========================================================================
    # PASSO 7: CONVERTER PARA LONG-LIVED (se necessário)
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("CONVERTER PARA TOKEN LONG-LIVED (60 dias)")
    
    print_step(7, "Tornar Token Válido por Mais Tempo")
    print_action("O token gerado pelo Graph API Explorer já é long-lived!")
    print_code("  Validade: 60 dias")
    print()
    
    print_info("Você pode verificar a validade em:")
    print_code("  1. Graph API Explorer")
    print_code("  2. Clique em 'Debug Token'")
    print_code("  3. Cole o token")
    print_code("  4. Veja 'Expires At'")
    print()
    
    input(f"{Colors.BOLD}Pressione ENTER para continuar...{Colors.ENDC}")
    
    # ========================================================================
    # PASSO 8: OBTER APP SECRET
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("AGORA VOCÊ TEM O ACCESS TOKEN!")
    
    print(f"{Colors.GREEN}{Colors.BOLD}Parabéns! Você tem:{Colors.ENDC}\n")
    print_code("✓ Long-lived Access Token (copiado)")
    print()
    
    print(f"{Colors.BOLD}Você ainda precisa de:{Colors.ENDC}\n")
    print_code("⏳ App Secret (do Meta Developer Console)")
    print()
    
    print_action("Para obter o App Secret:")
    print_code("  1. Abra: https://developers.facebook.com/")
    print_code("  2. Meus Apps → Sentrix (4335303270088707)")
    print_code("  3. Configurações → Básicas")
    print_code("  4. Procure por 'App Secret'")
    print_code("  5. Clique para revelar e copiar")
    print()
    
    # ========================================================================
    # PRÓXIMOS PASSOS
    # ========================================================================
    
    os.system('clear' if os.name == 'posix' else 'cls')
    print_header("PRÓXIMOS PASSOS")
    
    print(f"{Colors.GREEN}{Colors.BOLD}Você tem 1 dos 2 valores!{Colors.ENDC}\n")
    
    print_step(8, "Usar o Script de Configuração")
    print_action("Você tem 2 opções agora:")
    print()
    print_code("OPÇÃO 1: Usar script automático (recomendado)")
    print_code("  $ python get_instagram_credentials.py")
    print()
    print_code("OPÇÃO 2: Adicionar manualmente ao .env")
    print_code("  $ nano .env")
    print_code("  # Adicionar o token e o App Secret (quando obtiver)")
    print()
    
    print_warning("Salve este token em local seguro:")
    print_code("  Nunca o publique em repositórios públicos!")
    print_code("  Válido por 60 dias - após isso, gere um novo")
    print()
    
    print_success("Você está pronto para continuar!")
    print()
    
    return True

if __name__ == "__main__":
    try:
        main()
        print(f"{Colors.GREEN}{Colors.BOLD}✅ Guia concluído!{Colors.ENDC}")
        sys.exit(0)
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Operação cancelada{Colors.ENDC}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}Erro: {e}{Colors.ENDC}")
        sys.exit(1)
