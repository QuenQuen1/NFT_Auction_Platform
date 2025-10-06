"""
Auction database models
"""

from sqlalchemy import Column, String, Boolean, DateTime, Text, Numeric, Integer, ForeignKey, Enum
from sqlalchemy.orm import relationship
from .base import Base, IDMixin, TimestampMixin
from ..enums import AuctionStatus, AuctionType, BidStatus

class Auction(Base, IDMixin, TimestampMixin):
    """Auction model"""
    __tablename__ = "auctions"
    
    # Basic information
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Auction details
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    nft_id = Column(Integer, ForeignKey("nfts.id"), nullable=False)
    
    # Auction configuration
    starting_price = Column(Numeric(18, 8), nullable=False)
    reserve_price = Column(Numeric(18, 8), nullable=True)
    buy_now_price = Column(Numeric(18, 8), nullable=True)
    minimum_bid_increment = Column(Numeric(18, 8), nullable=False, default=0.01)
    
    # Timing
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    extension_time = Column(Integer, default=300, nullable=False)  # 5 minutes in seconds
    
    # Status
    status = Column(Enum(AuctionStatus), default=AuctionStatus.SCHEDULED, nullable=False)
    auction_type = Column(Enum(AuctionType), default=AuctionType.ENGLISH, nullable=False)
    
    # Statistics
    total_bids = Column(Integer, default=0, nullable=False)
    highest_bid_amount = Column(Numeric(18, 8), nullable=True)
    winner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Auto-extension settings
    auto_extend_on_late_bid = Column(Boolean, default=True, nullable=False)
    extension_threshold = Column(Integer, default=60, nullable=False)  # seconds before end
    
    # Relationships
    creator = relationship("User", back_populates="auctions_created", foreign_keys=[creator_id])
    winner = relationship("User", foreign_keys=[winner_id])
    nft = relationship("NFT", back_populates="auction")
    bids = relationship("AuctionBid", back_populates="auction", cascade="all, delete-orphan")
    settings = relationship("AuctionSettings", back_populates="auction", uselist=False)

class AuctionBid(Base, IDMixin, TimestampMixin):
    """Auction bid model"""
    __tablename__ = "auction_bids"
    
    # Bid information
    auction_id = Column(Integer, ForeignKey("auctions.id"), nullable=False)
    bidder_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount = Column(Numeric(18, 8), nullable=False)
    
    # Bid status
    status = Column(Enum(BidStatus), default=BidStatus.ACTIVE, nullable=False)
    is_winning = Column(Boolean, default=False, nullable=False)
    is_outbid = Column(Boolean, default=False, nullable=False)
    
    # Transaction information
    transaction_hash = Column(String(66), nullable=True)
    refund_transaction_hash = Column(String(66), nullable=True)
    
    # Bid metadata
    bid_type = Column(String(20), default="manual", nullable=False)  # manual, auto, snipe
    max_bid_amount = Column(Numeric(18, 8), nullable=True)  # for proxy bidding
    
    # Relationships
    auction = relationship("Auction", back_populates="bids")
    bidder = relationship("User", back_populates="bids")

class AuctionSettings(Base, IDMixin, TimestampMixin):
    """Auction settings model"""
    __tablename__ = "auction_settings"
    
    # Auction reference
    auction_id = Column(Integer, ForeignKey("auctions.id"), nullable=False, unique=True)
    
    # Extension settings
    auto_extend_enabled = Column(Boolean, default=True, nullable=False)
    extension_duration = Column(Integer, default=300, nullable=False)  # seconds
    extension_threshold = Column(Integer, default=60, nullable=False)  # seconds
    
    # Bid settings
    minimum_bid_increment = Column(Numeric(18, 8), default=0.01, nullable=False)
    maximum_bid_increment = Column(Numeric(18, 8), nullable=True)
    proxy_bidding_enabled = Column(Boolean, default=True, nullable=False)
    
    # Refund settings
    auto_refund_enabled = Column(Boolean, default=True, nullable=False)
    refund_delay = Column(Integer, default=0, nullable=False)  # seconds
    
    # Notification settings
    email_notifications = Column(Boolean, default=True, nullable=False)
    push_notifications = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    auction = relationship("Auction", back_populates="settings")
