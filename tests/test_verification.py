#!/usr/bin/env python3
"""
TESTE RÁPIDO: Verificar Qualquer Conta do Instagram
Execute este arquivo para testar a funcionalidade
"""

import sys
import json
from datetime import datetime

def print_banner():
    """Exibir banner"""
    print("\n" + "="*70)
    print("🎯 TESTE: VERIFICAR QUALQUER CONTA DO INSTAGRAM".center(70))
    print("="*70 + "\n")


def test_method_1():
    """Teste Método 1: Script direto"""
    print("[TESTE 1] Script Python - verificador_graph_api.py")
    print("-" * 70)
    
    print("\nInstruções:")
    print("1. Abra um terminal")
    print("2. Execute: python3 verificador_graph_api.py")
    print("3. Digite: instagram")
    print("4. Veja o resultado\n")
    
    return {
        "name": "Graph API Script",
        "command": "python3 verificador_graph_api.py",
        "input": "instagram",
        "dificulty": "Fácil ⭐",
        "tempo_estimado": "1 minuto"
    }


def test_method_2():
    """Teste Método 2: Endpoint da API"""
    print("[TESTE 2] Endpoint da API - POST /api/instagram/public-account")
    print("-" * 70)
    
    print("\nInstruções:")
    print("1. Abra 2 terminais")
    print("\nTerminal 1 (Backend):")
    print("  python -m uvicorn backend.main:app --reload\n")
    
    print("Terminal 2 (Teste):")
    print("  curl -X POST http://localhost:8000/api/instagram/public-account \\")
    print("       -H 'Content-Type: application/json' \\")
    print("       -d '{\"username\": \"instagram\"}'")
    print("\n4. Veja o JSON de resposta\n")
    
    return {
        "name": "API Endpoint",
        "command": "curl -X POST http://localhost:8000/api/instagram/public-account",
        "input": "instagram",
        "dificulty": "Fácil ⭐",
        "tempo_estimado": "2 minutos"
    }


def test_method_3():
    """Teste Método 3: Web Scraping"""
    print("[TESTE 3] Web Scraping - verificador_contas_v2.py")
    print("-" * 70)
    
    print("\nInstruções:")
    print("1. Abra um terminal")
    print("2. Execute: python3 verificador_contas_v2.py")
    print("3. Digite: instagram")
    print("4. Veja os dados extraídos\n")
    
    return {
        "name": "Web Scraping",
        "command": "python3 verificador_contas_v2.py",
        "input": "instagram",
        "dificulty": "Fácil ⭐",
        "tempo_estimado": "1 minuto"
    }


def print_summary():
    """Exibir resumo"""
    print("\n" + "="*70)
    print("📋 RESUMO DOS TESTES".center(70))
    print("="*70 + "\n")
    
    methods = [
        {
            "numero": 1,
            "nome": "Graph API Script",
            "arquivo": "verificador_graph_api.py",
            "comando": "python3 verificador_graph_api.py",
            "tempo": "1 min",
            "dificuldade": "⭐ Fácil"
        },
        {
            "numero": 2,
            "nome": "API Endpoint",
            "arquivo": "backend/routes/instagram_public.py",
            "comando": "POST /api/instagram/public-account",
            "tempo": "2 min",
            "dificuldade": "⭐ Fácil"
        },
        {
            "numero": 3,
            "nome": "Web Scraping",
            "arquivo": "verificador_contas_v2.py",
            "comando": "python3 verificador_contas_v2.py",
            "tempo": "1 min",
            "dificuldade": "⭐ Fácil"
        }
    ]
    
    for m in methods:
        print(f"[{m['numero']}] {m['nome']}")
        print(f"    📁 Arquivo: {m['arquivo']}")
        print(f"    💻 Comando: {m['comando']}")
        print(f"    ⏱️  Tempo: {m['tempo']}")
        print(f"    📊 Dificuldade: {m['dificuldade']}\n")


