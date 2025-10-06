"""
Bid Service - Core business logic for auction bidding
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from datetime import datetime
from typing import Optional, List
from decimal import Decimal

from ...models.database import Auction, AuctionBid, User
from ...models.schemas.auction import AuctionBidCreate
from ...models.enums import BidStatus
from ...services.auction.auction_service import AuctionService
from ...services.blockchain.blockchain_service import BlockchainService
from ...services.notification.notification_service import NotificationService
from ...services.transaction.transaction_service import TransactionService

class BidService:
    """Service for bid operations"""
    
    def __init__(self, db: Session):
        self.db = db
        self.auction_service = AuctionService(db)
        self.blockchain_service = BlockchainService()
        self.notification_service = NotificationService(db)
        self.transaction_service = TransactionService(db)
    
    async def place_bid(self, auction_id: int, bid_data: AuctionBidCreate, bidder_id: int, background_tasks) -> AuctionBid:
        """Place a bid on an auction"""
        
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        if not auction:
            raise ValueError("Auction not found")
        
        # Validate auction is active
        if auction.status != "active":
            raise ValueError("Auction is not active")
        
        # Validate bid amount meets minimum increment
        await self._validate_bid_amount(auction_id, bid_data.amount)
        
        # Get current highest bid
        current_highest = await self.get_highest_bid(auction_id)
        
        # Create bid transaction
        bid_transaction = await self.transaction_service.create_bid_transaction(
            bidder_id, bid_data.amount, auction_id
        )
        
        # Create bid record
        bid = AuctionBid(
            auction_id=auction_id,
            bidder_id=bidder_id,
            amount=bid_data.amount,
            bid_type=bid_data.bid_type,
            max_bid_amount=bid_data.max_bid_amount,
            transaction_hash=bid_transaction.transaction_hash,
            status=BidStatus.ACTIVE
        )
        
        self.db.add(bid)
        self.db.commit()
        self.db.refresh(bid)
        
        # Handle bid placement logic
        await self._process_bid_placement(auction_id, bid.id, current_highest, background_tasks)
        
        return bid
    
    async def _validate_bid_amount(self, auction_id: int, bid_amount: Decimal):
        """Validate bid amount meets minimum requirements"""
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        if not auction:
            raise ValueError("Auction not found")
        
        # Get current highest bid
        highest_bid = await self.get_highest_bid(auction_id)
        
        if highest_bid:
            # Bid must be higher than current highest bid
            if bid_amount <= highest_bid.amount:
                raise ValueError("Bid amount must be higher than current highest bid")
            
            # Bid must meet minimum increment
            minimum_bid = highest_bid.amount + auction.minimum_bid_increment
            if bid_amount < minimum_bid:
                raise ValueError(f"Bid amount must be at least {minimum_bid} (current highest + minimum increment)")
        else:
            # First bid must be at least starting price
            if bid_amount < auction.starting_price:
                raise ValueError(f"First bid must be at least {auction.starting_price}")
    
    async def _process_bid_placement(self, auction_id: int, new_bid_id: int, current_highest: Optional[AuctionBid], background_tasks):
        """Process the placement of a new bid"""
        
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        new_bid = self.db.query(AuctionBid).filter(AuctionBid.id == new_bid_id).first()
        
        if current_highest:
            # Mark previous highest bid as outbid
            current_highest.is_winning = False
            current_highest.is_outbid = True
            self.db.commit()
            
            # Schedule refund for outbid bidder
            background_tasks.add_task(self._refund_outbid_bid, current_highest.id)
            
            # Notify outbid bidder
            background_tasks.add_task(
                self.notification_service.send_bid_outbid_notification,
                current_highest.bidder_id,
                auction_id,
                current_highest.amount,
                new_bid.amount
            )
        
        # Mark new bid as winning
        new_bid.is_winning = True
        new_bid.is_outbid = False
        
        # Update auction statistics
        auction.highest_bid_amount = new_bid.amount
        auction.total_bids += 1
        auction.winner_id = new_bid.bidder_id
        
        self.db.commit()
        
        # Check if auction should be extended (late bid)
        await self.auction_service.extend_auction_on_late_bid(auction_id, new_bid.created_at)
        
        # Notify all participants about new bid
        background_tasks.add_task(
            self.notification_service.send_new_bid_notification,
            auction_id,
            new_bid.amount,
            new_bid.bidder_id
        )
        
        # Handle proxy bidding if applicable
        if new_bid.bid_type == "auto" and new_bid.max_bid_amount:
            background_tasks.add_task(self._process_proxy_bidding, auction_id, new_bid_id)
    
    async def _refund_outbid_bid(self, bid_id: int):
        """Refund an outbid bid"""
        bid = self.db.query(AuctionBid).filter(AuctionBid.id == bid_id).first()
        if not bid or bid.status != BidStatus.ACTIVE:
            return
        
        # Create refund transaction
        refund_tx = await self.transaction_service.create_refund_transaction(
            bid.bidder_id, bid.amount, bid.auction_id, "Outbid by higher bid"
        )
        
        if refund_tx:
            bid.refund_transaction_hash = refund_tx.transaction_hash
            bid.status = BidStatus.REFUNDED
            self.db.commit()
            
            # Notify user of refund
            await self.notification_service.send_refund_notification(bid.bidder_id, bid.amount)
    
    async def _process_proxy_bidding(self, auction_id: int, bid_id: int):
        """Process proxy bidding logic"""
        bid = self.db.query(AuctionBid).filter(AuctionBid.id == bid_id).first()
        if not bid or bid.bid_type != "auto" or not bid.max_bid_amount:
            return
        
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        
        # Check if there are competing proxy bids
        competing_proxy_bids = self.db.query(AuctionBid).filter(
            and_(
                AuctionBid.auction_id == auction_id,
                AuctionBid.id != bid_id,
                AuctionBid.bid_type == "auto",
                AuctionBid.max_bid_amount.isnot(None),
                AuctionBid.status == BidStatus.ACTIVE
            )
        ).order_by(desc(AuctionBid.max_bid_amount)).all()
        
        # Auto-bid up to max amount if needed
        current_bid_amount = bid.amount
        for competing_bid in competing_proxy_bids:
            if competing_bid.max_bid_amount > current_bid_amount:
                # Place automatic bid
                new_amount = min(
                    competing_bid.max_bid_amount + auction.minimum_bid_increment,
                    bid.max_bid_amount
                )
                
                if new_amount <= bid.max_bid_amount:
                    # Create new automatic bid
                    auto_bid = AuctionBid(
                        auction_id=auction_id,
                        bidder_id=bid.bidder_id,
                        amount=new_amount,
                        bid_type="auto",
                        max_bid_amount=bid.max_bid_amount,
                        status=BidStatus.ACTIVE,
                        is_winning=True
                    )
                    
                    # Mark competing bid as outbid
                    competing_bid.is_winning = False
                    competing_bid.is_outbid = True
                    
                    self.db.add(auto_bid)
                    self.db.commit()
                    
                    current_bid_amount = new_amount
    
    async def get_highest_bid(self, auction_id: int) -> Optional[AuctionBid]:
        """Get the current highest bid for an auction"""
        return self.db.query(AuctionBid).filter(
            and_(
                AuctionBid.auction_id == auction_id,
                AuctionBid.status == BidStatus.ACTIVE,
                AuctionBid.is_winning == True
            )
        ).first()
    
    async def get_auction_bids(self, auction_id: int, skip: int, limit: int) -> List[AuctionBid]:
        """Get all bids for an auction"""
        return self.db.query(AuctionBid).filter(
            AuctionBid.auction_id == auction_id
        ).order_by(desc(AuctionBid.amount)).offset(skip).limit(limit).all()
    
    async def get_user_bids(self, user_id: int, skip: int, limit: int) -> List[AuctionBid]:
        """Get all bids by a user"""
        return self.db.query(AuctionBid).filter(
            AuctionBid.bidder_id == user_id
        ).order_by(desc(AuctionBid.created_at)).offset(skip).limit(limit).all()
    
    async def retract_bid(self, bid_id: int, user_id: int) -> bool:
        """Retract a bid (only if auction allows it)"""
        bid = self.db.query(AuctionBid).filter(AuctionBid.id == bid_id).first()
        if not bid or bid.bidder_id != user_id:
            return False
        
        auction = self.db.query(Auction).filter(Auction.id == bid.auction_id).first()
        if not auction or auction.status != "active":
            return False
        
        # Check if bid is winning
        if bid.is_winning:
            raise ValueError("Cannot retract winning bid")
        
        # Cancel bid
        bid.status = BidStatus.CANCELLED
        self.db.commit()
        
        # Refund bid amount
        await self._refund_outbid_bid(bid_id)
        
        return True
