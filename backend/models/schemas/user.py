"""
User Pydantic schemas
"""

from pydantic import BaseModel, Field, EmailStr, validator
from typing import Optional
from datetime import datetime
from decimal import Decimal

class UserCreate(BaseModel):
    """Schema for creating a user"""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=100)
    password: str = Field(..., min_length=8)
    wallet_address: Optional[str] = Field(None, max_length=42)
    
    @validator('username')
    def validate_username(cls, v):
        if not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError('Username can only contain letters, numbers, underscores, and hyphens')
        return v.lower()
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v

class UserUpdate(BaseModel):
    """Schema for updating a user"""
    full_name: Optional[str] = Field(None, max_length=100)
    wallet_address: Optional[str] = Field(None, max_length=42)
    avatar_url: Optional[str] = Field(None, max_length=500)
    bio: Optional[str] = None
    email_notifications: Optional[bool] = None
    push_notifications: Optional[bool] = None

class UserLogin(BaseModel):
    """Schema for user login"""
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    """Schema for user response"""
    id: int
    username: str
    email: str
    full_name: Optional[str]
    wallet_address: Optional[str]
    wallet_verified: bool
    avatar_url: Optional[str]
    bio: Optional[str]
    is_active: bool
    is_verified: bool
    is_admin: bool
    total_bids: int
    total_wins: int
    total_spent: Decimal
    reputation_score: int
    email_verified_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class UserProfile(BaseModel):
    """Schema for user profile (public)"""
    id: int
    username: str
    full_name: Optional[str]
    avatar_url: Optional[str]
    bio: Optional[str]
    total_bids: int
    total_wins: int
    reputation_score: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserStats(BaseModel):
    """Schema for user statistics"""
    total_auctions_created: int
    total_auctions_won: int
    total_bids_placed: int
    total_spent: Decimal
    total_received: Decimal
    average_bid_amount: Decimal
    win_rate: float
    reputation_score: int
    account_age_days: int
