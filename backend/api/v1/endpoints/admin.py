"""
Admin API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ...core.database import get_db
from ...core.auth import get_current_user, get_admin_user
from ...models.database import User
from ...services.admin.admin_service import AdminService
from ...services.admin.analytics_service import AnalyticsService

router = APIRouter()

@router.get("/stats")
async def get_platform_stats(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get platform statistics"""
    analytics_service = AnalyticsService(db)
    return await analytics_service.get_platform_stats()

@router.get("/users", response_model=List[dict])
async def get_all_users(
    skip: int = 0,
    limit: int = 20,
    is_active: Optional[bool] = None,
    is_verified: Optional[bool] = None,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get all users (admin only)"""
    admin_service = AdminService(db)
    return await admin_service.get_all_users(skip, limit, is_active, is_verified)

@router.put("/users/{user_id}/verify")
async def verify_user_admin(
    user_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Verify user (admin only)"""
    admin_service = AdminService(db)
    await admin_service.verify_user(user_id)
    return {"message": "User verified successfully"}

@router.put("/users/{user_id}/ban")
async def ban_user(
    user_id: int,
    reason: str,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Ban user (admin only)"""
    admin_service = AdminService(db)
    await admin_service.ban_user(user_id, reason, current_user.id)
    return {"message": "User banned successfully"}

@router.put("/users/{user_id}/unban")
async def unban_user(
    user_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Unban user (admin only)"""
    admin_service = AdminService(db)
    await admin_service.unban_user(user_id)
    return {"message": "User unbanned successfully"}

@router.get("/auctions")
async def get_all_auctions(
    skip: int = 0,
    limit: int = 20,
    status: Optional[str] = None,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get all auctions (admin only)"""
    admin_service = AdminService(db)
    return await admin_service.get_all_auctions(skip, limit, status)

@router.put("/auctions/{auction_id}/cancel")
async def cancel_auction_admin(
    auction_id: int,
    reason: str,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Cancel auction (admin only)"""
    admin_service = AdminService(db)
    await admin_service.cancel_auction(auction_id, reason, current_user.id)
    return {"message": "Auction cancelled successfully"}

@router.get("/transactions")
async def get_all_transactions(
    skip: int = 0,
    limit: int = 20,
    status: Optional[str] = None,
    transaction_type: Optional[str] = None,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get all transactions (admin only)"""
    admin_service = AdminService(db)
    return await admin_service.get_all_transactions(skip, limit, status, transaction_type)

@router.post("/maintenance")
async def start_maintenance_mode(
    message: str,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Start maintenance mode (admin only)"""
    admin_service = AdminService(db)
    await admin_service.start_maintenance_mode(message, current_user.id)
    return {"message": "Maintenance mode started"}

@router.delete("/maintenance")
async def stop_maintenance_mode(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Stop maintenance mode (admin only)"""
    admin_service = AdminService(db)
    await admin_service.stop_maintenance_mode()
    return {"message": "Maintenance mode stopped"}
