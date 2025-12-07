#!/usr/bin/env python3
"""
Script para testar integração com Google Gemini
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000/api"

def test_analyze_creator():
    """Testa endpoint de análise de criador"""
    print("\n" + "="*60)
    print("TESTANDO: POST /api/ai/analyze-creator")
    print("="*60)
    
    payload = {
        "creator": {
            "creator_username": "teste_creator",
            "followers": 150000,
            "engagement_rate": 4.5,
            "sentiment_score": 78,
            "sentiment_breakdown": {"positive": 78, "neutral": 15, "negative": 7},
            "top_topics": ["lifestyle", "travel", "fitness"],
            "posting_frequency": 5,
            "average_likes": 5000,
            "average_comments": 200
        },
        "brand": {
            "brand_name": "Nike",
            "industry": "Sports & Fitness",
            "target_audience": "Young athletes 18-35",
            "brand_values": ["Performance", "Innovation", "Sustainability"]
        }
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/ai/analyze-creator",
            json=payload,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"\nResponse:")
        result = response.json()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
        if response.status_code == 200:
            print("\n✅ Análise de criador realizada com sucesso!")
            
            # Verificar se Gemini foi utilizado
            if "insights" in result and any(insight for insight in result.get("insights", [])):
                print("✅ Gemini foi utilizado para gerar insights!")
        
    except Exception as e:
        print(f"❌ Erro: {str(e)}")

def test_batch_analyze():
    """Testa endpoint de análise em batch"""
    print("\n" + "="*60)
    print("TESTANDO: POST /api/ai/batch-analyze")
    print("="*60)
    
    payload = [
        {
            "creator": {
                "creator_username": "creator_1",
                "followers": 100000,
                "engagement_rate": 3.5,
                "sentiment_score": 75,
                "sentiment_breakdown": {"positive": 75, "neutral": 18, "negative": 7},
                "top_topics": ["fashion", "beauty"],
                "posting_frequency": 4
            },
            "brand": {
                "brand_name": "Nike",
                "industry": "Sports",
                "brand_values": ["Performance", "Innovation"]
            }
        },
        {
            "creator": {
                "creator_username": "creator_2",
                "followers": 200000,
                "engagement_rate": 5.5,
                "sentiment_score": 82,
                "sentiment_breakdown": {"positive": 82, "neutral": 12, "negative": 6},
                "top_topics": ["lifestyle", "fitness"],
                "posting_frequency": 5
            },
            "brand": {
                "brand_name": "Nike",
                "industry": "Sports",
                "brand_values": ["Performance", "Innovation"]
            }
        }
    ]
    
    try:
        response = requests.post(
            f"{BASE_URL}/ai/batch-analyze",
            json=payload,
            timeout=60
        )
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        
        if isinstance(result, list):
            print(f"✅ Recebidos {len(result)} resultados de análise")
            print(f"\nRanking dos criadores:")
            for i, item in enumerate(result[:3], 1):
                print(f"  {i}. Fit Score: {item.get('fit_score', 'N/A')}")
        else:
            print(json.dumps(result, indent=2, ensure_ascii=False)[:500])
        
        if response.status_code == 200:
            print("\n✅ Análise em batch realizada com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro: {str(e)}")

def test_generate_report():
    """Testa endpoint de geração de relatório"""
    print("\n" + "="*60)
    print("TESTANDO: POST /api/ai/generate-report")
    print("="*60)
    
    payload = {
        "creator": {
            "creator_username": "top_creator",
            "followers": 250000,
            "engagement_rate": 6.2,
            "sentiment_score": 85,
            "sentiment_breakdown": {"positive": 85, "neutral": 10, "negative": 5},
            "top_topics": ["lifestyle", "travel", "fitness"],
            "posting_frequency": 6
        },
        "brand": {
            "brand_name": "Nike",
            "industry": "Sports & Lifestyle",
            "brand_values": ["Performance", "Innovation", "Sustainability"]
        },
        "analysis_results": {
            "fit_score": 88,
            "recommendation": "PERFECT_FIT"
        }
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/ai/generate-report",
            json=payload,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"\nResponse:")
        result = response.json()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
        if response.status_code == 200:
            print("\n✅ Relatório gerado com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro: {str(e)}")

def test_health_check():
    """Testa se o servidor está rodando"""
    print("\n" + "="*60)
    print("TESTANDO: GET /health")
    print("="*60)
    
    try:
        response = requests.get(
            f"{BASE_URL.replace('/api', '')}/health",
            timeout=5
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("\n✅ Servidor está online!")
            return True
        
    except Exception as e:
        print(f"❌ Servidor não está respondendo: {str(e)}")
        return False

if __name__ == "__main__":
    print("\n🚀 Iniciando testes de integração com Gemini...\n")
    
    # Aguardar servidor iniciar
    print("Aguardando servidor iniciar...")
    for i in range(10):
        if test_health_check():
            break
        time.sleep(2)
    else:
        print("❌ Servidor não iniciou a tempo")
        exit(1)
    
    # Rodar testes
    test_analyze_creator()
    time.sleep(2)
    
    test_batch_analyze()
    time.sleep(2)
    
    test_generate_report()
    
    print("\n" + "="*60)
    print("✅ Testes concluídos!")
    print("="*60)
