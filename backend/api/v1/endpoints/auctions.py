"""
Auction API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from ...core.database import get_db
from ...core.auth import get_current_user
from ...models.database import User, Auction, AuctionBid
from ...models.schemas.auction import (
    AuctionCreate, AuctionUpdate, AuctionResponse, AuctionBidCreate, 
    AuctionBidResponse, AuctionListResponse
)
from ...services.auction.auction_service import AuctionService
from ...services.auction.bid_service import BidService

router = APIRouter()

@router.post("/", response_model=AuctionResponse)
async def create_auction(
    auction: AuctionCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new auction"""
    auction_service = AuctionService(db)
    return await auction_service.create_auction(auction, current_user.id, background_tasks)

@router.get("/", response_model=List[AuctionListResponse])
async def list_auctions(
    skip: int = 0,
    limit: int = 20,
    status: Optional[str] = None,
    auction_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all auctions with filtering"""
    auction_service = AuctionService(db)
    return await auction_service.list_auctions(skip, limit, status, auction_type)

@router.get("/{auction_id}", response_model=AuctionResponse)
async def get_auction(
    auction_id: int,
    db: Session = Depends(get_db)
):
    """Get auction by ID"""
    auction_service = AuctionService(db)
    auction = await auction_service.get_auction(auction_id)
    if not auction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Auction not found"
        )
    return auction

@router.put("/{auction_id}", response_model=AuctionResponse)
async def update_auction(
    auction_id: int,
    auction_update: AuctionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update auction (only by creator)"""
    auction_service = AuctionService(db)
    auction = await auction_service.get_auction(auction_id)
    
    if not auction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Auction not found"
        )
    
    if auction.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this auction"
        )
    
    return await auction_service.update_auction(auction_id, auction_update)

@router.delete("/{auction_id}")
async def cancel_auction(
    auction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel auction (only by creator)"""
    auction_service = AuctionService(db)
    auction = await auction_service.get_auction(auction_id)
    
    if not auction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Auction not found"
        )
    
    if auction.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to cancel this auction"
        )
    
    await auction_service.cancel_auction(auction_id)
    return {"message": "Auction cancelled successfully"}

@router.post("/{auction_id}/bids", response_model=AuctionBidResponse)
async def place_bid(
    auction_id: int,
    bid: AuctionBidCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Place a bid on an auction"""
    bid_service = BidService(db)
    
    # Check if auction exists and is active
    auction_service = AuctionService(db)
    auction = await auction_service.get_auction(auction_id)
    
    if not auction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Auction not found"
        )
    
    if auction.status != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Auction is not active"
        )
    
    if auction.creator_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot bid on your own auction"
        )
    
    return await bid_service.place_bid(auction_id, bid, current_user.id, background_tasks)

@router.get("/{auction_id}/bids", response_model=List[AuctionBidResponse])
async def get_auction_bids(
    auction_id: int,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all bids for an auction"""
    bid_service = BidService(db)
    return await bid_service.get_auction_bids(auction_id, skip, limit)

@router.get("/{auction_id}/highest-bid", response_model=AuctionBidResponse)
async def get_highest_bid(
    auction_id: int,
    db: Session = Depends(get_db)
):
    """Get the current highest bid for an auction"""
    bid_service = BidService(db)
    highest_bid = await bid_service.get_highest_bid(auction_id)
    
    if not highest_bid:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No bids found for this auction"
        )
    
    return highest_bid

@router.post("/{auction_id}/buy-now")
async def buy_now(
    auction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Execute buy now if available"""
    auction_service = AuctionService(db)
    auction = await auction_service.get_auction(auction_id)
    
    if not auction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Auction not found"
        )
    
    if not auction.buy_now_price:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Buy now not available for this auction"
        )
    
    if auction.creator_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot buy your own auction"
        )
    
    result = await auction_service.execute_buy_now(auction_id, current_user.id)
    return {"message": "Buy now executed successfully", "transaction_hash": result}
