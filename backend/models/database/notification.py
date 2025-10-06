"""
Notification database model
"""

from sqlalchemy import Column, String, Boolean, DateTime, Text, Integer, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from .base import Base, IDMixin, TimestampMixin
from ..enums import NotificationType

class Notification(Base, IDMixin, TimestampMixin):
    """Notification model"""
    __tablename__ = "notifications"
    
    # Notification information
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    notification_type = Column(Enum(NotificationType), nullable=False)
    
    # Content
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    
    # Related entities
    auction_id = Column(Integer, ForeignKey("auctions.id"), nullable=True)
    bid_id = Column(Integer, ForeignKey("auction_bids.id"), nullable=True)
    nft_id = Column(Integer, ForeignKey("nfts.id"), nullable=True)
    
    # Status
    is_read = Column(Boolean, default=False, nullable=False)
    is_sent = Column(Boolean, default=False, nullable=False)
    
    # Delivery methods
    email_sent = Column(Boolean, default=False, nullable=False)
    push_sent = Column(Boolean, default=False, nullable=False)
    sms_sent = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    read_at = Column(DateTime(timezone=True), nullable=True)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    metadata = Column(JSON, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="notifications")
    auction = relationship("Auction")
    bid = relationship("AuctionBid")
    nft = relationship("NFT")
