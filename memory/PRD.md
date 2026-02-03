# BT Academy - Learning Management System PRD

## Original Problem Statement
Build a complete online course platform named BT Academy with a modern, responsive, and user-friendly interface. The platform supports Admin and Student roles with course management, Razorpay payments, progress tracking, and certificate generation.

## User Personas
1. **Admin** - Manages courses, coupons, students, enrollments, and certificates
2. **Student** - Browses courses, enrolls via payment, learns, tracks progress, earns certificates

## Core Requirements (Static)
- Secure authentication (JWT + Google OAuth)
- Course CRUD with video lessons (upload + embed)
- Razorpay payment integration
- Discount coupon system
- Progress tracking per enrollment
- Certificate generation with unique IDs (e.g., BT-2026-AI-000123)
- Certificate verification system
- Certificate template customization
- Role-based access control
- Responsive design

## What's Been Implemented ✅
**Date: February 3, 2026**

### Backend (FastAPI)
- User authentication (register, login, JWT tokens, Google OAuth via Emergent Auth)
- Course CRUD APIs with lessons (add, edit, delete lessons)
- **Coupon system**: Create, edit, delete coupons with percentage/fixed discounts, validity dates, usage limits
- Coupon validation endpoint
- Enrollment management with coupon support
- Payment order creation with discount calculation (Razorpay LIVE keys configured)
- Progress tracking API
- Certificate generation with unique numbers
- **Certificate Template APIs**: GET, PUT, Reset template settings
- Admin analytics API
- Seed courses endpoint (10 pre-added courses)

### Frontend (React + Tailwind + Shadcn UI)
- Landing page with hero, features, course preview, CTA
- Student authentication (Login/Signup with JWT + Google OAuth)
- Course catalog with search and category filters
- Course detail page with:
  - Curriculum accordion
  - **Coupon input field** with live discount preview
  - Discounted price display
- Course learning page with video player (ReactPlayer)
- Student dashboard with progress stats
- Certificate view and download (now uses dynamic template!)
- Certificate verification page
- **Admin portal:**
  - Admin login page
  - Admin dashboard with analytics charts
  - Course management (CRUD)
  - **Course content editor** - Full lesson management:
    - Edit course details (title, description, price, image, category, difficulty)
    - Add/Edit/Delete lessons
    - Support for embedded videos (YouTube, Vimeo) and direct URLs
    - Lesson duration tracking
    - Live course preview
  - **Coupon management** - Full CRUD:
    - Create coupons with percentage or fixed discount
    - Set min purchase, max discount cap
    - Set validity dates (valid from/until)
    - Set usage limits
    - Apply to specific courses or all courses
    - Toggle active/inactive status
    - Track usage count
  - Student management
  - Certificate management (view, verify, reissue)
  - **Certificate Designer** ✅ UPDATED:
    - Customize certificate colors (Primary, Secondary, Text, Accent, Background, Border)
    - Select font family (Outfit, Playfair Display, Georgia, Times New Roman, Arial)
    - Select border style (Solid, Double, Dashed, None)
    - Customize text (Academy name, title, subtitle, description)
    - **Direct image upload** (drag & drop) for:
      - Academy Logo (max 2MB)
      - Background Image (max 3MB)
      - Seal Image (max 2MB)
      - Signature Image (max 1MB)
    - Toggle seal visibility
    - Live preview with real-time updates
    - Save template to database
    - Reset to default option

### Pre-Added Courses (10)
1. Generative AI Fundamentals - ₹4,999
2. Digital Marketing Certification - ₹3,999
3. Basic Computer Course A to Z - ₹1,999
4. Data Analyst Professional - ₹5,999
5. Data Science Fundamentals - ₹5,499
6. Web Development Guide - ₹4,499
7. Machine Learning Engineer - ₹6,999
8. Google Cloud Certifications - ₹5,999
9. AWS Certifications - ₹5,999
10. Microsoft Certifications - ₹5,499

