"""
BT Academy Backend API Tests
Tests for: Auth, Courses, Certificate Template, Admin endpoints
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://educoursehub-1.preview.emergentagent.com')

# Admin credentials
ADMIN_EMAIL = "admin@bikertechie.com"
ADMIN_PASSWORD = "System55@@"

class TestHealthAndBasics:
    """Basic health and connectivity tests"""
    
    def test_api_health(self):
        """Test API is accessible"""
        response = requests.get(f"{BASE_URL}/api/courses")
        assert response.status_code == 200
        print("✓ API is accessible")
    
    def test_courses_endpoint(self):
        """Test courses endpoint returns data"""
        response = requests.get(f"{BASE_URL}/api/courses")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        print(f"✓ Courses endpoint returns {len(data)} courses")
    
    def test_categories_endpoint(self):
        """Test categories endpoint"""
        response = requests.get(f"{BASE_URL}/api/categories")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Categories endpoint returns {len(data)} categories")


class TestAuthentication:
    """Authentication endpoint tests"""
    
    def test_admin_login_success(self):
        """Test admin login with valid credentials"""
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
        print("✓ Admin login successful")
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "wrong@example.com",
            "password": "wrongpass"
        })
        assert response.status_code == 401
        print("✓ Invalid credentials rejected correctly")
    
    def test_student_registration(self):
        """Test student registration"""
        unique_email = f"test_{uuid.uuid4().hex[:8]}@test.com"
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "name": "Test Student",
            "email": unique_email,
            "password": "testpass123"
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert "user" in data
        assert data["user"]["role"] == "student"
        print(f"✓ Student registration successful for {unique_email}")
    
    def test_duplicate_registration(self):
        """Test duplicate email registration is rejected"""
        # First registration
        unique_email = f"dup_{uuid.uuid4().hex[:8]}@test.com"
        requests.post(f"{BASE_URL}/api/auth/register", json={
            "name": "Test User",
            "email": unique_email,
            "password": "testpass123"
        })
        
        # Duplicate registration
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "name": "Test User 2",
            "email": unique_email,
            "password": "testpass456"
        })
        assert response.status_code == 400
        print("✓ Duplicate registration rejected correctly")


class TestCertificateTemplate:
    """Certificate template endpoint tests"""
    
    def test_get_certificate_template_public(self):
        """Test GET certificate template (public endpoint)"""
        response = requests.get(f"{BASE_URL}/api/certificate-template")
        assert response.status_code == 200
        data = response.json()
        
        # Verify template structure
        assert "academy_name" in data
        assert "primary_color" in data
        assert "secondary_color" in data
        assert "text_color" in data
        assert "font_family" in data
        assert "title_text" in data
        assert "border_style" in data
        print("✓ Certificate template GET works")
    
    def test_update_certificate_template_requires_auth(self):
        """Test PUT certificate template requires admin auth"""
        response = requests.put(f"{BASE_URL}/api/admin/certificate-template", json={
            "primary_color": "#123456"
        })
        assert response.status_code == 401
        print("✓ Certificate template update requires auth")
    
    def test_update_certificate_template_with_admin(self):
        """Test PUT certificate template with admin auth"""
        # Login as admin
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        token = login_response.json()["token"]
        
        # Update template
        new_color = "#0066CC"
        response = requests.put(
            f"{BASE_URL}/api/admin/certificate-template",
            json={"primary_color": new_color},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["primary_color"] == new_color
        print("✓ Certificate template update works with admin auth")
    
    def test_update_multiple_template_fields(self):
        """Test updating multiple template fields"""
        # Login as admin
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        token = login_response.json()["token"]
        
        # Update multiple fields
        update_data = {
            "academy_name": "BT Academy Test",
            "primary_color": "#0F52BA",
            "secondary_color": "#00A896",
            "font_family": "Outfit",
            "title_text": "Certificate of Completion",
            "show_seal": True
        }
        response = requests.put(
            f"{BASE_URL}/api/admin/certificate-template",
            json=update_data,
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["academy_name"] == "BT Academy Test"
        assert data["font_family"] == "Outfit"
        print("✓ Multiple template fields update works")
    
    def test_reset_certificate_template(self):
        """Test reset certificate template to default"""
        # Login as admin
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        token = login_response.json()["token"]
        
        # Reset template
        response = requests.post(
            f"{BASE_URL}/api/admin/certificate-template/reset",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Certificate template reset to default"
        print("✓ Certificate template reset works")


class TestAdminEndpoints:
    """Admin-specific endpoint tests"""
    
    @pytest.fixture
    def admin_token(self):
        """Get admin token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        return response.json()["token"]
    
    def test_admin_courses_list(self, admin_token):
        """Test admin courses list"""
        response = requests.get(
            f"{BASE_URL}/api/admin/courses",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Admin courses list returns {len(data)} courses")
    
    def test_admin_students_list(self, admin_token):
        """Test admin students list"""
        response = requests.get(
            f"{BASE_URL}/api/admin/students",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Admin students list returns {len(data)} students")
    
    def test_admin_certificates_list(self, admin_token):
        """Test admin certificates list"""
        response = requests.get(
            f"{BASE_URL}/api/admin/certificates",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Admin certificates list returns {len(data)} certificates")
    
    def test_admin_analytics(self, admin_token):
        """Test admin analytics endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "total_students" in data
        assert "total_courses" in data
        assert "total_enrollments" in data
        print("✓ Admin analytics endpoint works")
    
    def test_admin_coupons_list(self, admin_token):
        """Test admin coupons list"""
        response = requests.get(
            f"{BASE_URL}/api/admin/coupons",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Admin coupons list returns {len(data)} coupons")


class TestCourseEndpoints:
    """Course-related endpoint tests"""
    
    def test_get_single_course(self):
        """Test getting a single course"""
        # First get list of courses
        courses_response = requests.get(f"{BASE_URL}/api/courses")
        courses = courses_response.json()
        
        if len(courses) > 0:
            course_id = courses[0]["course_id"]
            response = requests.get(f"{BASE_URL}/api/courses/{course_id}")
            assert response.status_code == 200
            data = response.json()
            assert data["course_id"] == course_id
            assert "title" in data
            assert "lessons" in data
            print(f"✓ Single course GET works for {course_id}")
    
    def test_course_not_found(self):
        """Test 404 for non-existent course"""
        response = requests.get(f"{BASE_URL}/api/courses/nonexistent_course_id")
        assert response.status_code == 404
        print("✓ Non-existent course returns 404")
    
    def test_course_search(self):
        """Test course search functionality"""
        response = requests.get(f"{BASE_URL}/api/courses?search=AI")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Course search returns {len(data)} results for 'AI'")
    
    def test_course_category_filter(self):
        """Test course category filter"""
        response = requests.get(f"{BASE_URL}/api/courses?category=Cloud Computing")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        for course in data:
            assert course["category"] == "Cloud Computing"
        print(f"✓ Category filter returns {len(data)} Cloud Computing courses")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
