"""
Auction Service - Core business logic for auctions
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime, timedelta
from typing import Optional, List
from decimal import Decimal
import asyncio

from ...models.database import Auction, AuctionBid, User, NFT
from ...models.schemas.auction import AuctionCreate, AuctionUpdate
from ...models.enums import AuctionStatus, BidStatus
from ...services.blockchain.blockchain_service import BlockchainService
from ...services.notification.notification_service import NotificationService
from ...services.transaction.transaction_service import TransactionService

class AuctionService:
    """Service for auction operations"""
    
    def __init__(self, db: Session):
        self.db = db
        self.blockchain_service = BlockchainService()
        self.notification_service = NotificationService(db)
        self.transaction_service = TransactionService(db)
    
    async def create_auction(self, auction_data: AuctionCreate, creator_id: int, background_tasks) -> Auction:
        """Create a new auction"""
        
        # Validate NFT ownership
        nft = self.db.query(NFT).filter(
            and_(NFT.id == auction_data.nft_id, NFT.owner_id == creator_id)
        ).first()
        
        if not nft:
            raise ValueError("NFT not found or not owned by user")
        
        # Create auction
        auction = Auction(
            title=auction_data.title,
            description=auction_data.description,
            creator_id=creator_id,
            nft_id=auction_data.nft_id,
            starting_price=auction_data.starting_price,
            reserve_price=auction_data.reserve_price,
            buy_now_price=auction_data.buy_now_price,
            minimum_bid_increment=auction_data.minimum_bid_increment,
            start_time=auction_data.start_time,
            end_time=auction_data.end_time,
            extension_time=auction_data.extension_time,
            auction_type=auction_data.auction_type,
            auto_extend_on_late_bid=auction_data.auto_extend_on_late_bid,
            extension_threshold=auction_data.extension_threshold
        )
        
        self.db.add(auction)
        self.db.commit()
        self.db.refresh(auction)
        
        # Schedule auction start if it's scheduled for the future
        if auction_data.start_time > datetime.utcnow():
            background_tasks.add_task(self._schedule_auction_start, auction.id)
        else:
            await self._start_auction(auction.id)
        
        # Schedule auction end monitoring
        background_tasks.add_task(self._monitor_auction_end, auction.id)
        
        return auction
    
    async def _start_auction(self, auction_id: int):
        """Start an auction"""
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        if auction and auction.status == AuctionStatus.SCHEDULED:
            auction.status = AuctionStatus.ACTIVE
            self.db.commit()
            
            # Notify participants
            await self.notification_service.send_auction_started_notification(auction_id)
    
    async def _schedule_auction_start(self, auction_id: int):
        """Schedule auction start"""
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        if not auction:
            return
        
        # Wait until start time
        wait_time = (auction.start_time - datetime.utcnow()).total_seconds()
        if wait_time > 0:
            await asyncio.sleep(wait_time)
        
        await self._start_auction(auction_id)
    
    async def _monitor_auction_end(self, auction_id: int):
        """Monitor auction end and handle extensions"""
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        if not auction:
            return
        
        while auction.status == AuctionStatus.ACTIVE:
            now = datetime.utcnow()
            time_remaining = (auction.end_time - now).total_seconds()
            
            # Check if auction should end
            if time_remaining <= 0:
                await self._end_auction(auction_id)
                break
            
            # Check if we need to send ending soon notifications
            if time_remaining <= auction.extension_threshold:
                await self.notification_service.send_auction_ending_notification(auction_id)
            
            # Wait before next check
            await asyncio.sleep(30)  # Check every 30 seconds
    
    async def _end_auction(self, auction_id: int):
        """End an auction and determine winner"""
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        if not auction or auction.status != AuctionStatus.ACTIVE:
            return
        
        # Get winning bid
        winning_bid = self.db.query(AuctionBid).filter(
            and_(
                AuctionBid.auction_id == auction_id,
                AuctionBid.status == BidStatus.ACTIVE,
                AuctionBid.is_winning == True
            )
        ).first()
        
        if winning_bid:
            # Check if reserve price is met
            if auction.reserve_price and winning_bid.amount < auction.reserve_price:
                # Reserve not met, auction ends without winner
                auction.status = AuctionStatus.ENDED
                auction.winner_id = None
                self.db.commit()
                
                # Refund all bids
                await self._refund_all_bids(auction_id)
                
                # Notify all bidders
                await self.notification_service.send_auction_reserve_not_met_notification(auction_id)
            else:
                # Reserve met, auction has winner
                auction.status = AuctionStatus.ENDED
                auction.winner_id = winning_bid.bidder_id
                auction.highest_bid_amount = winning_bid.amount
                self.db.commit()
                
                # Transfer NFT to winner
                await self._transfer_nft_to_winner(auction_id, winning_bid.bidder_id)
                
                # Notify winner and other bidders
                await self.notification_service.send_auction_won_notification(auction_id, winning_bid.bidder_id)
                await self.notification_service.send_auction_lost_notification(auction_id, winning_bid.bidder_id)
        else:
            # No bids, auction ends without winner
            auction.status = AuctionStatus.ENDED
            auction.winner_id = None
            self.db.commit()
            
            # Notify creator
            await self.notification_service.send_auction_no_bids_notification(auction_id)
    
    async def _refund_all_bids(self, auction_id: int):
        """Refund all bids for an auction"""
        bids = self.db.query(AuctionBid).filter(
            and_(
                AuctionBid.auction_id == auction_id,
                AuctionBid.status == BidStatus.ACTIVE
            )
        ).all()
        
        for bid in bids:
            await self._refund_bid(bid.id)
    
    async def _refund_bid(self, bid_id: int):
        """Refund a specific bid"""
        bid = self.db.query(AuctionBid).filter(AuctionBid.id == bid_id).first()
        if not bid or bid.status != BidStatus.ACTIVE:
            return
        
        # Create refund transaction
        refund_tx = await self.transaction_service.create_refund_transaction(
            bid.bidder_id, bid.amount, bid.auction_id, "Auction reserve not met"
        )
        
        if refund_tx:
            bid.refund_transaction_hash = refund_tx.transaction_hash
            bid.status = BidStatus.REFUNDED
            self.db.commit()
            
            # Notify user of refund
            await self.notification_service.send_refund_notification(bid.bidder_id, bid.amount)
    
    async def _transfer_nft_to_winner(self, auction_id: int, winner_id: int):
        """Transfer NFT to auction winner"""
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        if not auction:
            return
        
        # Update NFT owner
        nft = self.db.query(NFT).filter(NFT.id == auction.nft_id).first()
        if nft:
            nft.owner_id = winner_id
            nft.status = "transferred"
            self.db.commit()
            
            # Create blockchain transaction
            await self.blockchain_service.transfer_nft(
                nft.contract_address,
                nft.token_id,
                winner_id
            )
    
    async def extend_auction_on_late_bid(self, auction_id: int, bid_time: datetime):
        """Extend auction when a late bid is placed"""
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        if not auction or not auction.auto_extend_on_late_bid:
            return
        
        now = datetime.utcnow()
        time_remaining = (auction.end_time - now).total_seconds()
        
        # If bid was placed within extension threshold, extend auction
        if time_remaining <= auction.extension_threshold:
            auction.end_time = now + timedelta(seconds=auction.extension_time)
            self.db.commit()
            
            # Notify all participants about extension
            await self.notification_service.send_auction_extended_notification(auction_id)
    
    async def get_auction(self, auction_id: int) -> Optional[Auction]:
        """Get auction by ID"""
        return self.db.query(Auction).filter(Auction.id == auction_id).first()
    
    async def list_auctions(self, skip: int, limit: int, status: Optional[str] = None, auction_type: Optional[str] = None) -> List[Auction]:
        """List auctions with filtering"""
        query = self.db.query(Auction)
        
        if status:
            query = query.filter(Auction.status == status)
        if auction_type:
            query = query.filter(Auction.auction_type == auction_type)
        
        return query.offset(skip).limit(limit).all()
    
    async def update_auction(self, auction_id: int, auction_update: AuctionUpdate) -> Optional[Auction]:
        """Update auction"""
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        if not auction:
            return None
        
        # Only allow updates if auction hasn't started
        if auction.status != AuctionStatus.SCHEDULED:
            raise ValueError("Cannot update auction that has already started")
        
        # Update fields
        for field, value in auction_update.dict(exclude_unset=True).items():
            setattr(auction, field, value)
        
        self.db.commit()
        self.db.refresh(auction)
        return auction
    
    async def cancel_auction(self, auction_id: int):
        """Cancel auction"""
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        if not auction:
            return
        
        if auction.status not in [AuctionStatus.SCHEDULED, AuctionStatus.ACTIVE]:
            raise ValueError("Cannot cancel auction that has already ended")
        
        auction.status = AuctionStatus.CANCELLED
        self.db.commit()
        
        # Refund all bids if auction was active
        if auction.status == AuctionStatus.ACTIVE:
            await self._refund_all_bids(auction_id)
        
        # Notify all participants
        await self.notification_service.send_auction_cancelled_notification(auction_id)
    
    async def execute_buy_now(self, auction_id: int, buyer_id: int) -> str:
        """Execute buy now purchase"""
        auction = self.db.query(Auction).filter(Auction.id == auction_id).first()
        if not auction or not auction.buy_now_price:
            raise ValueError("Buy now not available")
        
        if auction.status != AuctionStatus.ACTIVE:
            raise ValueError("Auction is not active")
        
        # Create purchase transaction
        transaction = await self.transaction_service.create_purchase_transaction(
            buyer_id, auction.buy_now_price, auction_id
        )
        
        # End auction immediately
        auction.status = AuctionStatus.ENDED
        auction.winner_id = buyer_id
        auction.highest_bid_amount = auction.buy_now_price
        self.db.commit()
        
        # Transfer NFT
        await self._transfer_nft_to_winner(auction_id, buyer_id)
        
        # Refund all existing bids
        await self._refund_all_bids(auction_id)
        
        return transaction.transaction_hash