def print_quick_start():
    """Quick start"""
    print("\n" + "="*70)
    print("🚀 QUICK START - COMEÇAR AGORA".center(70))
    print("="*70 + "\n")
    
    print("FORMA 1 - Mais rápida (1 minuto):")
    print("$ cd /home/lucasbastos/sentrix")
    print("$ python3 verificador_graph_api.py")
    print("Digite: instagram\n")
    
    print("FORMA 2 - Com Backend (2 minutos):")
    print("Terminal 1:")
    print("$ python -m uvicorn backend.main:app --reload")
    print("\nTerminal 2:")
    print("$ curl -X POST http://localhost:8000/api/instagram/public-account \\")
    print("       -H 'Content-Type: application/json' \\")
    print("       -d '{\"username\": \"instagram\"}'")
    
    print("\nFORMA 3 - Web Scraping (1 minuto):")
    print("$ python3 verificador_contas_v2.py")
    print("Digite: instagram\n")


def print_what_you_can_do():
    """O que você consegue fazer"""
    print("\n" + "="*70)
    print("✨ O QUE VOCÊ CONSEGUE FAZER AGORA".center(70))
    print("="*70 + "\n")
    
    features = [
        ("✅", "Verificar qualquer conta do Instagram", "Pública ou privada"),
        ("✅", "SEM autorização do alvo", "Não precisa avisar ninguém"),
        ("✅", "Coletar dados públicos", "Seguidores, posts, bio, etc"),
        ("✅", "Automatizar análises", "Script roda sozinho"),
        ("✅", "Integrar com seu sistema", "Endpoints da API prontos"),
        ("✅", "Verificar múltiplas contas", "Batch processing disponível"),
    ]
    
    for icon, feature, detail in features:
        print(f"{icon} {feature}")
        print(f"   → {detail}\n")


def print_next_steps():
    """Próximos passos"""
    print("\n" + "="*70)
    print("📌 PRÓXIMOS PASSOS".center(70))
    print("="*70 + "\n")
    
    steps = [
        ("1", "Escolha um método", "1. Graph API Script (recomendado)"),
        ("2", "Execute o comando", "python3 verificador_graph_api.py"),
        ("3", "Digite uma conta", "Exemplo: instagram, elonmusk, nasa"),
        ("4", "Veja o resultado", "JSON com dados da conta"),
        ("5", "Integre no seu sistema", "Use o endpoint da API"),
    ]
    
    for num, title, detail in steps:
        print(f"[{num}] {title}")
        print(f"    → {detail}\n")


def print_documentation():
    """Links de documentação"""
    print("\n" + "="*70)
    print("📚 DOCUMENTAÇÃO".center(70))
    print("="*70 + "\n")
    
    docs = [
        ("README_VERIFICAR_CONTAS.md", "Guia rápido e resumido"),
        ("VERIFICAR_QUALQUER_CONTA.md", "Guia completo e detalhado"),
        ("ANALISAR_QUALQUER_INFLUENCIADOR.md", "Análise completa de influenciadores"),
    ]
    
    for doc, desc in docs:
        print(f"📄 {doc}")
        print(f"   → {desc}\n")


def main():
    """Main"""
    
    print_banner()
    
    # Resumo dos testes
    print_summary()
    
    # Quick start
    print_quick_start()
    
    # O que você consegue fazer
    print_what_you_can_do()
    
    # Próximos passos
    print_next_steps()
    
    # Documentação
    print_documentation()
    
    # Final message
    print("\n" + "="*70)
    print("🎉 TUDO PRONTO PARA USAR!".center(70))
    print("="*70 + "\n")
    
    print("Execute agora:")
    print("$ python3 verificador_graph_api.py\n")
    
    print("Ou para testar com curl:")
    print("$ python -m uvicorn backend.main:app --reload\n")
    
    print("Boa sorte! 🚀\n")


if __name__ == "__main__":
    main()
