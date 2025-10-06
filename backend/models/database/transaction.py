"""
Transaction database models
"""

from sqlalchemy import Column, String, Boolean, DateTime, Text, Numeric, Integer, ForeignKey, Enum
from sqlalchemy.orm import relationship
from .base import Base, IDMixin, TimestampMixin
from ..enums import TransactionStatus, TransactionType, PaymentMethod

class Transaction(Base, IDMixin, TimestampMixin):
    """Transaction model"""
    __tablename__ = "transactions"
    
    # Transaction information
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    auction_id = Column(Integer, ForeignKey("auctions.id"), nullable=True)
    bid_id = Column(Integer, ForeignKey("auction_bids.id"), nullable=True)
    
    # Transaction details
    transaction_type = Column(Enum(TransactionType), nullable=False)
    amount = Column(Numeric(18, 8), nullable=False)
    currency = Column(Enum(PaymentMethod), default=PaymentMethod.ETH, nullable=False)
    
    # Blockchain information
    transaction_hash = Column(String(66), unique=True, index=True, nullable=True)
    block_number = Column(Integer, nullable=True)
    gas_used = Column(Integer, nullable=True)
    gas_price = Column(Numeric(18, 8), nullable=True)
    
    # Status
    status = Column(Enum(TransactionStatus), default=TransactionStatus.PENDING, nullable=False)
    
    # Metadata
    description = Column(Text, nullable=True)
    metadata = Column(Text, nullable=True)  # JSON string
    
    # Timestamps
    confirmed_at = Column(DateTime(timezone=True), nullable=True)
    failed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="transactions")
    auction = relationship("Auction")
    bid = relationship("AuctionBid")

class Payment(Base, IDMixin, TimestampMixin):
    """Payment model"""
    __tablename__ = "payments"
    
    # Payment information
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)
    
    # Payment details
    amount = Column(Numeric(18, 8), nullable=False)
    currency = Column(Enum(PaymentMethod), nullable=False)
    payment_method = Column(String(50), nullable=False)
    
    # Payment status
    status = Column(Enum(TransactionStatus), default=TransactionStatus.PENDING, nullable=False)
    
    # Payment gateway information
    gateway_transaction_id = Column(String(255), nullable=True)
    gateway_response = Column(Text, nullable=True)
    
    # Relationships
    user = relationship("User")
    transaction = relationship("Transaction")

class Refund(Base, IDMixin, TimestampMixin):
    """Refund model"""
    __tablename__ = "refunds"
    
    # Refund information
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    original_transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)
    refund_transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)
    bid_id = Column(Integer, ForeignKey("auction_bids.id"), nullable=False)
    
    # Refund details
    amount = Column(Numeric(18, 8), nullable=False)
    currency = Column(Enum(PaymentMethod), nullable=False)
    reason = Column(String(200), nullable=False)
    
    # Refund status
    status = Column(Enum(TransactionStatus), default=TransactionStatus.PENDING, nullable=False)
    
    # Blockchain information
    refund_transaction_hash = Column(String(66), nullable=True)
    
    # Relationships
    user = relationship("User")
    original_transaction = relationship("Transaction", foreign_keys=[original_transaction_id])
    refund_transaction = relationship("Transaction", foreign_keys=[refund_transaction_id])
    bid = relationship("AuctionBid")
