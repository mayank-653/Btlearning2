"""
Backend API tests for BT Academy - Certificate Designer Feature
Tests certificate template CRUD operations and related endpoints
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Admin credentials
ADMIN_EMAIL = "admin@bikertechie.com"
ADMIN_PASSWORD = "System55@@"


class TestCertificateTemplateAPI:
    """Certificate Template API tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup - get admin token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        assert response.status_code == 200, f"Admin login failed: {response.text}"
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_get_certificate_template_public(self):
        """GET /api/certificate-template - should return default template (public endpoint)"""
        response = requests.get(f"{BASE_URL}/api/certificate-template")
        assert response.status_code == 200
        
        data = response.json()
        assert "template_id" in data
        assert "academy_name" in data
        assert "primary_color" in data
        assert "font_family" in data
        assert "border_style" in data
        print(f"✓ Certificate template retrieved: {data['academy_name']}")
    
    def test_update_certificate_template_colors(self):
        """PUT /api/admin/certificate-template - update colors"""
        update_data = {
            "primary_color": "#FF5733",
            "secondary_color": "#33FF57",
            "text_color": "#333333"
        }
        
        response = requests.put(
            f"{BASE_URL}/api/admin/certificate-template",
            json=update_data,
            headers=self.headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["primary_color"] == "#FF5733"
        assert data["secondary_color"] == "#33FF57"
        assert data["text_color"] == "#333333"
        print("✓ Certificate template colors updated successfully")
    
    def test_update_certificate_template_text(self):
        """PUT /api/admin/certificate-template - update text fields"""
        update_data = {
            "academy_name": "Test Academy",
            "title_text": "Test Certificate",
            "subtitle_text": "This certifies that"
        }
        
        response = requests.put(
            f"{BASE_URL}/api/admin/certificate-template",
            json=update_data,
            headers=self.headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["academy_name"] == "Test Academy"
        assert data["title_text"] == "Test Certificate"
        print("✓ Certificate template text updated successfully")
    
    def test_update_certificate_template_font_and_border(self):
        """PUT /api/admin/certificate-template - update font and border"""
        update_data = {
            "font_family": "Georgia",
            "border_style": "double",
            "border_color": "#000000"
        }
        
        response = requests.put(
            f"{BASE_URL}/api/admin/certificate-template",
            json=update_data,
            headers=self.headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["font_family"] == "Georgia"
        assert data["border_style"] == "double"
        assert data["border_color"] == "#000000"
        print("✓ Certificate template font and border updated successfully")
    
    def test_update_certificate_template_seal_settings(self):
        """PUT /api/admin/certificate-template - update seal settings"""
        update_data = {
            "show_seal": False,
            "accent_color": "#FFD700"
        }
        
        response = requests.put(
            f"{BASE_URL}/api/admin/certificate-template",
            json=update_data,
            headers=self.headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["show_seal"] == False
        assert data["accent_color"] == "#FFD700"
        print("✓ Certificate template seal settings updated successfully")
    
    def test_reset_certificate_template(self):
        """POST /api/admin/certificate-template/reset - reset to default"""
        response = requests.post(
            f"{BASE_URL}/api/admin/certificate-template/reset",
            headers=self.headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["message"] == "Certificate template reset to default"
        
        # Verify reset worked
        get_response = requests.get(f"{BASE_URL}/api/certificate-template")
        assert get_response.status_code == 200
        template = get_response.json()
        assert template["academy_name"] == "BT Academy"
        assert template["primary_color"] == "#0F52BA"
        print("✓ Certificate template reset to default successfully")
    
    def test_update_template_requires_admin(self):
        """PUT /api/admin/certificate-template - should require admin auth"""
        response = requests.put(
            f"{BASE_URL}/api/admin/certificate-template",
            json={"academy_name": "Unauthorized"}
        )
        assert response.status_code == 401
        print("✓ Certificate template update correctly requires authentication")
    
    def test_update_template_empty_data(self):
        """PUT /api/admin/certificate-template - should reject empty update"""
        response = requests.put(
            f"{BASE_URL}/api/admin/certificate-template",
            json={},
            headers=self.headers
        )
        assert response.status_code == 400
        print("✓ Empty update correctly rejected")


class TestAdminAuthAPI:
    """Admin authentication tests"""
    
    def test_admin_login_success(self):
        """POST /api/auth/login - admin login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        assert response.status_code == 200
        
        data = response.json()
        assert "token" in data
        assert "user" in data
        assert data["user"]["role"] == "admin"
        assert data["user"]["email"] == ADMIN_EMAIL
        print(f"✓ Admin login successful: {data['user']['name']}")
    
    def test_admin_login_invalid_password(self):
        """POST /api/auth/login - should fail with wrong password"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": "wrongpassword"
        })
        assert response.status_code == 401
        print("✓ Invalid password correctly rejected")
    
    def test_admin_login_invalid_email(self):
        """POST /api/auth/login - should fail with non-existent email"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "nonexistent@test.com",
            "password": "anypassword"
        })
        assert response.status_code == 401
        print("✓ Non-existent email correctly rejected")


class TestCoursesAPI:
    """Course API tests"""
    
    def test_get_courses_public(self):
        """GET /api/courses - should return published courses"""
        response = requests.get(f"{BASE_URL}/api/courses")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 10, f"Expected at least 10 courses, got {len(data)}"
        
        # Verify course structure
        course = data[0]
        assert "course_id" in course
        assert "title" in course
        assert "price" in course
        assert "lessons" in course
        print(f"✓ Retrieved {len(data)} courses")
    
    def test_get_course_detail(self):
        """GET /api/courses/{course_id} - should return course details"""
        # First get a course ID
        courses_response = requests.get(f"{BASE_URL}/api/courses")
        courses = courses_response.json()
        course_id = courses[0]["course_id"]
        
        response = requests.get(f"{BASE_URL}/api/courses/{course_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["course_id"] == course_id
        assert "lessons" in data
        assert "total_enrolled" in data
        print(f"✓ Course detail retrieved: {data['title']}")
    
    def test_get_categories(self):
        """GET /api/categories - should return course categories"""
        response = requests.get(f"{BASE_URL}/api/categories")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        print(f"✓ Retrieved {len(data)} categories: {data}")


class TestAdminCertificatesAPI:
    """Admin certificates management tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup - get admin token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        assert response.status_code == 200
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_get_admin_certificates(self):
        """GET /api/admin/certificates - should return all certificates"""
        response = requests.get(
            f"{BASE_URL}/api/admin/certificates",
            headers=self.headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Retrieved {len(data)} certificates")
    
    def test_get_admin_analytics(self):
        """GET /api/admin/analytics - should return analytics data"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics",
            headers=self.headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "total_students" in data
        assert "total_courses" in data
        assert "total_enrollments" in data
        assert "total_certificates" in data
        print(f"✓ Analytics: {data['total_courses']} courses, {data['total_students']} students")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
