"""
Tests for the Mergington High School Activities API
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app, activities


@pytest.fixture
def client():
    """Provide a test client for the FastAPI app"""
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    """Reset activities to a known state before each test"""
    activities.clear()
    activities.update({
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
        },
        "Gym Class": {
            "description": "Physical education and sports activities",
            "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
            "max_participants": 30,
            "participants": ["john@mergington.edu", "olivia@mergington.edu"]
        }
    })


class TestGetActivities:
    """Tests for GET /activities endpoint"""
    
    def test_get_activities_success(self, client):
        """Test that GET /activities returns all activities"""
        response = client.get("/activities")
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify all activities are returned
        assert len(data) == 3
        assert "Chess Club" in data
        assert "Programming Class" in data
        assert "Gym Class" in data
    
    def test_get_activities_structure(self, client):
        """Test that activities have correct structure"""
        response = client.get("/activities")
        data = response.json()
        
        activity = data["Chess Club"]
        assert "description" in activity
        assert "schedule" in activity
        assert "max_participants" in activity
        assert "participants" in activity
        
        # Verify participants are returned as a list
        assert isinstance(activity["participants"], list)
        assert len(activity["participants"]) == 2
    
    def test_get_activities_participants_data(self, client):
        """Test that participant data is accurate"""
        response = client.get("/activities")
        data = response.json()
        
        chess_club = data["Chess Club"]
        assert chess_club["participants"] == ["michael@mergington.edu", "daniel@mergington.edu"]


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint"""
    
    def test_signup_success(self, client):
        """Test successful signup for an activity"""
        response = client.post(
            "/activities/Chess Club/signup?email=newstudent@mergington.edu"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "Signed up" in data["message"]
        assert "newstudent@mergington.edu" in data["message"]
    
    def test_signup_adds_participant(self, client):
        """Test that signup actually adds the participant"""
        email = "newstudent@mergington.edu"
        client.post(f"/activities/Chess Club/signup?email={email}")
        
        # Verify participant was added
        response = client.get("/activities")
        chess_club = response.json()["Chess Club"]
        
        assert email in chess_club["participants"]
        assert len(chess_club["participants"]) == 3
    
    def test_signup_duplicate_registration(self, client):
        """Test that duplicate registration is rejected"""
        email = "michael@mergington.edu"  # Already registered
        response = client.post(f"/activities/Chess Club/signup?email={email}")
        
        assert response.status_code == 400
        data = response.json()
        assert "Already registered" in data["detail"]
    
    def test_signup_activity_not_found(self, client):
        """Test signup to non-existent activity"""
        response = client.post(
            "/activities/Nonexistent Activity/signup?email=student@mergington.edu"
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "Activity not found" in data["detail"]
    
    def test_signup_multiple_activities(self, client):
        """Test that a student can signup for multiple activities"""
        email = "versatile@mergington.edu"
        
        # Signup for Chess Club
        response1 = client.post(f"/activities/Chess Club/signup?email={email}")
        assert response1.status_code == 200
        
        # Signup for Programming Class
        response2 = client.post(f"/activities/Programming Class/signup?email={email}")
        assert response2.status_code == 200
        
        # Verify both signups were successful
        response = client.get("/activities")
        activities_data = response.json()
        
        assert email in activities_data["Chess Club"]["participants"]
        assert email in activities_data["Programming Class"]["participants"]


class TestUnregisterFromActivity:
    """Tests for POST /activities/{activity_name}/unregister endpoint"""
    
    def test_unregister_success(self, client):
        """Test successful unregistration from an activity"""
        email = "michael@mergington.edu"
        response = client.post(
            f"/activities/Chess Club/unregister?email={email}"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "Unregistered" in data["message"]
        assert email in data["message"]
    
    def test_unregister_removes_participant(self, client):
        """Test that unregister actually removes the participant"""
        email = "michael@mergington.edu"
        client.post(f"/activities/Chess Club/unregister?email={email}")
        
        # Verify participant was removed
        response = client.get("/activities")
        chess_club = response.json()["Chess Club"]
        
        assert email not in chess_club["participants"]
        assert len(chess_club["participants"]) == 1
        assert chess_club["participants"][0] == "daniel@mergington.edu"
    
    def test_unregister_not_registered(self, client):
        """Test unregister for a student not registered"""
        response = client.post(
            "/activities/Chess Club/unregister?email=notregistered@mergington.edu"
        )
        
        assert response.status_code == 400
        data = response.json()
        assert "Not registered" in data["detail"]
    
    def test_unregister_activity_not_found(self, client):
        """Test unregister from non-existent activity"""
        response = client.post(
            "/activities/Nonexistent Activity/unregister?email=student@mergington.edu"
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "Activity not found" in data["detail"]
    
    def test_unregister_then_register_again(self, client):
        """Test that a student can register after unregistering"""
        email = "michael@mergington.edu"
        
        # Unregister
        response1 = client.post(f"/activities/Chess Club/unregister?email={email}")
        assert response1.status_code == 200
        
        # Register again
        response2 = client.post(f"/activities/Chess Club/signup?email={email}")
        assert response2.status_code == 200
        
        # Verify participant is back
        response = client.get("/activities")
        chess_club = response.json()["Chess Club"]
        assert email in chess_club["participants"]


class TestEdgeCases:
    """Tests for edge cases and special scenarios"""
    
    def test_root_redirect(self, client):
        """Test that root path redirects to static/index.html"""
        response = client.get("/", follow_redirects=False)
        
        assert response.status_code == 307  # Temporary redirect
        assert response.headers["location"] == "/static/index.html"
    
    def test_email_url_encoding(self, client):
        """Test that email parameters with special characters are handled"""
        from urllib.parse import quote
        email = "student+tag@mergington.edu"
        encoded_email = quote(email)
        response = client.post(
            f"/activities/Chess Club/signup?email={encoded_email}"
        )
        
        assert response.status_code == 200
        
        # Verify the email was correctly added
        response = client.get("/activities")
        chess_club = response.json()["Chess Club"]
        assert email in chess_club["participants"]
    
    def test_activity_name_with_spaces(self, client):
        """Test that activity names with spaces work correctly"""
        # "Programming Class" has a space in it
        response = client.post(
            "/activities/Programming Class/signup?email=test@mergington.edu"
        )
        
        assert response.status_code == 200
    
    def test_case_sensitive_activity_names(self, client):
        """Test that activity names are case-sensitive"""
        response = client.post(
            "/activities/chess club/signup?email=test@mergington.edu"
        )
        
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]
