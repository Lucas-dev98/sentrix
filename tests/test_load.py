"""
Load Testing with Locust
Tests for API performance and scalability
"""

from locust import HttpUser, task, between
import random
import string


class SentrixAPIUser(HttpUser):
    """Simulate API user behavior"""
    
    wait_time = between(1, 3)
    
    def on_start(self):
        """Register and login before running tasks"""
        # Register new user
        username = ''.join(random.choices(string.ascii_lowercase, k=10))
        self.user_data = {
            "username": username,
            "email": f"{username}@loadtest.com",
            "password": "testpassword123"
        }
        
        try:
            response = self.client.post(
                "/api/auth/register",
                json=self.user_data
            )
            if response.status_code == 201:
                print(f"✓ Registered user: {username}")
        except Exception as e:
            print(f"✗ Registration failed: {e}")
        
        # Login
        try:
            response = self.client.post(
                "/api/auth/login",
                json={
                    "email": self.user_data["email"],
                    "password": self.user_data["password"]
                }
            )
            if response.status_code == 200:
                data = response.json()
                self.token = data["access_token"]
                self.headers = {"Authorization": f"Bearer {self.token}"}
                print(f"✓ Login successful for: {username}")
            else:
                self.headers = {}
        except Exception as e:
            print(f"✗ Login failed: {e}")
            self.headers = {}
    
    @task(3)
    def get_profile(self):
        """Get user profile"""
        self.client.get(
            "/api/auth/me",
            headers=self.headers,
            name="/api/auth/me"
        )
    
    @task(2)
    def get_influencer(self):
        """Get influencer analysis"""
        influencer_ids = [
            "@natgeo",
            "@techblogger",
            "@fashionista",
            "@foodblogger",
            "@traveler"
        ]
        
        username = random.choice(influencer_ids)
        self.client.get(
            f"/api/analysis/influencer/{username}",
            headers=self.headers,
            name="/api/analysis/influencer/{username}"
        )
    
    @task(2)
    def list_companies(self):
        """List companies"""
        self.client.get(
            "/api/companies",
            headers=self.headers,
            name="/api/companies"
        )
    
    @task(1)
    def analyze_influencer(self):
        """Analyze influencer"""
        usernames = ["natgeo", "techblogger", "fashionista"]
        username = random.choice(usernames)
        
        self.client.post(
            "/api/analysis/analyze",
            json={"username": username},
            headers=self.headers,
            name="/api/analysis/analyze"
        )
    
    @task(1)
    def health_check(self):
        """Health check endpoint"""
        self.client.get(
            "/api/health",
            name="/api/health"
        )


class AdminUser(HttpUser):
    """Simulate admin user behavior"""
    
    wait_time = between(2, 5)
    
    def on_start(self):
        """Login as admin"""
        self.client.post(
            "/api/auth/login",
            json={
                "email": "admin@sentrix.com",
                "password": "admin_password"
            }
        )
    
    @task(2)
    def view_metrics(self):
        """View metrics endpoint"""
        self.client.get(
            "/api/metrics",
            name="/api/metrics"
        )
    
    @task(1)
    def view_health(self):
        """View health status"""
        self.client.get(
            "/api/health",
            name="/api/health"
        )


# ============================================================================
# LOAD TEST SCENARIOS
# ============================================================================

class LightLoadTest(HttpUser):
    """Light load test: 10 concurrent users"""
    wait_time = between(1, 2)


class MediumLoadTest(HttpUser):
    """Medium load test: 50 concurrent users"""
    wait_time = between(0.5, 1.5)


class HeavyLoadTest(HttpUser):
    """Heavy load test: 100+ concurrent users"""
    wait_time = between(0.1, 1)


# ============================================================================
# RUNNING LOAD TESTS
# ============================================================================

"""
Run load tests with:

# Web UI (recommended)
locust -f tests/test_load.py -H http://localhost:8000

# Command line
locust -f tests/test_load.py \
    -H http://localhost:8000 \
    -u 100 \
    -r 10 \
    -t 5m \
    --headless

Options:
  -u: Number of concurrent users
  -r: Ramp-up rate (users/second)
  -t: Test duration
  -H: Host URL

Example scenarios:

# Light load (10 users, 1/sec ramp-up, 5 minutes)
locust -f tests/test_load.py -H http://localhost:8000 -u 10 -r 1 -t 5m --headless

# Medium load (50 users, 5/sec ramp-up, 10 minutes)
locust -f tests/test_load.py -H http://localhost:8000 -u 50 -r 5 -t 10m --headless

# Heavy load (100 users, 10/sec ramp-up, 15 minutes)
locust -f tests/test_load.py -H http://localhost:8000 -u 100 -r 10 -t 15m --headless

# Spike test (1 user for 1 minute, then spike to 100)
locust -f tests/test_load.py -H http://localhost:8000 -u 100 -r 100 -t 5m --headless
"""
