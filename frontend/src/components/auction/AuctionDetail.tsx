/**
 * AuctionDetail Component
 * Detailed view of an auction with bidding functionality
 */

import React, { useState, useEffect } from 'react';
import { Auction, AuctionBid } from '../../types/auction';
import { formatDistanceToNow } from 'date-fns';
import { 
  ClockIcon, 
  UserIcon, 
  CurrencyDollarIcon,
  EyeIcon,
  HeartIcon,
  ShareIcon
} from '@heroicons/react/24/outline';
import { HeartIcon as HeartSolidIcon } from '@heroicons/react/24/solid';
import Countdown from 'react-countdown';
import BidForm from './BidForm';
import BidHistory from './BidHistory';
import { motion } from 'framer-motion';

interface AuctionDetailProps {
  auction: Auction;
  bids: AuctionBid[];
  onBid: (amount: number, maxBid?: number) => Promise<void>;
  onBuyNow?: () => Promise<void>;
  onWatch?: (auctionId: number) => void;
  isWatching?: boolean;
}

const AuctionDetail: React.FC<AuctionDetailProps> = ({
  auction,
  bids,
  onBid,
  onBuyNow,
  onWatch,
  isWatching = false
}) => {
  const [activeTab, setActiveTab] = useState<'details' | 'history' | 'bids'>('details');
  const [isBidding, setIsBidding] = useState(false);

  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'ETH',
      minimumFractionDigits: 4,
    }).format(price);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-800';
      case 'ended':
        return 'bg-gray-100 text-gray-800';
      case 'scheduled':
        return 'bg-blue-100 text-blue-800';
      case 'cancelled':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const countdownRenderer = ({ days, hours, minutes, seconds, completed }: any) => {
    if (completed) {
      return <span className="text-red-600 font-bold text-xl">Auction Ended</span>;
    }

    return (
      <div className="text-center">
        <div className="flex justify-center space-x-4 mb-2">
          {days > 0 && (
            <div className="bg-gray-100 px-4 py-2 rounded-lg">
              <div className="text-2xl font-bold text-gray-900">{days}</div>
              <div className="text-sm text-gray-500">Days</div>
            </div>
          )}
          <div className="bg-gray-100 px-4 py-2 rounded-lg">
            <div className="text-2xl font-bold text-gray-900">{hours}</div>
            <div className="text-sm text-gray-500">Hours</div>
          </div>
          <div className="bg-gray-100 px-4 py-2 rounded-lg">
            <div className="text-2xl font-bold text-gray-900">{minutes}</div>
            <div className="text-sm text-gray-500">Minutes</div>
          </div>
          <div className="bg-gray-100 px-4 py-2 rounded-lg">
            <div className="text-2xl font-bold text-gray-900">{seconds}</div>
            <div className="text-sm text-gray-500">Seconds</div>
          </div>
        </div>
        <p className="text-sm text-gray-600">Time Remaining</p>
      </div>
    );
  };

  const handleBidSubmit = async (amount: number, maxBid?: number) => {
    setIsBidding(true);
    try {
      await onBid(amount, maxBid);
    } finally {
      setIsBidding(false);
    }
  };

  const handleBuyNow = async () => {
    if (onBuyNow) {
      await onBuyNow();
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Left Column - NFT Image and Details */}
        <div className="space-y-6">
          {/* NFT Image */}
          <div className="aspect-square bg-gray-200 rounded-lg overflow-hidden">
            {auction.nft?.image_url ? (
              <img
                src={auction.nft.image_url}
                alt={auction.title}
                className="w-full h-full object-cover"
              />
            ) : (
              <div className="w-full h-full flex items-center justify-center text-gray-400">
                <span className="text-2xl">No Image Available</span>
              </div>
            )}
          </div>

          {/* NFT Details */}
          <div className="bg-white rounded-lg p-6 shadow-sm border">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">NFT Details</h2>
            
            {auction.nft?.attributes && (
              <div className="grid grid-cols-2 gap-4">
                {auction.nft.attributes.map((attr: any, index: number) => (
                  <div key={index} className="border-b pb-2">
                    <div className="text-sm text-gray-500">{attr.trait_type}</div>
                    <div className="font-medium text-gray-900">{attr.value}</div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Creator Info */}
          <div className="bg-white rounded-lg p-6 shadow-sm border">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Creator</h3>
            <div className="flex items-center space-x-4">
              {auction.creator?.avatar_url ? (
                <img
                  src={auction.creator.avatar_url}
                  alt={auction.creator.username}
                  className="w-12 h-12 rounded-full"
                />
              ) : (
                <div className="w-12 h-12 bg-gray-300 rounded-full flex items-center justify-center">
                  <UserIcon className="w-6 h-6 text-gray-600" />
                </div>
              )}
              <div>
                <div className="font-medium text-gray-900">{auction.creator?.username}</div>
                <div className="text-sm text-gray-500">Reputation: {auction.creator?.reputation_score || 100}</div>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column - Auction Info and Bidding */}
        <div className="space-y-6">
          {/* Auction Header */}
          <div>
            <div className="flex items-center justify-between mb-4">
              <span className={`px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(auction.status)}`}>
                {auction.status.toUpperCase()}
              </span>
              
              <div className="flex space-x-2">
                <button
                  onClick={() => onWatch?.(auction.id)}
                  className="p-2 text-gray-400 hover:text-red-500 transition-colors"
                >
                  {isWatching ? (
                    <HeartSolidIcon className="w-6 h-6 text-red-500" />
                  ) : (
                    <HeartIcon className="w-6 h-6" />
                  )}
                </button>
                <button className="p-2 text-gray-400 hover:text-gray-600 transition-colors">
                  <ShareIcon className="w-6 h-6" />
                </button>
              </div>
            </div>

            <h1 className="text-3xl font-bold text-gray-900 mb-2">{auction.title}</h1>
            
            {auction.description && (
              <p className="text-gray-600 mb-6">{auction.description}</p>
            )}
          </div>

          {/* Time Remaining */}
          <div className="bg-white rounded-lg p-6 shadow-sm border">
            {auction.status === 'active' ? (
              <Countdown
                date={new Date(auction.end_time)}
                renderer={countdownRenderer}
              />
            ) : auction.status === 'scheduled' ? (
              <div className="text-center">
                <div className="text-lg font-semibold text-blue-600 mb-2">Auction Scheduled</div>
                <div className="text-gray-600">
                  Starts {formatDistanceToNow(new Date(auction.start_time), { addSuffix: true })}
                </div>
              </div>
            ) : (
              <div className="text-center">
                <div className="text-lg font-semibold text-gray-600">Auction Ended</div>
                {auction.winner && (
                  <div className="text-sm text-gray-500 mt-2">
                    Won by {auction.winner.username}
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Current Bid */}
          <div className="bg-white rounded-lg p-6 shadow-sm border">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Current Bid</h3>
              <div className="flex items-center text-sm text-gray-500">
                <EyeIcon className="w-4 h-4 mr-1" />
                <span>{auction.total_bids} bids</span>
              </div>
            </div>

            <div className="text-3xl font-bold text-gray-900 mb-2">
              {formatPrice(auction.highest_bid_amount || auction.starting_price)}
            </div>

            {auction.minimum_bid_increment > 0 && (
              <div className="text-sm text-gray-500">
                Minimum bid increment: {formatPrice(auction.minimum_bid_increment)}
              </div>
            )}

            {auction.reserve_price && (
              <div className="text-sm text-gray-500 mt-2">
                Reserve price: {formatPrice(auction.reserve_price)}
                {auction.highest_bid_amount && auction.highest_bid_amount >= auction.reserve_price && (
                  <span className="text-green-600 ml-2">✓ Reserve met</span>
                )}
              </div>
            )}
          </div>

          {/* Buy Now */}
          {auction.buy_now_price && auction.status === 'active' && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
              <div className="flex items-center justify-between">
                <div>
                  <div className="text-lg font-semibold text-yellow-900">Buy Now Price</div>
                  <div className="text-2xl font-bold text-yellow-900">
                    {formatPrice(auction.buy_now_price)}
                  </div>
                </div>
                <button
                  onClick={handleBuyNow}
                  disabled={isBidding}
                  className="bg-yellow-600 hover:bg-yellow-700 disabled:bg-yellow-400 text-white px-6 py-3 rounded-lg font-semibold transition-colors duration-200"
                >
                  Buy Now
                </button>
              </div>
            </div>
          )}

          {/* Bidding Section */}
          {auction.status === 'active' && (
            <div className="bg-white rounded-lg p-6 shadow-sm border">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Place a Bid</h3>
              <BidForm
                auction={auction}
                onSubmit={handleBidSubmit}
                isSubmitting={isBidding}
              />
            </div>
          )}

          {/* Tabs */}
          <div className="bg-white rounded-lg shadow-sm border">
            <div className="border-b border-gray-200">
              <nav className="-mb-px flex space-x-8 px-6">
                {[
                  { key: 'details', label: 'Details' },
                  { key: 'history', label: 'Bid History' },
                  { key: 'bids', label: 'Active Bids' }
                ].map((tab) => (
                  <button
                    key={tab.key}
                    onClick={() => setActiveTab(tab.key as any)}
                    className={`py-4 px-1 border-b-2 font-medium text-sm ${
                      activeTab === tab.key
                        ? 'border-blue-500 text-blue-600'
                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                    }`}
                  >
                    {tab.label}
                  </button>
                ))}
              </nav>
            </div>

            <div className="p-6">
              {activeTab === 'details' && (
                <div className="space-y-4">
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Auction Type</h4>
                    <p className="text-gray-600 capitalize">{auction.auction_type} Auction</p>
                  </div>
                  
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Auto-Extension</h4>
                    <p className="text-gray-600">
                      {auction.auto_extend_on_late_bid 
                        ? `Auction extends by ${auction.extension_time / 60} minutes when bids are placed within the last ${auction.extension_threshold} seconds`
                        : 'Auto-extension is disabled'
                      }
                    </p>
                  </div>

                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Created</h4>
                    <p className="text-gray-600">
                      {formatDistanceToNow(new Date(auction.created_at), { addSuffix: true })}
                    </p>
                  </div>
                </div>
              )}

              {activeTab === 'history' && (
                <BidHistory bids={bids} />
              )}

              {activeTab === 'bids' && (
                <div className="text-center text-gray-500 py-8">
                  <p>Active bids information will be displayed here</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AuctionDetail;
