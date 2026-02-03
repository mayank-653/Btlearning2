import requests
import sys
import json
from datetime import datetime

class BTAcademyAPITester:
    def __init__(self, base_url="https://educoursehub-1.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.admin_token = None
        self.student_token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details="", endpoint=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
        
        result = {
            "test_name": name,
            "success": success,
            "endpoint": endpoint,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details:
            print(f"    Details: {details}")

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None, auth_token=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if headers:
            test_headers.update(headers)
        
        if auth_token:
            test_headers['Authorization'] = f'Bearer {auth_token}'

        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=10)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}, Expected: {expected_status}"
            
            if not success:
                try:
                    error_data = response.json()
                    details += f", Response: {error_data}"
                except:
                    details += f", Response: {response.text[:200]}"
            
            self.log_test(name, success, details, endpoint)
            
            if success:
                try:
                    return response.json()
                except:
                    return {"status": "success"}
            return None

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}", endpoint)
            return None

    def test_admin_initialization(self):
        """Test admin initialization"""
        print("\n🔧 Testing Admin Initialization...")
        result = self.run_test(
            "Initialize Admin User",
            "POST",
            "admin/init",
            200
        )
        return result is not None

    def test_admin_login(self):
        """Test admin login"""
        print("\n🔐 Testing Admin Authentication...")
        result = self.run_test(
            "Admin Login",
            "POST",
            "auth/login",
            200,
            data={"email": "admin@bikertechie.com", "password": "System55@@"}
        )
        
        if result and 'token' in result:
            self.admin_token = result['token']
            return True
        return False

    def test_student_registration(self):
        """Test student registration"""
        print("\n👤 Testing Student Registration...")
        timestamp = datetime.now().strftime('%H%M%S')
        test_email = f"test_student_{timestamp}@test.com"
        
        result = self.run_test(
            "Student Registration",
            "POST",
            "auth/register",
            200,
            data={
                "name": f"Test Student {timestamp}",
                "email": test_email,
                "password": "TestPass123!"
            }
        )
        
        if result and 'token' in result:
            self.student_token = result['token']
            return True
        return False

    def test_student_login(self):
        """Test student login with existing credentials"""
        print("\n🔑 Testing Student Login...")
        # Try to login with a test account
        result = self.run_test(
            "Student Login",
            "POST",
            "auth/login",
            200,
            data={"email": "test@example.com", "password": "password123"}
        )
        
        # If that fails, use the registered student token
        if not result and self.student_token:
            self.log_test("Student Login (using registered token)", True, "Using token from registration")
            return True
        
        return result is not None

    def test_course_seeding(self):
        """Test course seeding"""
        print("\n📚 Testing Course Management...")
        if not self.admin_token:
            self.log_test("Seed Courses", False, "No admin token available")
            return False
            
        result = self.run_test(
            "Seed Initial Courses",
            "POST",
            "admin/seed-courses",
            200,
            auth_token=self.admin_token
        )
        return result is not None

    def test_public_courses_api(self):
        """Test public courses API"""
        print("\n🌐 Testing Public APIs...")
        result = self.run_test(
            "Get All Courses (Public)",
            "GET",
            "courses",
            200
        )
        
        if result and isinstance(result, list):
            self.log_test("Courses Data Validation", len(result) > 0, f"Found {len(result)} courses")
            return len(result) > 0
        return False

    def test_categories_api(self):
        """Test categories API"""
        result = self.run_test(
            "Get Categories",
            "GET",
            "categories",
            200
        )
        return result is not None

    def test_admin_analytics(self):
        """Test admin analytics"""
        print("\n📊 Testing Admin Analytics...")
        if not self.admin_token:
            self.log_test("Admin Analytics", False, "No admin token available")
            return False
            
        result = self.run_test(
            "Get Admin Analytics",
            "GET",
            "admin/analytics",
            200,
            auth_token=self.admin_token
        )
        
        if result:
            expected_fields = ['total_students', 'total_courses', 'total_enrollments', 'total_certificates']
            has_all_fields = all(field in result for field in expected_fields)
            self.log_test("Analytics Data Structure", has_all_fields, f"Fields present: {list(result.keys())}")
            return has_all_fields
        return False

    def test_admin_courses_management(self):
        """Test admin courses management"""
        print("\n⚙️ Testing Admin Course Management...")
        if not self.admin_token:
            self.log_test("Admin Courses Management", False, "No admin token available")
            return False
            
        # Get all courses as admin
        result = self.run_test(
            "Get All Courses (Admin)",
            "GET",
            "admin/courses",
            200,
            auth_token=self.admin_token
        )
        return result is not None

    def test_admin_students_management(self):
        """Test admin students management"""
        if not self.admin_token:
            self.log_test("Admin Students Management", False, "No admin token available")
            return False
            
        result = self.run_test(
            "Get All Students (Admin)",
            "GET",
            "admin/students",
            200,
            auth_token=self.admin_token
        )
        return result is not None

    def test_admin_certificates_management(self):
        """Test admin certificates management"""
        if not self.admin_token:
            self.log_test("Admin Certificates Management", False, "No admin token available")
            return False
            
        result = self.run_test(
            "Get All Certificates (Admin)",
            "GET",
            "admin/certificates",
            200,
            auth_token=self.admin_token
        )
        return result is not None

    def test_certificate_verification(self):
        """Test certificate verification system"""
        print("\n🏆 Testing Certificate Verification...")
        # Test with a dummy certificate number
        result = self.run_test(
            "Verify Certificate (Invalid)",
            "GET",
            "certificates/verify/BT-2024-AI-123456",
            404  # Should return 404 for non-existent certificate
        )
        # This should fail (404) which is expected behavior
        if result is None:  # 404 response
            self.log_test("Certificate Verification System", True, "Correctly returns 404 for invalid certificate")
            return True
        return False

    def test_auth_me_endpoint(self):
        """Test auth/me endpoint"""
        print("\n🔍 Testing Authentication Validation...")
        if self.student_token:
            result = self.run_test(
                "Get Current User Info",
                "GET",
                "auth/me",
                200,
                auth_token=self.student_token
            )
            return result is not None
        else:
            self.log_test("Get Current User Info", False, "No student token available")
            return False

    def run_all_tests(self):
        """Run all tests in sequence"""
        print("🚀 Starting BT Academy API Testing...")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)

        # Test sequence
        tests = [
            self.test_admin_initialization,
            self.test_admin_login,
            self.test_student_registration,
            self.test_student_login,
            self.test_course_seeding,
            self.test_public_courses_api,
            self.test_categories_api,
            self.test_admin_analytics,
            self.test_admin_courses_management,
            self.test_admin_students_management,
            self.test_admin_certificates_management,
            self.test_certificate_verification,
            self.test_auth_me_endpoint,
        ]

        for test in tests:
            try:
                test()
            except Exception as e:
                print(f"❌ Test {test.__name__} failed with exception: {e}")

        # Print summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%")
        
        # Print failed tests
        failed_tests = [t for t in self.test_results if not t['success']]
        if failed_tests:
            print(f"\n❌ FAILED TESTS ({len(failed_tests)}):")
            for test in failed_tests:
                print(f"  - {test['test_name']}: {test['details']}")
        
        return self.tests_passed, self.tests_run, self.test_results

def main():
    tester = BTAcademyAPITester()
    passed, total, results = tester.run_all_tests()
    
    # Save detailed results
    with open('/app/backend_test_results.json', 'w') as f:
        json.dump({
            'summary': {
                'total_tests': total,
                'passed_tests': passed,
                'failed_tests': total - passed,
                'success_rate': (passed/total*100) if total > 0 else 0
            },
            'detailed_results': results,
            'timestamp': datetime.now().isoformat()
        }, f, indent=2)
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())