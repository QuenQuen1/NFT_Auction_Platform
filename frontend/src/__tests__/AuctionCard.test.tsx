/**
 * Tests for AuctionCard component
 */

import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import AuctionCard from '../components/auction/AuctionCard';
import { Auction } from '../types/auction';

// Mock date-fns
jest.mock('date-fns', () => ({
  formatDistanceToNow: jest.fn(() => '2 hours ago'),
}));

// Mock framer-motion
jest.mock('framer-motion', () => ({
  motion: {
    div: ({ children, ...props }: any) => <div {...props}>{children}</div>,
  },
}));

// Mock react-countdown
jest.mock('react-countdown', () => {
  return function MockCountdown({ renderer }: any) {
    return renderer({
      days: 0,
      hours: 2,
      minutes: 30,
      seconds: 45,
      completed: false,
    });
  };
});

const mockAuction: Auction = {
  id: 1,
  title: 'Test NFT Auction',
  description: 'A beautiful test NFT',
  creator_id: 1,
  nft_id: 1,
  starting_price: 1.0,
  reserve_price: 2.0,
  buy_now_price: 5.0,
  minimum_bid_increment: 0.1,
  start_time: '2024-01-01T10:00:00Z',
  end_time: '2024-01-02T10:00:00Z',
  extension_time: 300,
  status: 'active',
  auction_type: 'english',
  total_bids: 3,
  highest_bid_amount: 1.5,
  winner_id: undefined,
  auto_extend_on_late_bid: true,
  extension_threshold: 60,
  created_at: '2024-01-01T09:00:00Z',
  updated_at: '2024-01-01T09:00:00Z',
  nft: {
    id: 1,
    token_id: '123',
    name: 'Test NFT',
    collection_id: 1,
    owner_id: 1,
    creator_id: 1,
    contract_address: '0x123456789',
    status: 'auctioned',
    image_url: 'https://example.com/nft.jpg',
    created_at: '2024-01-01T08:00:00Z',
    updated_at: '2024-01-01T08:00:00Z',
  },
  creator: {
    id: 1,
    username: 'testcreator',
    email: 'creator@example.com',
    wallet_address: '0x123456789',
    wallet_verified: true,
    is_active: true,
    is_verified: true,
    is_admin: false,
    total_bids: 0,
    total_wins: 0,
    total_spent: 0,
    reputation_score: 100,
    created_at: '2024-01-01T08:00:00Z',
    updated_at: '2024-01-01T08:00:00Z',
  },
};

describe('AuctionCard', () => {
  const mockOnBid = jest.fn();
  const mockOnView = jest.fn();

  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders auction information correctly', () => {
    render(
      <AuctionCard
        auction={mockAuction}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    expect(screen.getByText('Test NFT Auction')).toBeInTheDocument();
    expect(screen.getByText('A beautiful test NFT')).toBeInTheDocument();
    expect(screen.getByText('By testcreator')).toBeInTheDocument();
    expect(screen.getByText('$1.5000')).toBeInTheDocument(); // Current bid
    expect(screen.getByText('3')).toBeInTheDocument(); // Bid count
  });

  it('displays correct status badge', () => {
    render(
      <AuctionCard
        auction={mockAuction}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    expect(screen.getByText('ACTIVE')).toBeInTheDocument();
  });

  it('shows countdown for active auctions', () => {
    render(
      <AuctionCard
        auction={mockAuction}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    expect(screen.getByText('2h')).toBeInTheDocument();
    expect(screen.getByText('30m')).toBeInTheDocument();
    expect(screen.getByText('45s')).toBeInTheDocument();
  });

  it('displays buy now price when available', () => {
    render(
      <AuctionCard
        auction={mockAuction}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    expect(screen.getByText('Buy Now')).toBeInTheDocument();
    expect(screen.getByText('$5.0000')).toBeInTheDocument();
  });

  it('calls onView when view button is clicked', () => {
    render(
      <AuctionCard
        auction={mockAuction}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    const viewButton = screen.getByText('View Details');
    fireEvent.click(viewButton);

    expect(mockOnView).toHaveBeenCalledWith(1);
  });

  it('calls onBid when bid button is clicked', () => {
    render(
      <AuctionCard
        auction={mockAuction}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    const bidButton = screen.getByText('Place Bid');
    fireEvent.click(bidButton);

    expect(mockOnBid).toHaveBeenCalledWith(1);
  });

  it('calls onBid with buyNow=true when buy now button is clicked', () => {
    render(
      <AuctionCard
        auction={mockAuction}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    const buyNowButton = screen.getByText('Buy Now');
    fireEvent.click(buyNowButton);

    expect(mockOnBid).toHaveBeenCalledWith(1, true);
  });

  it('does not show bid button for ended auctions', () => {
    const endedAuction = {
      ...mockAuction,
      status: 'ended' as const,
    };

    render(
      <AuctionCard
        auction={endedAuction}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    expect(screen.queryByText('Place Bid')).not.toBeInTheDocument();
    expect(screen.queryByText('Buy Now')).not.toBeInTheDocument();
  });

  it('shows scheduled status for scheduled auctions', () => {
    const scheduledAuction = {
      ...mockAuction,
      status: 'scheduled' as const,
    };

    render(
      <AuctionCard
        auction={scheduledAuction}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    expect(screen.getByText('SCHEDULED')).toBeInTheDocument();
    expect(screen.getByText('Starts 2 hours ago')).toBeInTheDocument();
  });

  it('handles auction without description', () => {
    const auctionWithoutDescription = {
      ...mockAuction,
      description: undefined,
    };

    render(
      <AuctionCard
        auction={auctionWithoutDescription}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    expect(screen.getByText('Test NFT Auction')).toBeInTheDocument();
    expect(screen.queryByText('A beautiful test NFT')).not.toBeInTheDocument();
  });

  it('handles auction without NFT image', () => {
    const auctionWithoutImage = {
      ...mockAuction,
      nft: {
        ...mockAuction.nft!,
        image_url: undefined,
      },
    };

    render(
      <AuctionCard
        auction={auctionWithoutImage}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    expect(screen.getByText('No Image')).toBeInTheDocument();
  });

  it('formats prices correctly', () => {
    const auctionWithDecimals = {
      ...mockAuction,
      starting_price: 1.1234,
      highest_bid_amount: 2.5678,
      buy_now_price: 10.9999,
    };

    render(
      <AuctionCard
        auction={auctionWithDecimals}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    expect(screen.getByText('$2.5678')).toBeInTheDocument(); // Current bid
    expect(screen.getByText('$10.9999')).toBeInTheDocument(); // Buy now price
  });

  it('shows correct bid count', () => {
    const auctionWithManyBids = {
      ...mockAuction,
      total_bids: 15,
    };

    render(
      <AuctionCard
        auction={auctionWithManyBids}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    expect(screen.getByText('15')).toBeInTheDocument();
  });

  it('does not show buy now section when price is not set', () => {
    const auctionWithoutBuyNow = {
      ...mockAuction,
      buy_now_price: undefined,
    };

    render(
      <AuctionCard
        auction={auctionWithoutBuyNow}
        onBid={mockOnBid}
        onView={mockOnView}
      />
    );

    expect(screen.queryByText('Buy Now')).not.toBeInTheDocument();
    expect(screen.queryByText('Buy Now')).not.toBeInTheDocument();
  });
});
