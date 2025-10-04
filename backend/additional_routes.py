from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from database import get_db, User, Approval, Notification
from auth import get_current_user
from models import (
    ApprovalCreate, ApprovalUpdate, Approval as ApprovalModel,
    NotificationCreate, Notification as NotificationModel,
    MessageResponse
)
from openbao_client import openbao_client

logger = logging.getLogger(__name__)

# Создание роутера для дополнительных endpoints
router = APIRouter()

# Управление согласованиями
@router.post("/approvals", response_model=ApprovalModel)
async def create_approval(
    approval_data: ApprovalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Создание нового согласования"""
    # Проверка прав на создание согласования
    if current_user.role not in ['manager', 'security', 'admin']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to create approvals"
        )
    
    # Создание согласования
    db_approval = Approval(
        request_id=approval_data.request_id,
        approver_id=approval_data.approver_id,
        approval_type=approval_data.approval_type,
        status=approval_data.status,
        comments=approval_data.comments
    )
    
    db.add(db_approval)
    db.commit()
    db.refresh(db_approval)
    
    # Создание уведомления для пользователя
    notification = NotificationCreate(
        user_id=approval_data.request_id,  # Здесь должен быть user_id из заявки
        title="Обновление статуса заявки",
        message=f"Ваша заявка получила статус: {approval_data.status}",
        notification_type="info"
    )
    
    # Здесь можно добавить логику создания уведомления
    
    return db_approval

@router.get("/approvals", response_model=List[ApprovalModel])
async def get_approvals(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение списка согласований"""
    query = db.query(Approval)
    
    # Фильтрация по статусу
    if status:
        query = query.filter(Approval.status == status)
    
    # Если пользователь не админ, показываем только его согласования
    if current_user.role != "admin":
        query = query.filter(Approval.approver_id == current_user.id)
    
    approvals = query.offset(skip).limit(limit).all()
    return approvals

@router.put("/approvals/{approval_id}", response_model=ApprovalModel)
async def update_approval(
    approval_id: int,
    approval_update: ApprovalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Обновление согласования"""
    approval = db.query(Approval).filter(Approval.id == approval_id).first()
    
    if not approval:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval not found"
        )
    
    # Проверка прав на обновление
    if current_user.role != "admin" and approval.approver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Обновление полей
    if approval_update.status:
        approval.status = approval_update.status
    if approval_update.comments:
        approval.comments = approval_update.comments
    
    db.commit()
    db.refresh(approval)
    
    return approval

# Управление секретами (только для админов)
@router.post("/secrets/{secret_name}")
async def create_secret(
    secret_name: str,
    secret_data: dict,
    current_user: User = Depends(get_current_user)
):
    """Создание нового секрета (только для админов)"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can create secrets"
        )
    
    success = await openbao_client.write_secret(secret_name, secret_data)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create secret"
        )
    
    return {"message": f"Secret '{secret_name}' created successfully"}

@router.put("/secrets/{secret_name}")
async def update_secret(
    secret_name: str,
    secret_data: dict,
    current_user: User = Depends(get_current_user)
):
    """Обновление секрета (только для админов)"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can update secrets"
        )
    
    success = await openbao_client.write_secret(secret_name, secret_data)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update secret"
        )
    
    return {"message": f"Secret '{secret_name}' updated successfully"}

@router.delete("/secrets/{secret_name}")
async def delete_secret(
    secret_name: str,
    current_user: User = Depends(get_current_user)
):
    """Удаление секрета (только для админов)"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can delete secrets"
        )
    
    success = await openbao_client.delete_secret(secret_name)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete secret"
        )
    
    return {"message": f"Secret '{secret_name}' deleted successfully"}

# Управление уведомлениями
@router.post("/notifications", response_model=NotificationModel)
async def create_notification(
    notification_data: NotificationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Создание нового уведомления"""
    # Проверка прав на создание уведомлений
    if current_user.role not in ['admin', 'manager', 'security']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to create notifications"
        )
    
    db_notification = Notification(
        user_id=notification_data.user_id,
        title=notification_data.title,
        message=notification_data.message,
        notification_type=notification_data.notification_type
    )
    
    db.add(db_notification)
    db.commit()
    db.refresh(db_notification)
    
    return db_notification

@router.put("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Отметка уведомления как прочитанного"""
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

@router.delete("/notifications/{notification_id}")
async def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Удаление уведомления"""
    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == current_user.id
    ).first()
    
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    db.delete(notification)
    db.commit()
    
    return {"message": "Notification deleted"}

# Статистика и аналитика
@router.get("/stats/dashboard")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение статистики для панели управления"""
    from database import AccessRequest
    
    # Общее количество заявок
    total_requests = db.query(AccessRequest).count()
    
    # Заявки по статусам
    pending_requests = db.query(AccessRequest).filter(AccessRequest.status == "pending").count()
    approved_requests = db.query(AccessRequest).filter(AccessRequest.status == "approved").count()
    rejected_requests = db.query(AccessRequest).filter(AccessRequest.status == "rejected").count()
    
    # Количество секретов
    secrets = await openbao_client.list_secrets()
    total_secrets = len(secrets)
    
    # Непрочитанные уведомления
    unread_notifications = db.query(Notification).filter(
        Notification.user_id == current_user.id,
        Notification.is_read == False
    ).count()
    
    return {
        "total_requests": total_requests,
        "pending_requests": pending_requests,
        "approved_requests": approved_requests,
        "rejected_requests": rejected_requests,
        "total_secrets": total_secrets,
        "unread_notifications": unread_notifications
    }

# Системная информация
@router.get("/system/info")
async def get_system_info():
    """Получение информации о системе"""
    openbao_healthy = await openbao_client.health_check()
    
    return {
        "system_name": "KeyKeeper",
        "version": "1.0.0",
        "openbao_status": "healthy" if openbao_healthy else "unhealthy",
        "timestamp": "2024-01-01T00:00:00Z"
    }