### Sample Coupon
- **SAVE30** - 30% discount, No expiry, Active

## Credentials
- **Admin Login**: admin@bikertechie.com / System55@@
- **Razorpay**: LIVE keys configured

## Tech Stack
- **Frontend**: React 19, Tailwind CSS, Shadcn UI, Framer Motion, ReactPlayer
- **Backend**: FastAPI, Motor (MongoDB async), Razorpay SDK
- **Database**: MongoDB
- **Auth**: JWT + Emergent Google OAuth
- **Payment**: Razorpay (LIVE)

## Prioritized Backlog

### P0 (Critical) - Done ✅
- [x] User authentication
- [x] Course display
- [x] Razorpay payment integration
- [x] Discount coupon system
- [x] Enrollment system
- [x] Progress tracking
- [x] Certificate generation
- [x] Course content management (add/edit/delete lessons)
- [x] Certificate template customization

### P1 (High Priority) - Remaining
- [ ] Email notifications (enrollment confirmation, certificate issued)
- [ ] Password reset via email
- [ ] Course ratings and reviews
- [ ] Student profile editing
- [ ] Bulk coupon generation

### P2 (Nice to Have)
- [ ] Course completion reminders
- [ ] Discussion forums per course
- [ ] Quiz/assessment system
- [ ] Instructor dashboard
- [ ] Course bundles/discounts
- [ ] Referral system

## Next Tasks
1. Add email notifications for enrollment/certificate
2. Implement course ratings and reviews
3. Add quiz/assessment feature per lesson
4. Create instructor role for course creation

## Code Architecture
```
/app/
├── backend/
│   ├── .env (MONGO_URL, RAZORPAY keys, JWT_SECRET)
│   ├── requirements.txt
│   ├── server.py (FastAPI with all routes)
│   └── tests/
│       └── test_certificate_designer.py
├── frontend/
│   ├── .env (REACT_APP_BACKEND_URL)
│   ├── package.json
│   └── src/
│       ├── App.js (Routes)
│       ├── components/ui/ (Shadcn components)
│       └── pages/
│           ├── AdminCertificateDesigner.jsx ✅
│           ├── AdminCertificates.jsx
│           ├── AdminCoupons.jsx
│           ├── AdminCourseEditor.jsx
│           ├── AdminCourses.jsx
│           ├── AdminDashboard.jsx
│           ├── AdminLogin.jsx
│           ├── AdminStudents.jsx
│           ├── Certificate.jsx (uses dynamic template)
│           ├── CertificateVerify.jsx
│           ├── CourseCatalog.jsx
│           ├── CourseDetail.jsx
│           ├── CourseLearning.jsx
│           ├── Landing.jsx
│           ├── Login.jsx
│           └── StudentDashboard.jsx
└── test_reports/
    ├── iteration_1.json
    ├── iteration_2.json
    └── iteration_3.json
```

## Key API Endpoints
- `/api/auth/register`, `/api/auth/login` - Student auth
- `/api/auth/admin/login` - Admin auth
- `/api/courses`, `/api/courses/{id}` - Course listing
- `/api/admin/courses` - Admin course CRUD
- `/api/admin/courses/{id}/lessons` - Lesson management
- `/api/admin/coupons` - Coupon CRUD
- `/api/coupons/validate` - Validate coupon
- `/api/payments/create-order`, `/api/payments/verify` - Razorpay
- `/api/enrollments`, `/api/enrollments/{id}/progress` - Enrollment & progress
- `/api/certificates`, `/api/certificates/verify/{number}` - Certificates
- `/api/certificate-template` - GET template (public)
- `/api/admin/certificate-template` - PUT template, POST reset (admin)
- `/api/admin/upload-image` - POST image upload (admin) ✅ NEW
- `/api/uploads/{filename}` - Static file serving for uploaded images ✅ NEW
- `/api/admin/analytics` - Dashboard stats
