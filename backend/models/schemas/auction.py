"""
Auction Pydantic schemas
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from ..enums import AuctionStatus, AuctionType, BidStatus

class AuctionCreate(BaseModel):
    """Schema for creating an auction"""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    nft_id: int = Field(..., gt=0)
    starting_price: Decimal = Field(..., gt=0)
    reserve_price: Optional[Decimal] = Field(None, gt=0)
    buy_now_price: Optional[Decimal] = Field(None, gt=0)
    minimum_bid_increment: Decimal = Field(0.01, gt=0)
    start_time: datetime
    end_time: datetime
    extension_time: int = Field(300, ge=0)  # seconds
    auction_type: AuctionType = AuctionType.ENGLISH
    auto_extend_on_late_bid: bool = True
    extension_threshold: int = Field(60, ge=0)  # seconds
    
    @validator('end_time')
    def validate_end_time(cls, v, values):
        if 'start_time' in values and v <= values['start_time']:
            raise ValueError('End time must be after start time')
        return v
    
    @validator('buy_now_price')
    def validate_buy_now_price(cls, v, values):
        if v is not None and 'starting_price' in values and v <= values['starting_price']:
            raise ValueError('Buy now price must be higher than starting price')
        return v
    
    @validator('reserve_price')
    def validate_reserve_price(cls, v, values):
        if v is not None and 'starting_price' in values and v < values['starting_price']:
            raise ValueError('Reserve price must be at least the starting price')
        return v

class AuctionUpdate(BaseModel):
    """Schema for updating an auction"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    reserve_price: Optional[Decimal] = Field(None, gt=0)
    buy_now_price: Optional[Decimal] = Field(None, gt=0)
    minimum_bid_increment: Optional[Decimal] = Field(None, gt=0)
    end_time: Optional[datetime] = None
    extension_time: Optional[int] = Field(None, ge=0)
    auto_extend_on_late_bid: Optional[bool] = None
    extension_threshold: Optional[int] = Field(None, ge=0)

class AuctionResponse(BaseModel):
    """Schema for auction response"""
    id: int
    title: str
    description: Optional[str]
    creator_id: int
    nft_id: int
    starting_price: Decimal
    reserve_price: Optional[Decimal]
    buy_now_price: Optional[Decimal]
    minimum_bid_increment: Decimal
    start_time: datetime
    end_time: datetime
    extension_time: int
    status: AuctionStatus
    auction_type: AuctionType
    total_bids: int
    highest_bid_amount: Optional[Decimal]
    winner_id: Optional[int]
    auto_extend_on_late_bid: bool
    extension_threshold: int
    created_at: datetime
    updated_at: datetime
    
    # Related objects
    nft: Optional[dict] = None
    creator: Optional[dict] = None
    winner: Optional[dict] = None
    
    class Config:
        from_attributes = True

class AuctionListResponse(BaseModel):
    """Schema for auction list response"""
    id: int
    title: str
    description: Optional[str]
    creator_id: int
    nft_id: int
    starting_price: Decimal
    reserve_price: Optional[Decimal]
    buy_now_price: Optional[Decimal]
    start_time: datetime
    end_time: datetime
    status: AuctionStatus
    auction_type: AuctionType
    total_bids: int
    highest_bid_amount: Optional[Decimal]
    
    # Related objects
    nft: Optional[dict] = None
    creator: Optional[dict] = None
    
    class Config:
        from_attributes = True

class AuctionBidCreate(BaseModel):
    """Schema for creating a bid"""
    amount: Decimal = Field(..., gt=0)
    max_bid_amount: Optional[Decimal] = Field(None, gt=0)
    bid_type: str = Field("manual", regex="^(manual|auto|snipe)$")
    
    @validator('max_bid_amount')
    def validate_max_bid_amount(cls, v, values):
        if v is not None and 'amount' in values and v < values['amount']:
            raise ValueError('Max bid amount must be at least the bid amount')
        return v

class AuctionBidResponse(BaseModel):
    """Schema for bid response"""
    id: int
    auction_id: int
    bidder_id: int
    amount: Decimal
    status: BidStatus
    is_winning: bool
    is_outbid: bool
    transaction_hash: Optional[str]
    refund_transaction_hash: Optional[str]
    bid_type: str
    max_bid_amount: Optional[Decimal]
    created_at: datetime
    updated_at: datetime
    
    # Related objects
    bidder: Optional[dict] = None
    
    class Config:
        from_attributes = True

class AuctionSettingsCreate(BaseModel):
    """Schema for creating auction settings"""
    auto_extend_enabled: bool = True
    extension_duration: int = Field(300, ge=0)
    extension_threshold: int = Field(60, ge=0)
    minimum_bid_increment: Decimal = Field(0.01, gt=0)
    maximum_bid_increment: Optional[Decimal] = Field(None, gt=0)
    proxy_bidding_enabled: bool = True
    auto_refund_enabled: bool = True
    refund_delay: int = Field(0, ge=0)
    email_notifications: bool = True
    push_notifications: bool = True

class AuctionSettingsResponse(BaseModel):
    """Schema for auction settings response"""
    id: int
    auction_id: int
    auto_extend_enabled: bool
    extension_duration: int
    extension_threshold: int
    minimum_bid_increment: Decimal
    maximum_bid_increment: Optional[Decimal]
    proxy_bidding_enabled: bool
    auto_refund_enabled: bool
    refund_delay: int
    email_notifications: bool
    push_notifications: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
