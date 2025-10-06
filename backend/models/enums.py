"""
Enums for NFT Auction Platform
"""

from enum import Enum

class AuctionStatus(str, Enum):
    """Auction status enumeration"""
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    ENDED = "ended"
    CANCELLED = "cancelled"
    COMPLETED = "completed"

class AuctionType(str, Enum):
    """Auction type enumeration"""
    ENGLISH = "english"
    DUTCH = "dutch"
    SEALED_BID = "sealed_bid"

class BidStatus(str, Enum):
    """Bid status enumeration"""
    ACTIVE = "active"
    OUTBID = "outbid"
    WINNING = "winning"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"

class NFTStatus(str, Enum):
    """NFT status enumeration"""
    MINTED = "minted"
    LISTED = "listed"
    AUCTIONED = "auctioned"
    SOLD = "sold"
    TRANSFERRED = "transferred"

class TransactionStatus(str, Enum):
    """Transaction status enumeration"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TransactionType(str, Enum):
    """Transaction type enumeration"""
    BID = "bid"
    REFUND = "refund"
    PURCHASE = "purchase"
    TRANSFER = "transfer"
    WITHDRAWAL = "withdrawal"

class PaymentMethod(str, Enum):
    """Payment method enumeration"""
    ETH = "eth"
    USDC = "usdc"
    USDT = "usdt"
    WETH = "weth"

class NotificationType(str, Enum):
    """Notification type enumeration"""
    BID_PLACED = "bid_placed"
    BID_OUTBID = "bid_outbid"
    AUCTION_ENDING = "auction_ending"
    AUCTION_EXTENDED = "auction_extended"
    AUCTION_WON = "auction_won"
    AUCTION_LOST = "auction_lost"
    REFUND_RECEIVED = "refund_received"
    NFT_TRANSFERRED = "nft_transferred"

class UserRole(str, Enum):
    """User role enumeration"""
    USER = "user"
    MODERATOR = "moderator"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"
