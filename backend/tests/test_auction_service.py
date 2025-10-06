"""
Tests for Auction Service
"""

import pytest
from datetime import datetime, timedelta
from decimal import Decimal
from sqlalchemy.orm import Session
from unittest.mock import Mock, AsyncMock

from ..models.database import Auction, AuctionBid, User, NFT
from ..models.enums import AuctionStatus, BidStatus
from ..services.auction.auction_service import AuctionService
from ..services.auction.bid_service import BidService


class TestAuctionService:
    """Test cases for AuctionService"""

    @pytest.fixture
    def mock_db(self):
        """Mock database session"""
        return Mock(spec=Session)

    @pytest.fixture
    def auction_service(self, mock_db):
        """Auction service instance with mocked dependencies"""
        service = AuctionService(mock_db)
        service.blockchain_service = AsyncMock()
        service.notification_service = AsyncMock()
        service.transaction_service = AsyncMock()
        return service

    @pytest.fixture
    def sample_user(self):
        """Sample user for testing"""
        return User(
            id=1,
            username="testuser",
            email="test@example.com",
            hashed_password="hashed_password",
            is_active=True
        )

    @pytest.fixture
    def sample_nft(self):
        """Sample NFT for testing"""
        return NFT(
            id=1,
            token_id="123",
            name="Test NFT",
            contract_address="0x123456789",
            owner_id=1,
            creator_id=1,
            status="minted"
        )

    @pytest.fixture
    def sample_auction(self, sample_user, sample_nft):
        """Sample auction for testing"""
        return Auction(
            id=1,
            title="Test Auction",
            description="Test auction description",
            creator_id=sample_user.id,
            nft_id=sample_nft.id,
            starting_price=Decimal("1.0"),
            reserve_price=Decimal("2.0"),
            buy_now_price=Decimal("5.0"),
            minimum_bid_increment=Decimal("0.1"),
            start_time=datetime.utcnow(),
            end_time=datetime.utcnow() + timedelta(hours=24),
            extension_time=300,
            status=AuctionStatus.ACTIVE,
            auto_extend_on_late_bid=True,
            extension_threshold=60
        )

    @pytest.mark.asyncio
    async def test_create_auction_success(self, auction_service, mock_db, sample_user, sample_nft):
        """Test successful auction creation"""
        # Mock database queries
        mock_db.query.return_value.filter.return_value.first.return_value = sample_nft
        mock_db.add = Mock()
        mock_db.commit = Mock()
        mock_db.refresh = Mock(side_effect=lambda x: setattr(x, 'id', 1))

        # Mock auction data
        auction_data = Mock()
        auction_data.nft_id = 1
        auction_data.starting_price = Decimal("1.0")
        auction_data.start_time = datetime.utcnow()
        auction_data.end_time = datetime.utcnow() + timedelta(hours=24)

        # Test auction creation
        result = await auction_service.create_auction(auction_data, sample_user.id, Mock())

        # Assertions
        assert result is not None
        mock_db.add.assert_called_once()
        mock_db.commit.assert_called_once()
        mock_db.refresh.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_auction_nft_not_found(self, auction_service, mock_db, sample_user):
        """Test auction creation with non-existent NFT"""
        # Mock database query to return None
        mock_db.query.return_value.filter.return_value.first.return_value = None

        # Mock auction data
        auction_data = Mock()
        auction_data.nft_id = 999  # Non-existent NFT

        # Test should raise ValueError
        with pytest.raises(ValueError, match="NFT not found or not owned by user"):
            await auction_service.create_auction(auction_data, sample_user.id, Mock())

    @pytest.mark.asyncio
    async def test_extend_auction_on_late_bid(self, auction_service, mock_db, sample_auction):
        """Test auction extension on late bid"""
        # Mock database query
        mock_db.query.return_value.filter.return_value.first.return_value = sample_auction
        mock_db.commit = Mock()

        # Test extension
        bid_time = datetime.utcnow() - timedelta(seconds=30)  # 30 seconds ago
        await auction_service.extend_auction_on_late_bid(sample_auction.id, bid_time)

        # Assertions
        mock_db.commit.assert_called_once()
        # Check that end_time was extended
        assert sample_auction.end_time > datetime.utcnow()

    @pytest.mark.asyncio
    async def test_end_auction_with_winner(self, auction_service, mock_db, sample_auction):
        """Test ending auction with a winner"""
        # Create winning bid
        winning_bid = AuctionBid(
            id=1,
            auction_id=sample_auction.id,
            bidder_id=2,
            amount=Decimal("3.0"),
            status=BidStatus.ACTIVE,
            is_winning=True
        )

        # Mock database queries
        mock_db.query.return_value.filter.return_value.first.return_value = sample_auction
        mock_db.query.return_value.filter.return_value.all.return_value = [winning_bid]
        mock_db.commit = Mock()

        # Mock NFT
        nft = Mock()
        nft.id = 1
        nft.owner_id = 1
        mock_db.query.return_value.filter.return_value.first.return_value = nft

        # Test ending auction
        await auction_service._end_auction(sample_auction.id)

        # Assertions
        assert sample_auction.status == AuctionStatus.ENDED
        assert sample_auction.winner_id == winning_bid.bidder_id
        assert sample_auction.highest_bid_amount == winning_bid.amount
        mock_db.commit.assert_called()

    @pytest.mark.asyncio
    async def test_end_auction_reserve_not_met(self, auction_service, mock_db, sample_auction):
        """Test ending auction when reserve price is not met"""
        # Create bid below reserve
        bid_below_reserve = AuctionBid(
            id=1,
            auction_id=sample_auction.id,
            bidder_id=2,
            amount=Decimal("1.5"),  # Below reserve of 2.0
            status=BidStatus.ACTIVE,
            is_winning=True
        )

        # Mock database queries
        mock_db.query.return_value.filter.return_value.first.return_value = sample_auction
        mock_db.query.return_value.filter.return_value.all.return_value = [bid_below_reserve]
        mock_db.commit = Mock()

        # Test ending auction
        await auction_service._end_auction(sample_auction.id)

        # Assertions
        assert sample_auction.status == AuctionStatus.ENDED
        assert sample_auction.winner_id is None
        # Should have called refund method
        auction_service._refund_all_bids.assert_called_once_with(sample_auction.id)


