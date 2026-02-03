"""
Test file for Certificate Designer Image Upload Feature
Tests the new file upload functionality that replaced URL inputs
"""
import pytest
import requests
import os
import io

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestImageUploadFeature:
    """Tests for the image upload feature in Certificate Designer"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup - get admin token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "admin@bikertechie.com",
            "password": "System55@@"
        })
        assert response.status_code == 200, f"Admin login failed: {response.text}"
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_upload_image_endpoint_exists(self):
        """Test that the upload-image endpoint exists and requires auth"""
        # Test without auth - should fail
        response = requests.post(f"{BASE_URL}/api/admin/upload-image")
        assert response.status_code in [401, 422], "Endpoint should require authentication"
        print("SUCCESS: Upload endpoint exists and requires authentication")
    
    def test_upload_png_image(self):
        """Test uploading a PNG image"""
        # Create a minimal valid PNG file
        png_data = bytes([
            0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,  # PNG signature
            0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,  # IHDR chunk
            0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,  # 1x1 pixel
            0x08, 0x02, 0x00, 0x00, 0x00, 0x90, 0x77, 0x53,
            0xDE, 0x00, 0x00, 0x00, 0x0C, 0x49, 0x44, 0x41,  # IDAT chunk
            0x54, 0x08, 0xD7, 0x63, 0xF8, 0xFF, 0xFF, 0x3F,
            0x00, 0x05, 0xFE, 0x02, 0xFE, 0xDC, 0xCC, 0x59,
            0xE7, 0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4E,  # IEND chunk
            0x44, 0xAE, 0x42, 0x60, 0x82
        ])
        
        files = {'file': ('test_logo.png', io.BytesIO(png_data), 'image/png')}
        response = requests.post(
            f"{BASE_URL}/api/admin/upload-image",
            headers=self.headers,
            files=files
        )
        
        assert response.status_code == 200, f"Upload failed: {response.text}"
        data = response.json()
        
        # Verify response structure
        assert "url" in data, "Response should contain 'url'"
        assert "filename" in data, "Response should contain 'filename'"
        assert "size" in data, "Response should contain 'size'"
        assert "content_type" in data, "Response should contain 'content_type'"
        
        # Verify URL format
        assert data["url"].startswith("/uploads/"), f"URL should start with /uploads/, got: {data['url']}"
        assert data["content_type"] == "image/png", f"Content type should be image/png, got: {data['content_type']}"
        
        print(f"SUCCESS: PNG upload works - URL: {data['url']}")
        
        # Verify file is accessible via /api/uploads
        file_url = f"{BASE_URL}/api{data['url']}"
        file_response = requests.get(file_url)
        assert file_response.status_code == 200, f"Uploaded file not accessible at {file_url}"
        assert file_response.headers.get('content-type') == 'image/png', "File should be served as image/png"
        print(f"SUCCESS: Uploaded file accessible at {file_url}")
    
    def test_upload_jpeg_image(self):
        """Test uploading a JPEG image"""
        # Create a minimal valid JPEG file
        jpeg_data = bytes([
            0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, 0x4A, 0x46,
            0x49, 0x46, 0x00, 0x01, 0x01, 0x00, 0x00, 0x01,
            0x00, 0x01, 0x00, 0x00, 0xFF, 0xDB, 0x00, 0x43,
            0x00, 0x08, 0x06, 0x06, 0x07, 0x06, 0x05, 0x08,
            0x07, 0x07, 0x07, 0x09, 0x09, 0x08, 0x0A, 0x0C,
            0x14, 0x0D, 0x0C, 0x0B, 0x0B, 0x0C, 0x19, 0x12,
            0x13, 0x0F, 0x14, 0x1D, 0x1A, 0x1F, 0x1E, 0x1D,
            0x1A, 0x1C, 0x1C, 0x20, 0x24, 0x2E, 0x27, 0x20,
            0x22, 0x2C, 0x23, 0x1C, 0x1C, 0x28, 0x37, 0x29,
            0x2C, 0x30, 0x31, 0x34, 0x34, 0x34, 0x1F, 0x27,
            0x39, 0x3D, 0x38, 0x32, 0x3C, 0x2E, 0x33, 0x34,
            0x32, 0xFF, 0xC0, 0x00, 0x0B, 0x08, 0x00, 0x01,
            0x00, 0x01, 0x01, 0x01, 0x11, 0x00, 0xFF, 0xC4,
            0x00, 0x1F, 0x00, 0x00, 0x01, 0x05, 0x01, 0x01,
            0x01, 0x01, 0x01, 0x01, 0x00, 0x00, 0x00, 0x00,
            0x00, 0x00, 0x00, 0x00, 0x01, 0x02, 0x03, 0x04,
            0x05, 0x06, 0x07, 0x08, 0x09, 0x0A, 0x0B, 0xFF,
            0xC4, 0x00, 0xB5, 0x10, 0x00, 0x02, 0x01, 0x03,
            0x03, 0x02, 0x04, 0x03, 0x05, 0x05, 0x04, 0x04,
            0x00, 0x00, 0x01, 0x7D, 0x01, 0x02, 0x03, 0x00,
            0x04, 0x11, 0x05, 0x12, 0x21, 0x31, 0x41, 0x06,
            0x13, 0x51, 0x61, 0x07, 0x22, 0x71, 0x14, 0x32,
            0x81, 0x91, 0xA1, 0x08, 0x23, 0x42, 0xB1, 0xC1,
            0x15, 0x52, 0xD1, 0xF0, 0x24, 0x33, 0x62, 0x72,
            0x82, 0x09, 0x0A, 0x16, 0x17, 0x18, 0x19, 0x1A,
            0x25, 0x26, 0x27, 0x28, 0x29, 0x2A, 0x34, 0x35,
            0x36, 0x37, 0x38, 0x39, 0x3A, 0x43, 0x44, 0x45,
            0x46, 0x47, 0x48, 0x49, 0x4A, 0x53, 0x54, 0x55,
            0x56, 0x57, 0x58, 0x59, 0x5A, 0x63, 0x64, 0x65,
            0x66, 0x67, 0x68, 0x69, 0x6A, 0x73, 0x74, 0x75,
            0x76, 0x77, 0x78, 0x79, 0x7A, 0x83, 0x84, 0x85,
            0x86, 0x87, 0x88, 0x89, 0x8A, 0x92, 0x93, 0x94,
            0x95, 0x96, 0x97, 0x98, 0x99, 0x9A, 0xA2, 0xA3,
            0xA4, 0xA5, 0xA6, 0xA7, 0xA8, 0xA9, 0xAA, 0xB2,
            0xB3, 0xB4, 0xB5, 0xB6, 0xB7, 0xB8, 0xB9, 0xBA,
            0xC2, 0xC3, 0xC4, 0xC5, 0xC6, 0xC7, 0xC8, 0xC9,
            0xCA, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7, 0xD8,
            0xD9, 0xDA, 0xE1, 0xE2, 0xE3, 0xE4, 0xE5, 0xE6,
            0xE7, 0xE8, 0xE9, 0xEA, 0xF1, 0xF2, 0xF3, 0xF4,
            0xF5, 0xF6, 0xF7, 0xF8, 0xF9, 0xFA, 0xFF, 0xDA,
            0x00, 0x08, 0x01, 0x01, 0x00, 0x00, 0x3F, 0x00,
            0xFB, 0xD5, 0xDB, 0x20, 0xA8, 0xF1, 0x7F, 0xFF,
            0xD9
        ])
        
        files = {'file': ('test_image.jpg', io.BytesIO(jpeg_data), 'image/jpeg')}
        response = requests.post(
            f"{BASE_URL}/api/admin/upload-image",
            headers=self.headers,
            files=files
        )
        
        assert response.status_code == 200, f"JPEG upload failed: {response.text}"
        data = response.json()
        assert data["content_type"] == "image/jpeg", f"Content type should be image/jpeg, got: {data['content_type']}"
        print(f"SUCCESS: JPEG upload works - URL: {data['url']}")
    
    def test_upload_invalid_file_type(self):
        """Test that invalid file types are rejected"""
        # Try to upload a text file
        files = {'file': ('test.txt', io.BytesIO(b'This is not an image'), 'text/plain')}
        response = requests.post(
            f"{BASE_URL}/api/admin/upload-image",
            headers=self.headers,
            files=files
        )
        
        assert response.status_code == 400, f"Should reject non-image files, got: {response.status_code}"
        print("SUCCESS: Invalid file types are rejected")
    
    def test_upload_requires_admin_auth(self):
        """Test that upload requires admin authentication"""
        # Create a simple PNG
        png_data = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
        files = {'file': ('test.png', io.BytesIO(png_data), 'image/png')}
        
        # Test without token
        response = requests.post(f"{BASE_URL}/api/admin/upload-image", files=files)
        assert response.status_code == 401, "Should require authentication"
        
        # Test with invalid token
        response = requests.post(
            f"{BASE_URL}/api/admin/upload-image",
            headers={"Authorization": "Bearer invalid_token"},
            files=files
        )
        assert response.status_code == 401, "Should reject invalid token"
        print("SUCCESS: Upload requires valid admin authentication")
    
    def test_certificate_template_with_uploaded_image(self):
        """Test saving certificate template with uploaded image URL"""
        # First upload an image
        png_data = bytes([
            0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,
            0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,
            0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
            0x08, 0x02, 0x00, 0x00, 0x00, 0x90, 0x77, 0x53,
            0xDE, 0x00, 0x00, 0x00, 0x0C, 0x49, 0x44, 0x41,
            0x54, 0x08, 0xD7, 0x63, 0xF8, 0xFF, 0xFF, 0x3F,
            0x00, 0x05, 0xFE, 0x02, 0xFE, 0xDC, 0xCC, 0x59,
            0xE7, 0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4E,
            0x44, 0xAE, 0x42, 0x60, 0x82
        ])
        
        files = {'file': ('logo.png', io.BytesIO(png_data), 'image/png')}
        upload_response = requests.post(
            f"{BASE_URL}/api/admin/upload-image",
            headers=self.headers,
            files=files
        )
        assert upload_response.status_code == 200
        uploaded_url = f"{BASE_URL}/api{upload_response.json()['url']}"
        
        # Update certificate template with uploaded image
        template_update = {
            "logo_url": uploaded_url,
            "academy_name": "Test Academy"
        }
        
        response = requests.put(
            f"{BASE_URL}/api/admin/certificate-template",
            headers={**self.headers, "Content-Type": "application/json"},
            json=template_update
        )
        
        assert response.status_code == 200, f"Template update failed: {response.text}"
        data = response.json()
        assert data["logo_url"] == uploaded_url, "Logo URL should be saved"
        print(f"SUCCESS: Certificate template saved with uploaded image URL: {uploaded_url}")
        
        # Verify template can be retrieved
        get_response = requests.get(f"{BASE_URL}/api/certificate-template")
        assert get_response.status_code == 200
        template = get_response.json()
        assert template["logo_url"] == uploaded_url, "Logo URL should persist"
        print("SUCCESS: Template with uploaded image URL persists correctly")


class TestCertificateTemplateAPI:
    """Tests for certificate template API"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup - get admin token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "admin@bikertechie.com",
            "password": "System55@@"
        })
        assert response.status_code == 200
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_get_certificate_template(self):
        """Test getting certificate template"""
        response = requests.get(f"{BASE_URL}/api/certificate-template")
        assert response.status_code == 200
        data = response.json()
        
        # Verify required fields exist
        required_fields = [
            "academy_name", "logo_url", "background_color", "primary_color",
            "secondary_color", "text_color", "title_text", "signature_name"
        ]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"
        
        print("SUCCESS: Certificate template GET works")
    
    def test_update_certificate_template(self):
        """Test updating certificate template"""
        update_data = {
            "academy_name": "Test Academy Updated",
            "primary_color": "#FF0000"
        }
        
        response = requests.put(
            f"{BASE_URL}/api/admin/certificate-template",
            headers={**self.headers, "Content-Type": "application/json"},
            json=update_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["academy_name"] == "Test Academy Updated"
        assert data["primary_color"] == "#FF0000"
        print("SUCCESS: Certificate template PUT works")
    
    def test_reset_certificate_template(self):
        """Test resetting certificate template to default"""
        response = requests.post(
            f"{BASE_URL}/api/admin/certificate-template/reset",
            headers=self.headers
        )
        
        assert response.status_code == 200
        print("SUCCESS: Certificate template reset works")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
