"""
Transaction API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ...core.database import get_db
from ...core.auth import get_current_user
from ...models.database import User
from ...models.schemas.transaction import (
    TransactionResponse, PaymentResponse, RefundResponse
)
from ...services.transaction.transaction_service import TransactionService

router = APIRouter()

@router.get("/", response_model=List[TransactionResponse])
async def get_user_transactions(
    skip: int = 0,
    limit: int = 20,
    transaction_type: Optional[str] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's transactions"""
    transaction_service = TransactionService(db)
    return await transaction_service.get_user_transactions(
        current_user.id, skip, limit, transaction_type, status
    )

@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get transaction by ID"""
    transaction_service = TransactionService(db)
    transaction = await transaction_service.get_transaction(transaction_id)
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    if transaction.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this transaction"
        )
    
    return transaction

@router.get("/payments/", response_model=List[PaymentResponse])
async def get_user_payments(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's payments"""
    transaction_service = TransactionService(db)
    return await transaction_service.get_user_payments(current_user.id, skip, limit)

@router.get("/refunds/", response_model=List[RefundResponse])
async def get_user_refunds(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's refunds"""
    transaction_service = TransactionService(db)
    return await transaction_service.get_user_refunds(current_user.id, skip, limit)

@router.post("/{transaction_id}/retry")
async def retry_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retry a failed transaction"""
    transaction_service = TransactionService(db)
    transaction = await transaction_service.get_transaction(transaction_id)
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    if transaction.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to retry this transaction"
        )
    
    if transaction.status != "failed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only retry failed transactions"
        )
    
    result = await transaction_service.retry_transaction(transaction_id)
    return {"message": "Transaction retry initiated", "new_transaction_hash": result}