class TestBidService:
    """Test cases for BidService"""

    @pytest.fixture
    def mock_db(self):
        """Mock database session"""
        return Mock(spec=Session)

    @pytest.fixture
    def bid_service(self, mock_db):
        """Bid service instance with mocked dependencies"""
        service = BidService(mock_db)
        service.auction_service = AsyncMock()
        service.blockchain_service = AsyncMock()
        service.notification_service = AsyncMock()
        service.transaction_service = AsyncMock()
        return service

    @pytest.fixture
    def sample_auction(self):
        """Sample active auction"""
        return Auction(
            id=1,
            title="Test Auction",
            creator_id=1,
            nft_id=1,
            starting_price=Decimal("1.0"),
            minimum_bid_increment=Decimal("0.1"),
            start_time=datetime.utcnow() - timedelta(hours=1),
            end_time=datetime.utcnow() + timedelta(hours=23),
            status=AuctionStatus.ACTIVE,
            total_bids=0
        )

    @pytest.fixture
    def sample_bid_data(self):
        """Sample bid data"""
        bid_data = Mock()
        bid_data.amount = Decimal("1.5")
        bid_data.bid_type = "manual"
        bid_data.max_bid_amount = None
        return bid_data

    @pytest.mark.asyncio
    async def test_place_bid_success(self, bid_service, mock_db, sample_auction, sample_bid_data):
        """Test successful bid placement"""
        # Mock database queries
        mock_db.query.return_value.filter.return_value.first.return_value = sample_auction
        mock_db.add = Mock()
        mock_db.commit = Mock()
        mock_db.refresh = Mock(side_effect=lambda x: setattr(x, 'id', 1))

        # Mock transaction service
        mock_transaction = Mock()
        mock_transaction.transaction_hash = "0x123456"
        bid_service.transaction_service.create_bid_transaction = AsyncMock(return_value=mock_transaction)

        # Mock get_highest_bid to return None (first bid)
        bid_service.get_highest_bid = AsyncMock(return_value=None)

        # Test bid placement
        result = await bid_service.place_bid(1, sample_bid_data, 2, Mock())

        # Assertions
        assert result is not None
        assert result.amount == sample_bid_data.amount
        assert result.bidder_id == 2
        assert result.status == BidStatus.ACTIVE
        mock_db.add.assert_called_once()
        mock_db.commit.assert_called()

    @pytest.mark.asyncio
    async def test_place_bid_below_minimum(self, bid_service, mock_db, sample_auction, sample_bid_data):
        """Test bid placement below minimum amount"""
        # Set bid amount below starting price
        sample_bid_data.amount = Decimal("0.5")  # Below starting price of 1.0

        # Mock database query
        mock_db.query.return_value.filter.return_value.first.return_value = sample_auction

        # Mock get_highest_bid to return None (first bid)
        bid_service.get_highest_bid = AsyncMock(return_value=None)

        # Test should raise ValueError
        with pytest.raises(ValueError, match="First bid must be at least"):
            await bid_service.place_bid(1, sample_bid_data, 2, Mock())

    @pytest.mark.asyncio
    async def test_place_bid_increment_too_small(self, bid_service, mock_db, sample_auction, sample_bid_data):
        """Test bid placement with increment too small"""
        # Create existing highest bid
        existing_bid = AuctionBid(
            id=1,
            auction_id=1,
            bidder_id=3,
            amount=Decimal("1.5"),
            status=BidStatus.ACTIVE,
            is_winning=True
        )

        # Set new bid amount too small
        sample_bid_data.amount = Decimal("1.55")  # Should be at least 1.6 (1.5 + 0.1)

        # Mock database queries
        mock_db.query.return_value.filter.return_value.first.return_value = sample_auction
        bid_service.get_highest_bid = AsyncMock(return_value=existing_bid)

        # Test should raise ValueError
        with pytest.raises(ValueError, match="Bid amount must be at least"):
            await bid_service.place_bid(1, sample_bid_data, 2, Mock())

    @pytest.mark.asyncio
    async def test_place_bid_outbids_previous(self, bid_service, mock_db, sample_auction, sample_bid_data):
        """Test bid placement that outbids previous bid"""
        # Create existing highest bid
        existing_bid = AuctionBid(
            id=1,
            auction_id=1,
            bidder_id=3,
            amount=Decimal("1.5"),
            status=BidStatus.ACTIVE,
            is_winning=True
        )

        # Set new bid amount that outbids
        sample_bid_data.amount = Decimal("2.0")

        # Mock database queries
        mock_db.query.return_value.filter.return_value.first.return_value = sample_auction
        mock_db.add = Mock()
        mock_db.commit = Mock()
        mock_db.refresh = Mock(side_effect=lambda x: setattr(x, 'id', 2))

        # Mock transaction service
        mock_transaction = Mock()
        mock_transaction.transaction_hash = "0x123456"
        bid_service.transaction_service.create_bid_transaction = AsyncMock(return_value=mock_transaction)

        # Mock get_highest_bid
        bid_service.get_highest_bid = AsyncMock(return_value=existing_bid)

        # Test bid placement
        result = await bid_service.place_bid(1, sample_bid_data, 2, Mock())

        # Assertions
        assert result is not None
        assert result.is_winning is True
        assert existing_bid.is_winning is False
        assert existing_bid.is_outbid is True
        mock_db.commit.assert_called()

    @pytest.mark.asyncio
    async def test_get_highest_bid(self, bid_service, mock_db):
        """Test getting highest bid"""
        # Create winning bid
        winning_bid = AuctionBid(
            id=1,
            auction_id=1,
            bidder_id=2,
            amount=Decimal("2.0"),
            status=BidStatus.ACTIVE,
            is_winning=True
        )

        # Mock database query
        mock_db.query.return_value.filter.return_value.first.return_value = winning_bid

        # Test getting highest bid
        result = await bid_service.get_highest_bid(1)

        # Assertions
        assert result == winning_bid
