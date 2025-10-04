from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from config import settings
from database import get_db, User
from auth import verify_token, get_password_hash, verify_password, create_access_token
from models import (
    UserCreate, UserUpdate, User as UserModel, LoginRequest, Token,
    AccessRequestCreate, AccessRequestUpdate, AccessRequest as AccessRequestModel,
    ApprovalCreate, ApprovalUpdate, Approval as ApprovalModel,
    NotificationCreate, Notification as NotificationModel,
    AuditLogCreate, AuditLog as AuditLogModel,
    MessageResponse, PaginatedResponse
)
from openbao_client import openbao_client
from additional_routes import router as additional_router

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Создание FastAPI приложения
app = FastAPI(
    title=settings.app_name,
    description="API для системы управления корпоративными секретами KeyKeeper",
    version="1.0.0"
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение дополнительных маршрутов
app.include_router(additional_router, prefix="/api", tags=["additional"])

# Схема безопасности
security = HTTPBearer()

# Dependency для получения текущего пользователя
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Получение текущего пользователя по JWT токену"""
    token = credentials.credentials
    payload = verify_token(token)
    username = payload.get("sub")
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user

# Dependency для проверки роли
def require_role(required_role: str):
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role != required_role and current_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return role_checker

# Dependency для логирования аудита
async def log_audit(
    request: Request,
    action: str,
    resource: Optional[str] = None,
    details: Optional[dict] = None,
    user: Optional[User] = None,
    db: Session = Depends(get_db)
):
    """Логирование действий пользователя"""
    try:
        audit_log = AuditLogCreate(
            action=action,
            resource=resource,
            details=details,
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent")
        )
        
        # Здесь можно добавить сохранение в базу данных
        logger.info(f"Audit: User {user.username if user else 'anonymous'} - {action} - {resource}")
    except Exception as e:
        logger.error(f"Failed to log audit: {e}")

# Корневой endpoint
@app.get("/")
async def root():
    return {"message": "KeyKeeper API", "version": "1.0.0"}

# Health check
@app.get("/health")
async def health_check():
    """Проверка состояния системы"""
    openbao_healthy = await openbao_client.health_check()
    return {
        "status": "healthy" if openbao_healthy else "degraded",
        "openbao": "connected" if openbao_healthy else "disconnected",
        "timestamp": "2024-01-01T00:00:00Z"
    }

# Аутентификация
@app.post("/auth/login", response_model=Token)
async def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db),
    request: Request = None
):
    """Аутентификация пользователя"""
    user = db.query(User).filter(User.username == login_data.username).first()
    
    if not user or not verify_password(login_data.password, user.hashed_password):
        await log_audit(request, "login_failed", login_data.username)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is disabled"
        )
    
    access_token = create_access_token(data={"sub": user.username})
    await log_audit(request, "login_success", user.username, {"user_id": user.id}, user)
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/auth/me", response_model=UserModel)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Получение информации о текущем пользователе"""
    return current_user

# Управление пользователями
@app.post("/users", response_model=UserModel)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
):
    """Создание нового пользователя (только для админов)"""
    # Проверка на существование пользователя
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this username or email already exists"
        )
    
    # Создание пользователя
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        role=user_data.role,
        department=user_data.department,
        manager_id=user_data.manager_id,
        hashed_password=hashed_password
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

@app.get("/users", response_model=List[UserModel])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
):
    """Получение списка пользователей (только для админов)"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users

# Управление заявками на доступ
@app.post("/requests", response_model=AccessRequestModel)
async def create_access_request(
    request_data: AccessRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    request: Request = None
):
    """Создание заявки на доступ к секрету"""
    from database import AccessRequest
    
    # Создание заявки
    db_request = AccessRequest(
        user_id=current_user.id,
        resource_name=request_data.resource_name,
        resource_type=request_data.resource_type,
        justification=request_data.justification,
        requested_access_duration=request_data.requested_access_duration,
        priority=request_data.priority
    )
    
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    
    await log_audit(
        request, "access_request_created", 
        request_data.resource_name, 
        {"request_id": db_request.id}, 
        current_user
    )
    
    return db_request

@app.get("/requests", response_model=List[AccessRequestModel])
async def get_access_requests(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение списка заявок на доступ"""
    from database import AccessRequest
    
    query = db.query(AccessRequest)
    
    # Если пользователь не админ, показываем только его заявки
    if current_user.role != "admin":
        query = query.filter(AccessRequest.user_id == current_user.id)
    
    if status:
        query = query.filter(AccessRequest.status == status)
    
    requests = query.offset(skip).limit(limit).all()
    return requests

@app.get("/requests/{request_id}", response_model=AccessRequestModel)
async def get_access_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение конкретной заявки на доступ"""
    from database import AccessRequest
    
    request = db.query(AccessRequest).filter(AccessRequest.id == request_id).first()
    
    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found"
        )
    
    # Проверка прав доступа
    if current_user.role != "admin" and request.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return request

# Управление секретами
@app.get("/secrets")
async def list_secrets(
    current_user: User = Depends(get_current_user)
):
    """Получение списка доступных секретов"""
    secrets = await openbao_client.list_secrets()
    return {"secrets": secrets}

@app.get("/secrets/{secret_name}")
async def get_secret(
    secret_name: str,
    current_user: User = Depends(get_current_user),
    request: Request = None
):
    """Получение секрета (только для демонстрации)"""
    secret_data = await openbao_client.read_secret(secret_name)
    
    if not secret_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Secret not found"
        )
    
    await log_audit(
        request, "secret_accessed", 
        secret_name, 
        {"access_type": "view"}, 
        current_user
    )
    
    return {"secret": secret_data}

# Уведомления
@app.get("/notifications", response_model=List[NotificationModel])
async def get_notifications(
    skip: int = 0,
    limit: int = 50,
    unread_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение уведомлений пользователя"""
    from database import Notification
    
    query = db.query(Notification).filter(Notification.user_id == current_user.id)
    
    if unread_only:
        query = query.filter(Notification.is_read == False)
    
    notifications = query.order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()
    return notifications

@app.put("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Отметка уведомления как прочитанного"""
    from database import Notification
    
    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == current_user.id
    ).first()
    
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    notification.is_read = True
    db.commit()
    
    return {"message": "Notification marked as read"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
