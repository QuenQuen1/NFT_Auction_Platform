"""
Tests for API endpoints
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
from datetime import datetime, timedelta
from decimal import Decimal

from ..main import app
from ..models.database import User, Auction, AuctionBid, NFT
from ..models.enums import AuctionStatus, BidStatus

client = TestClient(app)


class TestAuthEndpoints:
    """Test authentication endpoints"""

    def test_register_user_success(self):
        """Test successful user registration"""
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpassword123",
            "full_name": "Test User"
        }

        with patch('backend.services.user.user_service.UserService') as mock_service:
            mock_instance = mock_service.return_value
            mock_instance.get_user_by_email = Mock(return_value=None)
            mock_instance.get_user_by_username = Mock(return_value=None)
            
            # Mock created user
            created_user = User(
                id=1,
                username="testuser",
                email="test@example.com",
                full_name="Test User",
                is_active=True
            )
            mock_instance.create_user = Mock(return_value=created_user)

            response = client.post("/api/v1/users/register", json=user_data)

            assert response.status_code == 200
            assert response.json()["username"] == "testuser"
            assert response.json()["email"] == "test@example.com"

    def test_register_user_email_exists(self):
        """Test user registration with existing email"""
        user_data = {
            "username": "testuser",
            "email": "existing@example.com",
            "password": "testpassword123"
        }

        with patch('backend.services.user.user_service.UserService') as mock_service:
            mock_instance = mock_service.return_value
            # Mock existing user
            existing_user = User(id=1, email="existing@example.com")
            mock_instance.get_user_by_email = Mock(return_value=existing_user)

            response = client.post("/api/v1/users/register", json=user_data)

            assert response.status_code == 400
            assert "Email already registered" in response.json()["detail"]

    def test_login_success(self):
        """Test successful user login"""
        login_data = {
            "email": "test@example.com",
            "password": "testpassword123"
        }

        with patch('backend.services.user.user_service.UserService') as mock_service:
            mock_instance = mock_service.return_value
            
            # Mock authenticated user
            user = User(
                id=1,
                username="testuser",
                email="test@example.com",
                is_active=True
            )
            mock_instance.authenticate_user = Mock(return_value=user)

            response = client.post("/api/v1/users/login", json=login_data)

            assert response.status_code == 200
            assert "access_token" in response.json()
            assert response.json()["token_type"] == "bearer"

    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        login_data = {
            "email": "test@example.com",
            "password": "wrongpassword"
        }

        with patch('backend.services.user.user_service.UserService') as mock_service:
            mock_instance = mock_service.return_value
            mock_instance.authenticate_user = Mock(return_value=None)

            response = client.post("/api/v1/users/login", json=login_data)

            assert response.status_code == 401
            assert "Incorrect email or password" in response.json()["detail"]


class TestAuctionEndpoints:
    """Test auction endpoints"""

    def test_get_auctions(self):
        """Test getting list of auctions"""
        with patch('backend.services.auction.auction_service.AuctionService') as mock_service:
            mock_instance = mock_service.return_value
            
            # Mock auction list
            mock_auctions = [
                Auction(
                    id=1,
                    title="Test Auction",
                    creator_id=1,
                    nft_id=1,
                    starting_price=Decimal("1.0"),
                    minimum_bid_increment=Decimal("0.1"),
                    start_time=datetime.utcnow(),
                    end_time=datetime.utcnow() + timedelta(hours=24),
                    status=AuctionStatus.ACTIVE,
                    total_bids=0
                )
            ]
            mock_instance.list_auctions = Mock(return_value=mock_auctions)

            response = client.get("/api/v1/auctions")

            assert response.status_code == 200
            assert len(response.json()) == 1
            assert response.json()[0]["title"] == "Test Auction"

    def test_get_auction_by_id(self):
        """Test getting auction by ID"""
        with patch('backend.services.auction.auction_service.AuctionService') as mock_service:
            mock_instance = mock_service.return_value
            
            # Mock auction
            mock_auction = Auction(
                id=1,
                title="Test Auction",
                creator_id=1,
                nft_id=1,
                starting_price=Decimal("1.0"),
                minimum_bid_increment=Decimal("0.1"),
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow() + timedelta(hours=24),
                status=AuctionStatus.ACTIVE,
                total_bids=0
            )
            mock_instance.get_auction = Mock(return_value=mock_auction)

            response = client.get("/api/v1/auctions/1")

            assert response.status_code == 200
            assert response.json()["id"] == 1
            assert response.json()["title"] == "Test Auction"

    def test_get_auction_not_found(self):
        """Test getting non-existent auction"""
        with patch('backend.services.auction.auction_service.AuctionService') as mock_service:
            mock_instance = mock_service.return_value
            mock_instance.get_auction = Mock(return_value=None)

            response = client.get("/api/v1/auctions/999")

            assert response.status_code == 404
            assert "Auction not found" in response.json()["detail"]

    def test_create_auction_unauthorized(self):
        """Test creating auction without authentication"""
        auction_data = {
            "title": "Test Auction",
            "nft_id": 1,
            "starting_price": 1.0,
            "start_time": datetime.utcnow().isoformat(),
            "end_time": (datetime.utcnow() + timedelta(hours=24)).isoformat()
        }

        response = client.post("/api/v1/auctions", json=auction_data)

        assert response.status_code == 401

    def test_place_bid_unauthorized(self):
        """Test placing bid without authentication"""
        bid_data = {
            "amount": 1.5
        }

        response = client.post("/api/v1/auctions/1/bids", json=bid_data)

        assert response.status_code == 401


class TestBidEndpoints:
    """Test bid endpoints"""

    @patch('backend.core.auth.get_current_user')
    def test_place_bid_success(self, mock_get_current_user):
        """Test successful bid placement"""
        # Mock authenticated user
        user = User(
            id=2,
            username="bidder",
            email="bidder@example.com",
            is_active=True
        )
        mock_get_current_user.return_value = user

        bid_data = {
            "amount": 1.5,
            "bid_type": "manual"
        }

        with patch('backend.services.auction.auction_service.AuctionService') as mock_auction_service, \
             patch('backend.services.auction.bid_service.BidService') as mock_bid_service:
            
            # Mock auction service
            mock_auction_instance = mock_auction_service.return_value
            mock_auction = Auction(
                id=1,
                title="Test Auction",
                creator_id=1,
                nft_id=1,
                starting_price=Decimal("1.0"),
                minimum_bid_increment=Decimal("0.1"),
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow() + timedelta(hours=24),
                status=AuctionStatus.ACTIVE,
                total_bids=0
            )
            mock_auction_instance.get_auction = Mock(return_value=mock_auction)

            # Mock bid service
            mock_bid_instance = mock_bid_service.return_value
            mock_bid = AuctionBid(
                id=1,
                auction_id=1,
                bidder_id=2,
                amount=Decimal("1.5"),
                status=BidStatus.ACTIVE,
                is_winning=True,
                is_outbid=False
            )
            mock_bid_instance.place_bid = Mock(return_value=mock_bid)

            response = client.post("/api/v1/auctions/1/bids", json=bid_data)

            assert response.status_code == 200
            assert response.json()["amount"] == 1.5
            assert response.json()["bidder_id"] == 2

    @patch('backend.core.auth.get_current_user')
    def test_place_bid_on_own_auction(self, mock_get_current_user):
        """Test placing bid on own auction (should fail)"""
        # Mock authenticated user who is also the auction creator
        user = User(
            id=1,
            username="creator",
            email="creator@example.com",
            is_active=True
        )
        mock_get_current_user.return_value = user

        bid_data = {
            "amount": 1.5
        }

        with patch('backend.services.auction.auction_service.AuctionService') as mock_service:
            mock_instance = mock_service.return_value
            mock_auction = Auction(
                id=1,
                title="Test Auction",
                creator_id=1,  # Same as user ID
                nft_id=1,
                starting_price=Decimal("1.0"),
                minimum_bid_increment=Decimal("0.1"),
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow() + timedelta(hours=24),
                status=AuctionStatus.ACTIVE,
                total_bids=0
            )
            mock_instance.get_auction = Mock(return_value=mock_auction)

            response = client.post("/api/v1/auctions/1/bids", json=bid_data)

            assert response.status_code == 400
            assert "Cannot bid on your own auction" in response.json()["detail"]

    def test_get_auction_bids(self):
        """Test getting bids for an auction"""
        with patch('backend.services.auction.bid_service.BidService') as mock_service:
            mock_instance = mock_service.return_value
            
            # Mock bids
            mock_bids = [
                AuctionBid(
                    id=1,
                    auction_id=1,
                    bidder_id=2,
                    amount=Decimal("1.5"),
                    status=BidStatus.ACTIVE,
                    is_winning=True,
                    is_outbid=False
                ),
                AuctionBid(
                    id=2,
                    auction_id=1,
                    bidder_id=3,
                    amount=Decimal("1.2"),
                    status=BidStatus.OUTBID,
                    is_winning=False,
                    is_outbid=True
                )
            ]
            mock_instance.get_auction_bids = Mock(return_value=mock_bids)

            response = client.get("/api/v1/auctions/1/bids")

            assert response.status_code == 200
            assert len(response.json()) == 2
            assert response.json()[0]["amount"] == 1.5
            assert response.json()[1]["amount"] == 1.2


class TestAdminEndpoints:
    """Test admin endpoints"""

    @patch('backend.core.auth.get_admin_user')
    def test_get_platform_stats(self, mock_get_admin_user):
        """Test getting platform statistics"""
        # Mock admin user
        admin_user = User(
            id=1,
            username="admin",
            email="admin@example.com",
            is_admin=True,
            is_active=True
        )
        mock_get_admin_user.return_value = admin_user

        with patch('backend.services.admin.analytics_service.AnalyticsService') as mock_service:
            mock_instance = mock_service.return_value
            mock_stats = {
                "total_users": 100,
                "total_auctions": 50,
                "total_volume": 1000.0,
                "active_auctions": 10
            }
            mock_instance.get_platform_stats = Mock(return_value=mock_stats)

            response = client.get("/api/v1/admin/stats")

            assert response.status_code == 200
            assert response.json()["total_users"] == 100
            assert response.json()["total_auctions"] == 50

    @patch('backend.core.auth.get_admin_user')
    def test_verify_user(self, mock_get_admin_user):
        """Test verifying a user"""
        # Mock admin user
        admin_user = User(
            id=1,
            username="admin",
            email="admin@example.com",
            is_admin=True,
            is_active=True
        )
        mock_get_admin_user.return_value = admin_user

        with patch('backend.services.admin.admin_service.AdminService') as mock_service:
            mock_instance = mock_service.return_value
            mock_instance.verify_user = Mock()

            response = client.put("/api/v1/admin/users/2/verify")

            assert response.status_code == 200
            assert "User verified successfully" in response.json()["message"]
            mock_instance.verify_user.assert_called_once_with(2)
