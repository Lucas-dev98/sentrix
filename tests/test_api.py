"""
API Test Script
Tests all endpoints with example data
"""

import requests
import json
from datetime import datetime
import time

BASE_URL = "http://localhost:8000"


class APITester:
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.access_token = None
    
    def print_header(self, title):
        """Print section header"""
        print(f"\n{'='*60}")
        print(f"  {title}")
        print(f"{'='*60}\n")
    
    def print_response(self, response, title="Response"):
        """Print formatted response"""
        print(f"\n[{title}]")
        print(f"Status Code: {response.status_code}")
        try:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        except:
            print(f"Response: {response.text}")
    
    def test_health(self):
        """Test health endpoint"""
        self.print_header("1. Health Check")
        
        response = self.session.get(f"{self.base_url}/api/v1/health")
        self.print_response(response)
        
        return response.status_code == 200
    
    def test_analyze_influencer(self):
        """Test influencer analysis"""
        self.print_header("2. Analyze Influencer")
        
        payload = {
            "username": "natgeo",
            "posts_limit": 5,
            "comments_per_post": 10,
            "data_source": "auto"
        }
        
        print(f"Request Payload: {json.dumps(payload, indent=2)}\n")
        
        response = self.session.post(
            f"{self.base_url}/api/v1/analyze",
            json=payload
        )
        self.print_response(response)
        
        if response.status_code == 200:
            data = response.json()
            return data.get('data', {}).get('analysis_id')
        
        return None
    
    def test_list_analyses(self):
        """Test list analyses"""
        self.print_header("3. List Analyses")
        
        response = self.session.get(f"{self.base_url}/api/v1/analyses")
        self.print_response(response)
        
        return response.status_code == 200
    
    def test_get_analysis(self, analysis_id):
        """Test get specific analysis"""
        self.print_header(f"4. Get Analysis Details ({analysis_id})")
        
        response = self.session.get(
            f"{self.base_url}/api/v1/analyses/{analysis_id}"
        )
        self.print_response(response)
        
        return response.status_code == 200
    
    def test_sentiment_statistics(self, analysis_id):
        """Test sentiment statistics"""
        self.print_header(f"5. Sentiment Statistics ({analysis_id})")
        
        response = self.session.get(
            f"{self.base_url}/api/v1/statistics/sentiment/{analysis_id}"
        )
        self.print_response(response)
        
        return response.status_code == 200
    
    def test_semantic_statistics(self, analysis_id):
        """Test semantic statistics"""
        self.print_header(f"6. Semantic Statistics ({analysis_id})")
        
        response = self.session.get(
            f"{self.base_url}/api/v1/statistics/semantic/{analysis_id}"
        )
        self.print_response(response)
        
        return response.status_code == 200
    
    def test_rag_query(self, analysis_id):
        """Test RAG query"""
        self.print_header(f"7. RAG Query ({analysis_id})")
        
        payload = {
            "analysis_id": analysis_id,
            "query": "What are the main topics discussed in the comments?",
            "top_k": 5
        }
        
        print(f"Request Payload: {json.dumps(payload, indent=2)}\n")
        
        response = self.session.post(
            f"{self.base_url}/api/v1/query",
            json=payload
        )
        self.print_response(response)
        
        return response.status_code == 200
    
    def test_export_rdf(self, analysis_id):
        """Test RDF export"""
        self.print_header(f"8. Export RDF ({analysis_id})")
        
        payload = {
            "analysis_id": analysis_id,
            "format": "turtle"
        }
        
        print(f"Request Payload: {json.dumps(payload, indent=2)}\n")
        
        response = self.session.post(
            f"{self.base_url}/api/v1/export-rdf",
            json=payload
        )
        self.print_response(response)
        
        return response.status_code == 200
    
    def test_list_influencers(self):
        """Test list influencers"""
        self.print_header("9. List Influencers")
        
        response = self.session.get(f"{self.base_url}/api/v1/influencers")
        self.print_response(response)
        
        return response.status_code == 200
    
    def run_all_tests(self):
        """Run all tests"""
        print("\n" + "="*60)
        print("  SENTRIX Backend API Test Suite")
        print("="*60)
        print(f"Base URL: {self.base_url}")
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        results = {}
        
        # Test 1: Health
        results['Health'] = self.test_health()
        
        # Test 2: Analyze
        analysis_id = self.test_analyze_influencer()
        results['Analyze'] = analysis_id is not None
        
        if analysis_id:
            # Wait for analysis to complete
            print("\n⏳ Waiting for analysis to complete...")
            time.sleep(3)
            
            # Test 3: List
            results['List Analyses'] = self.test_list_analyses()
            
            # Test 4: Get Details
            results['Get Analysis'] = self.test_get_analysis(analysis_id)
            
            # Test 5: Sentiment
            results['Sentiment Stats'] = self.test_sentiment_statistics(analysis_id)
            
            # Test 6: Semantic
            results['Semantic Stats'] = self.test_semantic_statistics(analysis_id)
            
            # Test 7: RAG Query
            results['RAG Query'] = self.test_rag_query(analysis_id)
            
            # Test 8: RDF Export
            results['RDF Export'] = self.test_export_rdf(analysis_id)
        
        # Test 9: List Influencers
        results['List Influencers'] = self.test_list_influencers()
        
        # Print Summary
        self.print_header("Test Results Summary")
        
        for test_name, passed in results.items():
            status = "✓ PASS" if passed else "✗ FAIL"
            print(f"  {status:8} - {test_name}")
        
        total = len(results)
        passed = sum(1 for v in results.values() if v)
        
        print(f"\n  Total: {passed}/{total} tests passed")
        print(f"  Success Rate: {(passed/total)*100:.1f}%")
        print(f"\n  Finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60 + "\n")


def main():
    """Main test function"""
    
    print("\n📋 SENTRIX Backend API Test Suite")
    print("=" * 60)
    
    input("Press Enter to start testing (make sure the API is running on http://localhost:8000)...")
    
    tester = APITester()
    
    try:
        tester.run_all_tests()
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to the API")
        print(f"Make sure the API is running on {BASE_URL}")
        print("\nTo start the API, run:")
        print("  python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")


if __name__ == "__main__":
    main()
