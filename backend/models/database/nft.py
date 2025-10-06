"""
NFT database models
"""

from sqlalchemy import Column, String, Boolean, DateTime, Text, Integer, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from .base import Base, IDMixin, TimestampMixin
from ..enums import NFTStatus

class NFTCollection(Base, IDMixin, TimestampMixin):
    """NFT Collection model"""
    __tablename__ = "nft_collections"
    
    # Basic information
    name = Column(String(200), nullable=False)
    symbol = Column(String(50), nullable=False)
    description = Column(Text, nullable=True)
    
    # Contract information
    contract_address = Column(String(42), unique=True, index=True, nullable=False)
    token_standard = Column(String(20), default="ERC721", nullable=False)
    
    # Collection metadata
    image_url = Column(String(500), nullable=True)
    banner_url = Column(String(500), nullable=True)
    website_url = Column(String(500), nullable=True)
    twitter_url = Column(String(500), nullable=True)
    discord_url = Column(String(500), nullable=True)
    
    # Creator information
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Statistics
    total_supply = Column(Integer, nullable=True)
    total_minted = Column(Integer, default=0, nullable=False)
    floor_price = Column(String(50), nullable=True)
    
    # Relationships
    creator = relationship("User")
    nfts = relationship("NFT", back_populates="collection")

class NFT(Base, IDMixin, TimestampMixin):
    """NFT model"""
    __tablename__ = "nfts"
    
    # Basic information
    token_id = Column(String(50), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Collection reference
    collection_id = Column(Integer, ForeignKey("nft_collections.id"), nullable=False)
    
    # Ownership
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Contract information
    contract_address = Column(String(42), nullable=False)
    token_uri = Column(String(500), nullable=True)
    
    # Status
    status = Column(Enum(NFTStatus), default=NFTStatus.MINTED, nullable=False)
    
    # Metadata
    image_url = Column(String(500), nullable=True)
    animation_url = Column(String(500), nullable=True)
    attributes = Column(JSON, nullable=True)
    
    # Relationships
    collection = relationship("NFTCollection", back_populates="nfts")
    owner = relationship("User", foreign_keys=[owner_id], back_populates="owned_nfts")
    creator = relationship("User", foreign_keys=[creator_id])
    auction = relationship("Auction", back_populates="nft", uselist=False)

class NFTMetadata(Base, IDMixin, TimestampMixin):
    """NFT Metadata model"""
    __tablename__ = "nft_metadata"
    
    # NFT reference
    nft_id = Column(Integer, ForeignKey("nfts.id"), nullable=False, unique=True)
    
    # Metadata fields
    name = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    image = Column(String(500), nullable=True)
    animation_url = Column(String(500), nullable=True)
    external_url = Column(String(500), nullable=True)
    background_color = Column(String(7), nullable=True)
    
    # Attributes
    attributes = Column(JSON, nullable=True)
    
    # Relationships
    nft = relationship("NFT")
