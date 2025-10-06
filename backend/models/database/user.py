"""
User database model
"""

from sqlalchemy import Column, String, Boolean, DateTime, Text, Numeric
from sqlalchemy.orm import relationship
from .base import Base, IDMixin, TimestampMixin

class User(Base, IDMixin, TimestampMixin):
    """User model"""
    __tablename__ = "users"
    
    # Basic information
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    
    # Wallet information
    wallet_address = Column(String(42), unique=True, index=True, nullable=True)
    wallet_verified = Column(Boolean, default=False, nullable=False)
    
    # Profile
    avatar_url = Column(String(500), nullable=True)
    bio = Column(Text, nullable=True)
    
    # Account status
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    
    # Statistics
    total_bids = Column(Integer, default=0, nullable=False)
    total_wins = Column(Integer, default=0, nullable=False)
    total_spent = Column(Numeric(18, 8), default=0, nullable=False)
    reputation_score = Column(Integer, default=100, nullable=False)
    
    # Email verification
    email_verified_at = Column(DateTime(timezone=True), nullable=True)
    email_verification_token = Column(String(255), nullable=True)
    
    # Password reset
    password_reset_token = Column(String(255), nullable=True)
    password_reset_expires = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    auctions_created = relationship("Auction", back_populates="creator", foreign_keys="Auction.creator_id")
    bids = relationship("AuctionBid", back_populates="bidder")
    owned_nfts = relationship("NFT", back_populates="owner")
    transactions = relationship("Transaction", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
