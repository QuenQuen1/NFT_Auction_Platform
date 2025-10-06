"""
NFT API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ...core.database import get_db
from ...core.auth import get_current_user
from ...models.database import User
from ...models.schemas.nft import (
    NFTCreate, NFTUpdate, NFTResponse, NFTCollectionCreate,
    NFTCollectionUpdate, NFTCollectionResponse
)
from ...services.nft.nft_service import NFTService
from ...services.nft.collection_service import CollectionService

router = APIRouter()

@router.post("/collections", response_model=NFTCollectionResponse)
async def create_collection(
    collection: NFTCollectionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new NFT collection"""
    collection_service = CollectionService(db)
    return await collection_service.create_collection(collection, current_user.id)

@router.get("/collections", response_model=List[NFTCollectionResponse])
async def list_collections(
    skip: int = 0,
    limit: int = 20,
    creator_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """List NFT collections"""
    collection_service = CollectionService(db)
    return await collection_service.list_collections(skip, limit, creator_id)

@router.get("/collections/{collection_id}", response_model=NFTCollectionResponse)
async def get_collection(
    collection_id: int,
    db: Session = Depends(get_db)
):
    """Get collection by ID"""
    collection_service = CollectionService(db)
    collection = await collection_service.get_collection(collection_id)
    
    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection not found"
        )
    
    return collection

@router.put("/collections/{collection_id}", response_model=NFTCollectionResponse)
async def update_collection(
    collection_id: int,
    collection_update: NFTCollectionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update collection (only by creator)"""
    collection_service = CollectionService(db)
    collection = await collection_service.get_collection(collection_id)
    
    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection not found"
        )
    
    if collection.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this collection"
        )
    
    return await collection_service.update_collection(collection_id, collection_update)

@router.post("/", response_model=NFTResponse)
async def create_nft(
    nft: NFTCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new NFT"""
    nft_service = NFTService(db)
    return await nft_service.create_nft(nft, current_user.id)

@router.get("/", response_model=List[NFTResponse])
async def list_nfts(
    skip: int = 0,
    limit: int = 20,
    collection_id: Optional[int] = None,
    owner_id: Optional[int] = None,
    creator_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """List NFTs with filtering"""
    nft_service = NFTService(db)
    return await nft_service.list_nfts(skip, limit, collection_id, owner_id, creator_id)

@router.get("/{nft_id}", response_model=NFTResponse)
async def get_nft(
    nft_id: int,
    db: Session = Depends(get_db)
):
    """Get NFT by ID"""
    nft_service = NFTService(db)
    nft = await nft_service.get_nft(nft_id)
    
    if not nft:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NFT not found"
        )
    
    return nft

@router.put("/{nft_id}", response_model=NFTResponse)
async def update_nft(
    nft_id: int,
    nft_update: NFTUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update NFT (only by owner or creator)"""
    nft_service = NFTService(db)
    nft = await nft_service.get_nft(nft_id)
    
    if not nft:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NFT not found"
        )
    
    if nft.owner_id != current_user.id and nft.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this NFT"
        )
    
    return await nft_service.update_nft(nft_id, nft_update)

@router.post("/{nft_id}/transfer")
async def transfer_nft(
    nft_id: int,
    to_user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Transfer NFT to another user"""
    nft_service = NFTService(db)
    nft = await nft_service.get_nft(nft_id)
    
    if not nft:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NFT not found"
        )
    
    if nft.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to transfer this NFT"
        )
    
    result = await nft_service.transfer_nft(nft_id, to_user_id, current_user.id)
    return {"message": "NFT transferred successfully", "transaction_hash": result}
