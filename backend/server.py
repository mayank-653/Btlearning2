from fastapi import FastAPI, APIRouter, HTTPException, Depends, Request, Response, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt
import razorpay
import hmac
import hashlib
import random
import string
import shutil
import base64

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Razorpay client
RAZORPAY_KEY_ID = os.environ.get('RAZORPAY_KEY_ID', '')
RAZORPAY_KEY_SECRET = os.environ.get('RAZORPAY_KEY_SECRET', '')
razorpay_client = None
if RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET:
    razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

# JWT Secret
JWT_SECRET = os.environ.get('JWT_SECRET', 'bt-academy-secret-key-2024')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24 * 7  # 7 days

# Create uploads directory
UPLOADS_DIR = ROOT_DIR / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)

# Create the main app
app = FastAPI(title="BT Academy API")

# Mount static files for uploads - using /api/uploads to work with Kubernetes ingress routing
app.mount("/api/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ===================== MODELS =====================

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    user_id: str
    name: str
    email: str
    role: str
    picture: Optional[str] = None
    created_at: datetime

class LessonCreate(BaseModel):
    title: str
    description: str
    video_type: str  # 'upload' or 'embed'
    video_url: str
    duration_minutes: int = 0
    order: int = 0

class LessonResponse(BaseModel):
    lesson_id: str
    title: str
    description: str
    video_type: str
    video_url: str
    duration_minutes: int
    order: int

class CourseCreate(BaseModel):
    title: str
    description: str
    short_description: str
    price: float
    currency: str = "INR"
    image_url: str
    category: str
    difficulty: str = "Beginner"
    duration_hours: int = 0
    is_published: bool = True
    lessons: List[LessonCreate] = []

class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    short_description: Optional[str] = None
    price: Optional[float] = None
    image_url: Optional[str] = None
    category: Optional[str] = None
    difficulty: Optional[str] = None
    duration_hours: Optional[int] = None
    is_published: Optional[bool] = None

class CourseResponse(BaseModel):
    course_id: str
    title: str
    description: str
    short_description: str
    price: float
    currency: str
    image_url: str
    category: str
    difficulty: str
    duration_hours: int
    is_published: bool
    lessons: List[LessonResponse] = []
    created_at: datetime
    total_lessons: int = 0
    total_enrolled: int = 0

class EnrollmentResponse(BaseModel):
    enrollment_id: str
    user_id: str
    course_id: str
    payment_id: str
    progress: float
    completed_lessons: List[str]
    is_completed: bool
    enrolled_at: datetime
    completed_at: Optional[datetime] = None

class PaymentCreate(BaseModel):
    course_id: str
    coupon_code: Optional[str] = None

class PaymentVerify(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str
    course_id: str
    coupon_code: Optional[str] = None

class ProgressUpdate(BaseModel):
    lesson_id: str

# Coupon Models
class CouponCreate(BaseModel):
    code: str
    discount_type: str  # 'percentage' or 'fixed'
    discount_value: float
    min_purchase: float = 0
    max_discount: Optional[float] = None  # For percentage coupons
    valid_from: Optional[str] = None
    valid_until: Optional[str] = None
    usage_limit: Optional[int] = None
    is_active: bool = True
    applicable_courses: List[str] = []  # Empty means all courses

class CouponUpdate(BaseModel):
    discount_type: Optional[str] = None
    discount_value: Optional[float] = None
    min_purchase: Optional[float] = None
    max_discount: Optional[float] = None
    valid_from: Optional[str] = None
    valid_until: Optional[str] = None
    usage_limit: Optional[int] = None
    is_active: Optional[bool] = None
    applicable_courses: Optional[List[str]] = None

class CouponValidate(BaseModel):
    code: str
    course_id: str

# Certificate Template Model
class CertificateTemplateUpdate(BaseModel):
    academy_name: Optional[str] = None
    logo_url: Optional[str] = None
    background_color: Optional[str] = None
    background_image_url: Optional[str] = None
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    text_color: Optional[str] = None
    accent_color: Optional[str] = None
    title_text: Optional[str] = None
    subtitle_text: Optional[str] = None
    description_text: Optional[str] = None
    signature_image_url: Optional[str] = None
    signature_name: Optional[str] = None
    signature_title: Optional[str] = None
    seal_image_url: Optional[str] = None
    show_seal: Optional[bool] = None
    font_family: Optional[str] = None
    border_style: Optional[str] = None
    border_color: Optional[str] = None

class CertificateResponse(BaseModel):
    certificate_id: str
    certificate_number: str
    user_id: str
    user_name: str
    course_id: str
    course_title: str
    completion_date: datetime
    issued_at: datetime

class PasswordReset(BaseModel):
    email: EmailStr
    new_password: str

# ===================== HELPER FUNCTIONS =====================

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_jwt_token(user_id: str, email: str, role: str) -> str:
    expiry = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    payload = {
        "user_id": user_id,
        "email": email,
        "role": role,
        "exp": expiry
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def decode_jwt_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(request: Request) -> dict:
    # Check cookie first
    session_token = request.cookies.get("session_token")
    if session_token:
        session = await db.user_sessions.find_one({"session_token": session_token}, {"_id": 0})
        if session:
            expires_at = session.get("expires_at")
            if isinstance(expires_at, str):
                expires_at = datetime.fromisoformat(expires_at)
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            if expires_at > datetime.now(timezone.utc):
                user = await db.users.find_one({"user_id": session["user_id"]}, {"_id": 0})
                if user:
                    return user
    
    # Check Authorization header
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
        try:
            payload = decode_jwt_token(token)
            user = await db.users.find_one({"user_id": payload["user_id"]}, {"_id": 0})
            if user:
                return user
        except:
            pass
    
    raise HTTPException(status_code=401, detail="Not authenticated")

async def get_admin_user(request: Request) -> dict:
    user = await get_current_user(request)
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user

def generate_certificate_number(course_title: str) -> str:
    year = datetime.now().year
    # Create course code from title
    words = course_title.split()[:2]
    code = ''.join([w[0].upper() for w in words if w])
    if not code:
        code = "BT"
    # Random 6-digit number
    random_num = ''.join(random.choices(string.digits, k=6))
    return f"BT-{year}-{code}-{random_num}"

async def validate_coupon(code: str, course_id: str, original_price: float) -> dict:
    """Validate coupon and calculate discount"""
    coupon = await db.coupons.find_one({"code": code.upper(), "is_active": True}, {"_id": 0})
    
    if not coupon:
        return {"valid": False, "error": "Invalid coupon code"}
    
    # Check validity dates
    now = datetime.now(timezone.utc)
    if coupon.get("valid_from"):
        valid_from = datetime.fromisoformat(coupon["valid_from"].replace('Z', '+00:00'))
        if now < valid_from:
            return {"valid": False, "error": "Coupon not yet active"}
    
    if coupon.get("valid_until"):
        valid_until = datetime.fromisoformat(coupon["valid_until"].replace('Z', '+00:00'))
        if now > valid_until:
            return {"valid": False, "error": "Coupon has expired"}
    
    # Check usage limit
    if coupon.get("usage_limit"):
        usage_count = await db.coupon_usage.count_documents({"coupon_id": coupon["coupon_id"]})
        if usage_count >= coupon["usage_limit"]:
            return {"valid": False, "error": "Coupon usage limit reached"}
    
    # Check minimum purchase
    if original_price < coupon.get("min_purchase", 0):
        return {"valid": False, "error": f"Minimum purchase of ₹{coupon['min_purchase']} required"}
    
    # Check applicable courses
    if coupon.get("applicable_courses") and len(coupon["applicable_courses"]) > 0:
        if course_id not in coupon["applicable_courses"]:
            return {"valid": False, "error": "Coupon not applicable for this course"}
    
    # Calculate discount
    if coupon["discount_type"] == "percentage":
        discount = (original_price * coupon["discount_value"]) / 100
        if coupon.get("max_discount"):
            discount = min(discount, coupon["max_discount"])
    else:  # fixed
        discount = coupon["discount_value"]
    
    # Ensure discount doesn't exceed price
    discount = min(discount, original_price)
    final_price = original_price - discount
    
    return {
        "valid": True,
        "coupon_id": coupon["coupon_id"],
        "code": coupon["code"],
        "discount_type": coupon["discount_type"],
        "discount_value": coupon["discount_value"],
        "discount_amount": round(discount, 2),
        "original_price": original_price,
        "final_price": round(final_price, 2)
    }

# ===================== AUTH ROUTES =====================

@api_router.post("/auth/register", response_model=dict)
async def register(user: UserCreate):
    existing = await db.users.find_one({"email": user.email}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = f"user_{uuid.uuid4().hex[:12]}"
    user_doc = {
        "user_id": user_id,
        "name": user.name,
        "email": user.email,
        "password": hash_password(user.password),
        "role": "student",
        "picture": None,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(user_doc)
    
    token = create_jwt_token(user_id, user.email, "student")
    user_doc.pop("password")
    user_doc.pop("_id", None)
    
    return {"token": token, "user": user_doc}

@api_router.post("/auth/login", response_model=dict)
async def login(user: UserLogin, response: Response):
    db_user = await db.users.find_one({"email": user.email}, {"_id": 0})
    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_jwt_token(db_user["user_id"], db_user["email"], db_user["role"])
    
    # Create session
    session_token = f"session_{uuid.uuid4().hex}"
    session_doc = {
        "user_id": db_user["user_id"],
        "session_token": session_token,
        "expires_at": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.user_sessions.insert_one(session_doc)
    
    # Set cookie
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=7 * 24 * 60 * 60
    )
    
    db_user.pop("password")
    return {"token": token, "user": db_user}

@api_router.get("/auth/me")
async def get_me(request: Request):
    user = await get_current_user(request)
    user.pop("password", None)
    return user

@api_router.post("/auth/logout")
async def logout(request: Request, response: Response):
    session_token = request.cookies.get("session_token")
    if session_token:
        await db.user_sessions.delete_one({"session_token": session_token})
    response.delete_cookie(key="session_token", path="/")
    return {"message": "Logged out successfully"}

@api_router.post("/auth/session")
async def handle_session(request: Request, response: Response):
    """Handle Google OAuth session from Emergent Auth"""
    body = await request.json()
    session_id = body.get("session_id")
    
    if not session_id:
        raise HTTPException(status_code=400, detail="Session ID required")
    
    import requests
    try:
        auth_response = requests.get(
            "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
            headers={"X-Session-ID": session_id}
        )
        if auth_response.status_code != 200:
            raise HTTPException(status_code=401, detail="Invalid session")
        
        auth_data = auth_response.json()
        email = auth_data.get("email")
        name = auth_data.get("name")
        picture = auth_data.get("picture")
        
        # Check if user exists
        existing_user = await db.users.find_one({"email": email}, {"_id": 0})
        
        if existing_user:
            user_id = existing_user["user_id"]
            # Update user info
            await db.users.update_one(
                {"user_id": user_id},
                {"$set": {"name": name, "picture": picture}}
            )
        else:
            # Create new user
            user_id = f"user_{uuid.uuid4().hex[:12]}"
            user_doc = {
                "user_id": user_id,
                "name": name,
                "email": email,
                "password": "",
                "role": "student",
                "picture": picture,
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            await db.users.insert_one(user_doc)
        
        # Create session
        session_token = f"session_{uuid.uuid4().hex}"
        session_doc = {
            "user_id": user_id,
            "session_token": session_token,
            "expires_at": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.user_sessions.insert_one(session_doc)
        
        # Set cookie
        response.set_cookie(
            key="session_token",
            value=session_token,
            httponly=True,
            secure=True,
            samesite="none",
            path="/",
            max_age=7 * 24 * 60 * 60
        )
        
        user = await db.users.find_one({"user_id": user_id}, {"_id": 0})
        user.pop("password", None)
        
        token = create_jwt_token(user_id, email, user.get("role", "student"))
        
        return {"token": token, "user": user}
    except Exception as e:
        logger.error(f"Session handling error: {e}")
        raise HTTPException(status_code=500, detail="Session processing failed")

@api_router.post("/auth/reset-password")
async def reset_password(data: PasswordReset):
    user = await db.users.find_one({"email": data.email}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    await db.users.update_one(
        {"email": data.email},
        {"$set": {"password": hash_password(data.new_password)}}
    )
    return {"message": "Password reset successfully"}

# ===================== COURSE ROUTES =====================

@api_router.get("/courses", response_model=List[dict])
async def get_courses(category: Optional[str] = None, search: Optional[str] = None):
    query = {"is_published": True}
    if category and category != "all":
        query["category"] = category
    
    courses = await db.courses.find(query, {"_id": 0}).to_list(100)
    
    if search:
        search_lower = search.lower()
        courses = [c for c in courses if search_lower in c["title"].lower() or search_lower in c.get("description", "").lower()]
    
    # Get enrollment counts
    for course in courses:
        count = await db.enrollments.count_documents({"course_id": course["course_id"]})
        course["total_enrolled"] = count
        course["total_lessons"] = len(course.get("lessons", []))
    
    return courses

@api_router.get("/courses/{course_id}")
async def get_course(course_id: str):
    course = await db.courses.find_one({"course_id": course_id}, {"_id": 0})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    count = await db.enrollments.count_documents({"course_id": course_id})
    course["total_enrolled"] = count
    course["total_lessons"] = len(course.get("lessons", []))
    return course

@api_router.get("/categories")
async def get_categories():
    courses = await db.courses.find({"is_published": True}, {"category": 1, "_id": 0}).to_list(100)
    categories = list(set([c["category"] for c in courses if c.get("category")]))
    return categories

# ===================== ADMIN COURSE ROUTES =====================

@api_router.post("/admin/courses", response_model=dict)
async def create_course(course: CourseCreate, admin: dict = Depends(get_admin_user)):
    course_id = f"course_{uuid.uuid4().hex[:12]}"
    
    lessons = []
    for idx, lesson in enumerate(course.lessons):
        lessons.append({
            "lesson_id": f"lesson_{uuid.uuid4().hex[:8]}",
            "title": lesson.title,
            "description": lesson.description,
            "video_type": lesson.video_type,
            "video_url": lesson.video_url,
            "duration_minutes": lesson.duration_minutes,
            "order": idx
        })
    
    course_doc = {
        "course_id": course_id,
        "title": course.title,
        "description": course.description,
        "short_description": course.short_description,
        "price": course.price,
        "currency": course.currency,
        "image_url": course.image_url,
        "category": course.category,
        "difficulty": course.difficulty,
        "duration_hours": course.duration_hours,
        "is_published": course.is_published,
        "lessons": lessons,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "created_by": admin["user_id"]
    }
    
    await db.courses.insert_one(course_doc)
    course_doc.pop("_id", None)
    return course_doc

@api_router.put("/admin/courses/{course_id}")
async def update_course(course_id: str, course: CourseUpdate, admin: dict = Depends(get_admin_user)):
    update_data = {k: v for k, v in course.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.courses.update_one({"course_id": course_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Course not found")
    
    updated = await db.courses.find_one({"course_id": course_id}, {"_id": 0})
    return updated

@api_router.delete("/admin/courses/{course_id}")
async def delete_course(course_id: str, admin: dict = Depends(get_admin_user)):
    result = await db.courses.delete_one({"course_id": course_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Course not found")
    return {"message": "Course deleted"}

@api_router.post("/admin/courses/{course_id}/lessons")
async def add_lesson(course_id: str, lesson: LessonCreate, admin: dict = Depends(get_admin_user)):
    course = await db.courses.find_one({"course_id": course_id}, {"_id": 0})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    lesson_doc = {
        "lesson_id": f"lesson_{uuid.uuid4().hex[:8]}",
        "title": lesson.title,
        "description": lesson.description,
        "video_type": lesson.video_type,
        "video_url": lesson.video_url,
        "duration_minutes": lesson.duration_minutes,
        "order": len(course.get("lessons", []))
    }
    
    await db.courses.update_one(
        {"course_id": course_id},
        {"$push": {"lessons": lesson_doc}}
    )
    
    return lesson_doc

@api_router.put("/admin/courses/{course_id}/lessons/{lesson_id}")
async def update_lesson(course_id: str, lesson_id: str, lesson: LessonCreate, admin: dict = Depends(get_admin_user)):
    course = await db.courses.find_one({"course_id": course_id}, {"_id": 0})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    # Find and update the lesson
    lessons = course.get("lessons", [])
    lesson_found = False
    for i, l in enumerate(lessons):
        if l["lesson_id"] == lesson_id:
            lessons[i] = {
                **l,
                "title": lesson.title,
                "description": lesson.description,
                "video_type": lesson.video_type,
                "video_url": lesson.video_url,
                "duration_minutes": lesson.duration_minutes
            }
            lesson_found = True
            break
    
    if not lesson_found:
        raise HTTPException(status_code=404, detail="Lesson not found")
    
    await db.courses.update_one(
        {"course_id": course_id},
        {"$set": {"lessons": lessons}}
    )
    
    return {"message": "Lesson updated", "lesson": lessons[i]}

@api_router.delete("/admin/courses/{course_id}/lessons/{lesson_id}")
async def delete_lesson(course_id: str, lesson_id: str, admin: dict = Depends(get_admin_user)):
    result = await db.courses.update_one(
        {"course_id": course_id},
        {"$pull": {"lessons": {"lesson_id": lesson_id}}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Course not found")
    return {"message": "Lesson deleted"}

@api_router.get("/admin/courses")
async def get_all_courses_admin(admin: dict = Depends(get_admin_user)):
    courses = await db.courses.find({}, {"_id": 0}).to_list(100)
    for course in courses:
        count = await db.enrollments.count_documents({"course_id": course["course_id"]})
        course["total_enrolled"] = count
        course["total_lessons"] = len(course.get("lessons", []))
    return courses

# ===================== PAYMENT ROUTES =====================

@api_router.post("/coupons/validate")
async def validate_coupon_endpoint(data: CouponValidate, user: dict = Depends(get_current_user)):
    """Validate a coupon code for a specific course"""
    course = await db.courses.find_one({"course_id": data.course_id}, {"_id": 0})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    result = await validate_coupon(data.code, data.course_id, course["price"])
    return result

@api_router.post("/payments/create-order")
async def create_payment_order(payment: PaymentCreate, user: dict = Depends(get_current_user)):
    course = await db.courses.find_one({"course_id": payment.course_id}, {"_id": 0})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    # Check if already enrolled
    existing = await db.enrollments.find_one({
        "user_id": user["user_id"],
        "course_id": payment.course_id
    }, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled in this course")
    
    # Calculate price with coupon discount
    original_price = course["price"]
    final_price = original_price
    discount_amount = 0
    coupon_id = None
    
    if payment.coupon_code:
        coupon_result = await validate_coupon(payment.coupon_code, payment.course_id, original_price)
        if coupon_result["valid"]:
            final_price = coupon_result["final_price"]
            discount_amount = coupon_result["discount_amount"]
            coupon_id = coupon_result["coupon_id"]
        else:
            raise HTTPException(status_code=400, detail=coupon_result["error"])
    
    # DEMO MODE: If Razorpay not configured, allow free enrollment
    if not razorpay_client:
        enrollment_doc = {
            "enrollment_id": f"enroll_{uuid.uuid4().hex[:12]}",
            "user_id": user["user_id"],
            "course_id": payment.course_id,
            "payment_id": "demo_free_enrollment",
            "progress": 0,
            "completed_lessons": [],
            "is_completed": False,
            "enrolled_at": datetime.now(timezone.utc).isoformat(),
            "completed_at": None,
            "coupon_code": payment.coupon_code,
            "discount_amount": discount_amount
        }
        await db.enrollments.insert_one(enrollment_doc)
        return {"demo_mode": True, "enrollment_id": enrollment_doc["enrollment_id"], "message": "Free enrollment (demo mode)"}
    
    # Create Razorpay order with discounted price
    amount_paise = int(final_price * 100)
    order_data = {
        "amount": amount_paise,
        "currency": course.get("currency", "INR"),
        "payment_capture": 1,
        "notes": {
            "course_id": payment.course_id,
            "user_id": user["user_id"],
            "coupon_code": payment.coupon_code or "",
            "original_price": str(original_price),
            "discount": str(discount_amount)
        }
    }
    
    try:
        order = razorpay_client.order.create(data=order_data)
        
        # Store payment record
        payment_doc = {
            "payment_id": f"pay_{uuid.uuid4().hex[:12]}",
            "razorpay_order_id": order["id"],
            "user_id": user["user_id"],
            "course_id": payment.course_id,
            "original_amount": original_price,
            "discount_amount": discount_amount,
            "amount": final_price,
            "currency": course.get("currency", "INR"),
            "coupon_code": payment.coupon_code,
            "coupon_id": coupon_id,
            "status": "created",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.payments.insert_one(payment_doc)
        
        return {
            "order_id": order["id"],
            "amount": amount_paise,
            "original_amount": int(original_price * 100),
            "discount_amount": int(discount_amount * 100),
            "currency": course.get("currency", "INR"),
            "key_id": RAZORPAY_KEY_ID,
            "coupon_applied": payment.coupon_code is not None
        }
    except Exception as e:
        logger.error(f"Razorpay order creation failed: {e}")
        raise HTTPException(status_code=500, detail="Payment order creation failed")

@api_router.post("/payments/verify")
async def verify_payment(verify: PaymentVerify, user: dict = Depends(get_current_user)):
    if not razorpay_client:
        raise HTTPException(status_code=500, detail="Payment gateway not configured")
    
    # Verify signature
    try:
        signature_payload = f"{verify.razorpay_order_id}|{verify.razorpay_payment_id}"
        expected_signature = hmac.new(
            RAZORPAY_KEY_SECRET.encode('utf-8'),
            signature_payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        if expected_signature != verify.razorpay_signature:
            raise HTTPException(status_code=400, detail="Invalid payment signature")
    except Exception as e:
        logger.error(f"Signature verification failed: {e}")
        raise HTTPException(status_code=400, detail="Payment verification failed")
    
    # Get payment record for coupon info
    payment_record = await db.payments.find_one({"razorpay_order_id": verify.razorpay_order_id}, {"_id": 0})
    
    # Update payment record
    await db.payments.update_one(
        {"razorpay_order_id": verify.razorpay_order_id},
        {"$set": {
            "razorpay_payment_id": verify.razorpay_payment_id,
            "razorpay_signature": verify.razorpay_signature,
            "status": "completed",
            "completed_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    
    # Record coupon usage if applicable
    if payment_record and payment_record.get("coupon_id"):
        coupon_usage_doc = {
            "usage_id": f"usage_{uuid.uuid4().hex[:12]}",
            "coupon_id": payment_record["coupon_id"],
            "user_id": user["user_id"],
            "course_id": verify.course_id,
            "payment_id": verify.razorpay_payment_id,
            "discount_amount": payment_record.get("discount_amount", 0),
            "used_at": datetime.now(timezone.utc).isoformat()
        }
        await db.coupon_usage.insert_one(coupon_usage_doc)
    
    # Create enrollment
    enrollment_doc = {
        "enrollment_id": f"enroll_{uuid.uuid4().hex[:12]}",
        "user_id": user["user_id"],
        "course_id": verify.course_id,
        "payment_id": verify.razorpay_payment_id,
        "progress": 0,
        "completed_lessons": [],
        "is_completed": False,
        "enrolled_at": datetime.now(timezone.utc).isoformat(),
        "completed_at": None,
        "coupon_code": payment_record.get("coupon_code") if payment_record else None,
        "discount_amount": payment_record.get("discount_amount", 0) if payment_record else 0
    }
    await db.enrollments.insert_one(enrollment_doc)
    
    return {"message": "Payment verified and enrolled successfully", "enrollment_id": enrollment_doc["enrollment_id"]}

# ===================== ENROLLMENT ROUTES =====================

@api_router.get("/enrollments")
async def get_my_enrollments(user: dict = Depends(get_current_user)):
    enrollments = await db.enrollments.find({"user_id": user["user_id"]}, {"_id": 0}).to_list(100)
    
    # Get course details for each enrollment
    for enrollment in enrollments:
        course = await db.courses.find_one({"course_id": enrollment["course_id"]}, {"_id": 0})
        if course:
            enrollment["course"] = course
    
    return enrollments

@api_router.get("/enrollments/{course_id}")
async def get_enrollment(course_id: str, user: dict = Depends(get_current_user)):
    enrollment = await db.enrollments.find_one({
        "user_id": user["user_id"],
        "course_id": course_id
    }, {"_id": 0})
    
    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    
    course = await db.courses.find_one({"course_id": course_id}, {"_id": 0})
    if course:
        enrollment["course"] = course
    
    return enrollment

@api_router.post("/enrollments/{course_id}/progress")
async def update_progress(course_id: str, progress: ProgressUpdate, user: dict = Depends(get_current_user)):
    enrollment = await db.enrollments.find_one({
        "user_id": user["user_id"],
        "course_id": course_id
    }, {"_id": 0})
    
    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    
    course = await db.courses.find_one({"course_id": course_id}, {"_id": 0})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    completed_lessons = enrollment.get("completed_lessons", [])
    if progress.lesson_id not in completed_lessons:
        completed_lessons.append(progress.lesson_id)
    
    total_lessons = len(course.get("lessons", []))
    progress_pct = (len(completed_lessons) / total_lessons * 100) if total_lessons > 0 else 0
    is_completed = progress_pct >= 100
    
    update_data = {
        "completed_lessons": completed_lessons,
        "progress": progress_pct,
        "is_completed": is_completed
    }
    
    if is_completed and not enrollment.get("completed_at"):
        update_data["completed_at"] = datetime.now(timezone.utc).isoformat()
        # Generate certificate
        await generate_certificate(user["user_id"], course_id)
    
    await db.enrollments.update_one(
        {"enrollment_id": enrollment["enrollment_id"]},
        {"$set": update_data}
    )
    
    return {
        "progress": progress_pct,
        "completed_lessons": completed_lessons,
        "is_completed": is_completed
    }

# ===================== CERTIFICATE ROUTES =====================

async def generate_certificate(user_id: str, course_id: str):
    # Check if certificate already exists
    existing = await db.certificates.find_one({
        "user_id": user_id,
        "course_id": course_id
    }, {"_id": 0})
    if existing:
        return existing
    
    user = await db.users.find_one({"user_id": user_id}, {"_id": 0})
    course = await db.courses.find_one({"course_id": course_id}, {"_id": 0})
    
    if not user or not course:
        return None
    
    certificate_number = generate_certificate_number(course["title"])
    
    # Ensure unique certificate number
    while await db.certificates.find_one({"certificate_number": certificate_number}):
        certificate_number = generate_certificate_number(course["title"])
    
    certificate_doc = {
        "certificate_id": f"cert_{uuid.uuid4().hex[:12]}",
        "certificate_number": certificate_number,
        "user_id": user_id,
        "user_name": user["name"],
        "user_email": user["email"],
        "course_id": course_id,
        "course_title": course["title"],
        "completion_date": datetime.now(timezone.utc).isoformat(),
        "issued_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.certificates.insert_one(certificate_doc)
    certificate_doc.pop("_id", None)
    return certificate_doc

@api_router.get("/certificates")
async def get_my_certificates(user: dict = Depends(get_current_user)):
    certificates = await db.certificates.find({"user_id": user["user_id"]}, {"_id": 0}).to_list(100)
    return certificates

@api_router.get("/certificates/{certificate_id}")
async def get_certificate(certificate_id: str):
    certificate = await db.certificates.find_one({"certificate_id": certificate_id}, {"_id": 0})
    if not certificate:
        raise HTTPException(status_code=404, detail="Certificate not found")
    return certificate

@api_router.get("/certificates/verify/{certificate_number}")
async def verify_certificate(certificate_number: str):
    certificate = await db.certificates.find_one({"certificate_number": certificate_number}, {"_id": 0})
    if not certificate:
        raise HTTPException(status_code=404, detail="Certificate not found")
    return {"valid": True, "certificate": certificate}

# Certificate Template Settings
@api_router.get("/certificate-template")
async def get_certificate_template():
    """Get current certificate template settings"""
    template = await db.certificate_template.find_one({"template_id": "default"}, {"_id": 0})
    if not template:
        # Return default template
        template = {
            "template_id": "default",
            "academy_name": "BT Academy",
            "logo_url": "",
            "background_color": "#F8FAFC",
            "background_image_url": "",
            "primary_color": "#0F52BA",
            "secondary_color": "#00A896",
            "text_color": "#0F172A",
            "accent_color": "#F59E0B",
            "title_text": "Certificate of Completion",
            "subtitle_text": "This is to certify that",
            "description_text": "has successfully completed all the requirements and demonstrated proficiency in",
            "signature_image_url": "",
            "signature_name": "BT Academy",
            "signature_title": "Director of Education",
            "seal_image_url": "",
            "show_seal": True,
            "font_family": "Outfit",
            "border_style": "solid",
            "border_color": "#0F52BA"
        }
    return template

@api_router.put("/admin/certificate-template")
async def update_certificate_template(template: CertificateTemplateUpdate, admin: dict = Depends(get_admin_user)):
    """Update certificate template settings"""
    update_data = {k: v for k, v in template.model_dump().items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    # Check if template exists
    existing = await db.certificate_template.find_one({"template_id": "default"})
    
    if existing:
        await db.certificate_template.update_one(
            {"template_id": "default"},
            {"$set": update_data}
        )
    else:
        # Create default template with updates
        default_template = {
            "template_id": "default",
            "academy_name": "BT Academy",
            "logo_url": "",
            "background_color": "#F8FAFC",
            "background_image_url": "",
            "primary_color": "#0F52BA",
            "secondary_color": "#00A896",
            "text_color": "#0F172A",
            "accent_color": "#F59E0B",
            "title_text": "Certificate of Completion",
            "subtitle_text": "This is to certify that",
            "description_text": "has successfully completed all the requirements and demonstrated proficiency in",
            "signature_image_url": "",
            "signature_name": "BT Academy",
            "signature_title": "Director of Education",
            "seal_image_url": "",
            "show_seal": True,
            "font_family": "Outfit",
            "border_style": "solid",
            "border_color": "#0F52BA",
            **update_data
        }
        await db.certificate_template.insert_one(default_template)
    
    updated = await db.certificate_template.find_one({"template_id": "default"}, {"_id": 0})
    return updated

@api_router.post("/admin/certificate-template/reset")
async def reset_certificate_template(admin: dict = Depends(get_admin_user)):
    """Reset certificate template to default"""
    await db.certificate_template.delete_one({"template_id": "default"})
    return {"message": "Certificate template reset to default"}

@api_router.post("/admin/upload-image")
async def upload_image(file: UploadFile = File(...), admin: dict = Depends(get_admin_user)):
    """Upload an image for certificate template (logo, signature, seal, background)"""
    
    # Validate file type
    allowed_types = ["image/png", "image/jpeg", "image/jpg", "image/webp", "image/gif"]
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Invalid file type. Allowed: PNG, JPEG, WebP, GIF")
    
    # Validate file size (max 5MB)
    file_size = 0
    content = await file.read()
    file_size = len(content)
    if file_size > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 5MB")
    
    # Generate unique filename
    file_ext = file.filename.split('.')[-1] if '.' in file.filename else 'png'
    unique_filename = f"{uuid.uuid4().hex}.{file_ext}"
    file_path = UPLOADS_DIR / unique_filename
    
    # Save file
    try:
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        logger.error(f"Failed to save file: {e}")
        raise HTTPException(status_code=500, detail="Failed to save file")
    
    # Return the URL - using relative path that will be served by the static mount
    return {
        "url": f"/uploads/{unique_filename}",
        "filename": unique_filename,
        "size": file_size,
        "content_type": file.content_type
    }

# ===================== COUPON ADMIN ROUTES =====================

@api_router.get("/admin/coupons")
async def get_all_coupons(admin: dict = Depends(get_admin_user)):
    coupons = await db.coupons.find({}, {"_id": 0}).to_list(1000)
    for coupon in coupons:
        usage_count = await db.coupon_usage.count_documents({"coupon_id": coupon["coupon_id"]})
        coupon["usage_count"] = usage_count
    return coupons

@api_router.post("/admin/coupons")
async def create_coupon(coupon: CouponCreate, admin: dict = Depends(get_admin_user)):
    # Check if coupon code already exists
    existing = await db.coupons.find_one({"code": coupon.code.upper()}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Coupon code already exists")
    
    coupon_id = f"coupon_{uuid.uuid4().hex[:12]}"
    coupon_doc = {
        "coupon_id": coupon_id,
        "code": coupon.code.upper(),
        "discount_type": coupon.discount_type,
        "discount_value": coupon.discount_value,
        "min_purchase": coupon.min_purchase,
        "max_discount": coupon.max_discount,
        "valid_from": coupon.valid_from,
        "valid_until": coupon.valid_until,
        "usage_limit": coupon.usage_limit,
        "is_active": coupon.is_active,
        "applicable_courses": coupon.applicable_courses,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "created_by": admin["user_id"]
    }
    
    await db.coupons.insert_one(coupon_doc)
    coupon_doc.pop("_id", None)
    return coupon_doc

@api_router.put("/admin/coupons/{coupon_id}")
async def update_coupon(coupon_id: str, coupon: CouponUpdate, admin: dict = Depends(get_admin_user)):
    update_data = {k: v for k, v in coupon.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.coupons.update_one({"coupon_id": coupon_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Coupon not found")
    
    updated = await db.coupons.find_one({"coupon_id": coupon_id}, {"_id": 0})
    return updated

@api_router.delete("/admin/coupons/{coupon_id}")
async def delete_coupon(coupon_id: str, admin: dict = Depends(get_admin_user)):
    result = await db.coupons.delete_one({"coupon_id": coupon_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Coupon not found")
    return {"message": "Coupon deleted"}

@api_router.get("/admin/coupons/{coupon_id}/usage")
async def get_coupon_usage(coupon_id: str, admin: dict = Depends(get_admin_user)):
    usage = await db.coupon_usage.find({"coupon_id": coupon_id}, {"_id": 0}).to_list(1000)
    for u in usage:
        user = await db.users.find_one({"user_id": u["user_id"]}, {"_id": 0, "name": 1, "email": 1})
        course = await db.courses.find_one({"course_id": u["course_id"]}, {"_id": 0, "title": 1})
        u["user"] = user
        u["course"] = course
    return usage

# ===================== ADMIN ROUTES =====================

@api_router.get("/admin/students")
async def get_all_students(admin: dict = Depends(get_admin_user)):
    students = await db.users.find({"role": "student"}, {"_id": 0, "password": 0}).to_list(1000)
    
    for student in students:
        enrollments = await db.enrollments.count_documents({"user_id": student["user_id"]})
        student["total_enrollments"] = enrollments
    
    return students

@api_router.get("/admin/enrollments")
async def get_all_enrollments(admin: dict = Depends(get_admin_user)):
    enrollments = await db.enrollments.find({}, {"_id": 0}).to_list(1000)
    
    for enrollment in enrollments:
        user = await db.users.find_one({"user_id": enrollment["user_id"]}, {"_id": 0, "password": 0})
        course = await db.courses.find_one({"course_id": enrollment["course_id"]}, {"_id": 0})
        enrollment["user"] = user
        enrollment["course"] = course
    
    return enrollments

@api_router.get("/admin/certificates")
async def get_all_certificates(admin: dict = Depends(get_admin_user)):
    certificates = await db.certificates.find({}, {"_id": 0}).to_list(1000)
    return certificates

@api_router.post("/admin/certificates/reissue/{certificate_id}")
async def reissue_certificate(certificate_id: str, admin: dict = Depends(get_admin_user)):
    certificate = await db.certificates.find_one({"certificate_id": certificate_id}, {"_id": 0})
    if not certificate:
        raise HTTPException(status_code=404, detail="Certificate not found")
    
    # Generate new certificate number
    course = await db.courses.find_one({"course_id": certificate["course_id"]}, {"_id": 0})
    new_number = generate_certificate_number(course["title"] if course else "BT")
    
    await db.certificates.update_one(
        {"certificate_id": certificate_id},
        {"$set": {
            "certificate_number": new_number,
            "issued_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    
    updated = await db.certificates.find_one({"certificate_id": certificate_id}, {"_id": 0})
    return updated

@api_router.get("/admin/analytics")
async def get_analytics(admin: dict = Depends(get_admin_user)):
    total_students = await db.users.count_documents({"role": "student"})
    total_courses = await db.courses.count_documents({})
    total_enrollments = await db.enrollments.count_documents({})
    total_certificates = await db.certificates.count_documents({})
    total_revenue = 0
    
    payments = await db.payments.find({"status": "completed"}, {"_id": 0}).to_list(1000)
    total_revenue = sum([p.get("amount", 0) for p in payments])
    
    # Course-wise enrollments
    courses = await db.courses.find({}, {"_id": 0, "course_id": 1, "title": 1}).to_list(100)
    course_stats = []
    for course in courses:
        count = await db.enrollments.count_documents({"course_id": course["course_id"]})
        course_stats.append({"title": course["title"], "enrollments": count})
    
    # Recent enrollments
    recent_enrollments = await db.enrollments.find({}, {"_id": 0}).sort("enrolled_at", -1).to_list(10)
    for enrollment in recent_enrollments:
        user = await db.users.find_one({"user_id": enrollment["user_id"]}, {"_id": 0, "name": 1, "email": 1})
        course = await db.courses.find_one({"course_id": enrollment["course_id"]}, {"_id": 0, "title": 1})
        enrollment["user"] = user
        enrollment["course"] = course
    
    return {
        "total_students": total_students,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "total_certificates": total_certificates,
        "total_revenue": total_revenue,
        "course_stats": course_stats,
        "recent_enrollments": recent_enrollments
    }

# ===================== SEED DATA =====================

@api_router.post("/admin/seed-courses")
async def seed_courses(admin: dict = Depends(get_admin_user)):
    """Seed initial courses"""
    courses_data = [
        {
            "title": "Generative AI Fundamentals",
            "short_description": "Master the foundations of Generative AI and build intelligent applications",
            "description": "This comprehensive course covers the fundamentals of Generative AI, including Large Language Models, prompt engineering, and practical applications. Learn to build AI-powered solutions using cutting-edge technologies.",
            "price": 4999,
            "image_url": "https://images.unsplash.com/photo-1697577418970-95d99b5a55cf",
            "category": "Artificial Intelligence",
            "difficulty": "Intermediate",
            "duration_hours": 40,
            "lessons": [
                {"title": "Introduction to Generative AI", "description": "Understanding the basics of Generative AI", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=G2fqAlgmoPo", "duration_minutes": 45},
                {"title": "Large Language Models", "description": "Deep dive into LLMs architecture", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=zjkBMFhNj_g", "duration_minutes": 60},
                {"title": "Prompt Engineering", "description": "Master the art of prompting", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=_ZvnD96BPXk", "duration_minutes": 50}
            ]
        },
        {
            "title": "Digital Marketing Certification",
            "short_description": "Become a certified digital marketing professional",
            "description": "Learn comprehensive digital marketing strategies including SEO, SEM, social media marketing, email marketing, and analytics. Get certified and boost your career in digital marketing.",
            "price": 3999,
            "image_url": "https://images.unsplash.com/photo-1599658880436-c61792e70672",
            "category": "Marketing",
            "difficulty": "Beginner",
            "duration_hours": 35,
            "lessons": [
                {"title": "Digital Marketing Overview", "description": "Introduction to digital marketing landscape", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=bixR-KIJKYM", "duration_minutes": 40},
                {"title": "SEO Fundamentals", "description": "Search Engine Optimization basics", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=DvwS7cV9GmQ", "duration_minutes": 55},
                {"title": "Social Media Marketing", "description": "Master social media platforms", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=rkJeC2Ygkug", "duration_minutes": 45}
            ]
        },
        {
            "title": "Basic Computer Course A to Z",
            "short_description": "Complete computer literacy from scratch to advanced",
            "description": "Start from zero and master computer fundamentals. Learn operating systems, office applications, internet basics, and essential computer skills for the modern workplace.",
            "price": 1999,
            "image_url": "https://images.unsplash.com/photo-1617042375876-a13e36732a04",
            "category": "Computer Basics",
            "difficulty": "Beginner",
            "duration_hours": 25,
            "lessons": [
                {"title": "Computer Basics", "description": "Understanding computer components", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=LtAjF6YuUJg", "duration_minutes": 35},
                {"title": "Operating Systems", "description": "Windows and basic navigation", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=26QPDBe-NB8", "duration_minutes": 40},
                {"title": "Microsoft Office Essentials", "description": "Word, Excel, PowerPoint basics", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=MQNkEkjqGUg", "duration_minutes": 50}
            ]
        },
        {
            "title": "Data Analyst Professional",
            "short_description": "Transform data into actionable business insights",
            "description": "Become a professional data analyst. Learn SQL, Excel, Python for data analysis, Tableau, and statistical methods to analyze and visualize data effectively.",
            "price": 5999,
            "image_url": "https://images.pexels.com/photos/5561919/pexels-photo-5561919.jpeg",
            "category": "Data Analytics",
            "difficulty": "Intermediate",
            "duration_hours": 50,
            "lessons": [
                {"title": "Introduction to Data Analytics", "description": "Understanding the data analyst role", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=yZvFH7B6gKI", "duration_minutes": 45},
                {"title": "SQL for Data Analysis", "description": "Master SQL queries", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=7S_tz1z_5bA", "duration_minutes": 60},
                {"title": "Data Visualization with Tableau", "description": "Create compelling visualizations", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=TPMlZxRRaBQ", "duration_minutes": 55}
            ]
        },
        {
            "title": "Data Science Fundamentals",
            "short_description": "Start your data science journey with solid foundations",
            "description": "Learn the fundamentals of data science including statistics, Python programming, machine learning basics, and data manipulation techniques using pandas and numpy.",
            "price": 5499,
            "image_url": "https://images.unsplash.com/photo-1655393001768-d946c97d6fd1",
            "category": "Data Science",
            "difficulty": "Intermediate",
            "duration_hours": 45,
            "lessons": [
                {"title": "Introduction to Data Science", "description": "Overview of data science field", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=X3paOmcrTjQ", "duration_minutes": 50},
                {"title": "Python for Data Science", "description": "Python basics and libraries", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=LHBE6Q9XlzI", "duration_minutes": 65},
                {"title": "Statistics for Data Science", "description": "Essential statistical concepts", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=xxpc-HPKN28", "duration_minutes": 55}
            ]
        },
        {
            "title": "Web Development Guide",
            "short_description": "Build modern websites from front-end to back-end",
            "description": "Complete web development course covering HTML, CSS, JavaScript, React, Node.js, and databases. Build responsive and interactive web applications from scratch.",
            "price": 4499,
            "image_url": "https://images.unsplash.com/photo-1607799632518-da91dd151b38",
            "category": "Web Development",
            "difficulty": "Beginner",
            "duration_hours": 60,
            "lessons": [
                {"title": "HTML & CSS Basics", "description": "Building blocks of the web", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=G3e-cpL7ofc", "duration_minutes": 70},
                {"title": "JavaScript Essentials", "description": "Programming for the web", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=W6NZfCO5SIk", "duration_minutes": 80},
                {"title": "React Development", "description": "Building modern UIs with React", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=CgkZ7MvWUAA", "duration_minutes": 75}
            ]
        },
        {
            "title": "Machine Learning Engineer",
            "short_description": "Master machine learning algorithms and deployment",
            "description": "Advanced machine learning course covering supervised and unsupervised learning, deep learning, neural networks, and ML model deployment strategies.",
            "price": 6999,
            "image_url": "https://images.unsplash.com/photo-1516110833967-0b5716ca1387",
            "category": "Machine Learning",
            "difficulty": "Advanced",
            "duration_hours": 70,
            "lessons": [
                {"title": "Machine Learning Fundamentals", "description": "Core ML concepts", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=ukzFI9rgwfU", "duration_minutes": 55},
                {"title": "Deep Learning & Neural Networks", "description": "Understanding neural networks", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=aircAruvnKk", "duration_minutes": 65},
                {"title": "ML Model Deployment", "description": "Deploy models to production", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=H73dnn5n6qM", "duration_minutes": 60}
            ]
        },
        {
            "title": "Google Cloud Certifications",
            "short_description": "Get certified in Google Cloud Platform",
            "description": "Prepare for Google Cloud certifications including Associate Cloud Engineer and Professional Cloud Architect. Learn GCP services, architecture, and best practices.",
            "price": 5999,
            "image_url": "https://images.unsplash.com/photo-1744868562210-fffb7fa882d9",
            "category": "Cloud Computing",
            "difficulty": "Intermediate",
            "duration_hours": 55,
            "lessons": [
                {"title": "GCP Fundamentals", "description": "Introduction to Google Cloud", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=JtUIQz_EkUw", "duration_minutes": 50},
                {"title": "Compute & Networking", "description": "GCP compute services", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=bUJF2T-3Gy4", "duration_minutes": 60},
                {"title": "Data & Storage Services", "description": "GCP data solutions", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=xCvPtK-6dGE", "duration_minutes": 55}
            ]
        },
        {
            "title": "AWS Certifications",
            "short_description": "Master Amazon Web Services and get certified",
            "description": "Comprehensive AWS training for Solutions Architect, Developer, and SysOps certifications. Learn EC2, S3, Lambda, RDS, and other core AWS services.",
            "price": 5999,
            "image_url": "https://images.pexels.com/photos/4508751/pexels-photo-4508751.jpeg",
            "category": "Cloud Computing",
            "difficulty": "Intermediate",
            "duration_hours": 60,
            "lessons": [
                {"title": "AWS Cloud Practitioner", "description": "AWS fundamentals", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=SOTamWNgDKc", "duration_minutes": 55},
                {"title": "EC2 & Compute Services", "description": "AWS compute deep dive", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=8TlukLu11Yo", "duration_minutes": 65},
                {"title": "AWS Security & IAM", "description": "Security best practices", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=_wiGpBQGCjU", "duration_minutes": 50}
            ]
        },
        {
            "title": "Microsoft Certifications",
            "short_description": "Get certified in Microsoft Azure and technologies",
            "description": "Prepare for Microsoft certifications including Azure Administrator, Azure Developer, and Microsoft 365. Master Azure services and Microsoft ecosystem.",
            "price": 5499,
            "image_url": "https://images.pexels.com/photos/5480781/pexels-photo-5480781.jpeg",
            "category": "Cloud Computing",
            "difficulty": "Intermediate",
            "duration_hours": 55,
            "lessons": [
                {"title": "Azure Fundamentals", "description": "Introduction to Microsoft Azure", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=NKEFWyqJ5XA", "duration_minutes": 50},
                {"title": "Azure Administration", "description": "Managing Azure resources", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=10PbGbTUSAg", "duration_minutes": 60},
                {"title": "Azure DevOps", "description": "CI/CD with Azure", "video_type": "embed", "video_url": "https://www.youtube.com/watch?v=4BibQ69MD8c", "duration_minutes": 55}
            ]
        }
    ]
    
    # Clear existing courses
    await db.courses.delete_many({})
    
    for course_data in courses_data:
        course_id = f"course_{uuid.uuid4().hex[:12]}"
        lessons = []
        for idx, lesson in enumerate(course_data.get("lessons", [])):
            lessons.append({
                "lesson_id": f"lesson_{uuid.uuid4().hex[:8]}",
                "title": lesson["title"],
                "description": lesson["description"],
                "video_type": lesson["video_type"],
                "video_url": lesson["video_url"],
                "duration_minutes": lesson["duration_minutes"],
                "order": idx
            })
        
        course_doc = {
            "course_id": course_id,
            "title": course_data["title"],
            "description": course_data["description"],
            "short_description": course_data["short_description"],
            "price": course_data["price"],
            "currency": "INR",
            "image_url": course_data["image_url"],
            "category": course_data["category"],
            "difficulty": course_data["difficulty"],
            "duration_hours": course_data["duration_hours"],
            "is_published": True,
            "lessons": lessons,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "created_by": admin["user_id"]
        }
        await db.courses.insert_one(course_doc)
    
    return {"message": f"Seeded {len(courses_data)} courses successfully"}

@api_router.post("/admin/init")
async def initialize_admin():
    """Initialize admin user - run once"""
    admin_email = "admin@bikertechie.com"
    existing = await db.users.find_one({"email": admin_email}, {"_id": 0})
    
    if existing:
        return {"message": "Admin already exists", "email": admin_email}
    
    admin_doc = {
        "user_id": f"admin_{uuid.uuid4().hex[:12]}",
        "name": "BT Academy Admin",
        "email": admin_email,
        "password": hash_password("System55@@"),
        "role": "admin",
        "picture": None,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(admin_doc)
    
    return {"message": "Admin created successfully", "email": admin_email}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
