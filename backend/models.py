from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    SECURITY = "security"
    USER = "user"

class RequestStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"

class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class ApprovalType(str, Enum):
    MANAGER = "manager"
    SECURITY = "security"
    ADMIN = "admin"

class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class NotificationType(str, Enum):
    INFO = "info"
    WARNING = "warning"
    SUCCESS = "success"
    ERROR = "error"

# User models
class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: str
    role: UserRole
    department: Optional[str] = None
    manager_id: Optional[int] = None

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
    department: Optional[str] = None
    manager_id: Optional[int] = None
    is_active: Optional[bool] = None

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Authentication models
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class LoginRequest(BaseModel):
    username: str
    password: str

# Access request models
class AccessRequestBase(BaseModel):
    resource_name: str
    resource_type: str
    justification: str
    requested_access_duration: int
    priority: Priority = Priority.MEDIUM

class AccessRequestCreate(AccessRequestBase):
    pass

class AccessRequestUpdate(BaseModel):
    status: Optional[RequestStatus] = None
    priority: Optional[Priority] = None

class AccessRequest(AccessRequestBase):
    id: int
    user_id: int
    status: RequestStatus
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Approval models
class ApprovalBase(BaseModel):
    approval_type: ApprovalType
    comments: Optional[str] = None

class ApprovalCreate(ApprovalBase):
    request_id: int
    approver_id: int

class ApprovalUpdate(BaseModel):
    status: Optional[ApprovalStatus] = None
    comments: Optional[str] = None

class Approval(ApprovalBase):
    id: int
    request_id: int
    approver_id: int
    status: ApprovalStatus
    approved_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Secret models
class SecretInfo(BaseModel):
    name: str
    type: str
    description: Optional[str] = None
    last_updated: Optional[datetime] = None

class SecretAccess(BaseModel):
    secret_name: str
    access_type: str  # 'view', 'copy', 'use'

# Notification models
class NotificationBase(BaseModel):
    title: str
    message: str
    notification_type: NotificationType

class NotificationCreate(NotificationBase):
    user_id: int

class Notification(NotificationBase):
    id: int
    user_id: int
    is_read: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Audit log models
class AuditLogCreate(BaseModel):
    action: str
    resource: Optional[str] = None
    details: Optional[dict] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

class AuditLog(BaseModel):
    id: int
    user_id: Optional[int]
    action: str
    resource: Optional[str]
    details: Optional[dict]
    ip_address: Optional[str]
    user_agent: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Response models
class MessageResponse(BaseModel):
    message: str
    success: bool = True

class PaginatedResponse(BaseModel):
    items: List[dict]
    total: int
    page: int
    size: int
    pages: int

