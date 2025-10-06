/**
 * AuctionCard Component
 * Displays auction information in a card format
 */

import React from 'react';
import { Auction } from '../../types/auction';
import { formatDistanceToNow } from 'date-fns';
import { ClockIcon, UserIcon, CurrencyDollarIcon } from '@heroicons/react/24/outline';
import { motion } from 'framer-motion';
import Countdown from 'react-countdown';

interface AuctionCardProps {
  auction: Auction;
  onBid?: (auctionId: number) => void;
  onView?: (auctionId: number) => void;
}

const AuctionCard: React.FC<AuctionCardProps> = ({ auction, onBid, onView }) => {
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
      return <span className="text-red-600 font-semibold">Ended</span>;
    }

    return (
      <div className="flex space-x-1 text-sm">
        {days > 0 && <span className="bg-gray-200 px-2 py-1 rounded">{days}d</span>}
        <span className="bg-gray-200 px-2 py-1 rounded">{hours}h</span>
        <span className="bg-gray-200 px-2 py-1 rounded">{minutes}m</span>
        <span className="bg-gray-200 px-2 py-1 rounded">{seconds}s</span>
      </div>
    );
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-300 overflow-hidden"
    >
      {/* NFT Image */}
      <div className="aspect-square bg-gray-200 relative overflow-hidden">
        {auction.nft?.image_url ? (
          <img
            src={auction.nft.image_url}
            alt={auction.title}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-gray-400">
            <span>No Image</span>
          </div>
        )}
        
        {/* Status Badge */}
        <div className="absolute top-2 right-2">
          <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(auction.status)}`}>
            {auction.status.toUpperCase()}
          </span>
        </div>
      </div>

      {/* Auction Info */}
      <div className="p-4">
        <h3 className="text-lg font-semibold text-gray-900 mb-2 line-clamp-2">
          {auction.title}
        </h3>
        
        {auction.description && (
          <p className="text-gray-600 text-sm mb-3 line-clamp-2">
            {auction.description}
          </p>
        )}

        {/* Creator Info */}
        <div className="flex items-center text-sm text-gray-500 mb-3">
          <UserIcon className="w-4 h-4 mr-1" />
          <span>By {auction.creator?.username || 'Unknown'}</span>
        </div>

        {/* Current Bid */}
        <div className="flex items-center justify-between mb-3">
          <div>
            <p className="text-sm text-gray-500">Current Bid</p>
            <p className="text-xl font-bold text-gray-900">
              {formatPrice(auction.highest_bid_amount || auction.starting_price)}
            </p>
          </div>
          
          {auction.total_bids > 0 && (
            <div className="text-right">
              <p className="text-sm text-gray-500">Bids</p>
              <p className="text-lg font-semibold text-blue-600">
                {auction.total_bids}
              </p>
            </div>
          )}
        </div>

        {/* Time Remaining */}
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center text-sm text-gray-500">
            <ClockIcon className="w-4 h-4 mr-1" />
            <span>Time Left</span>
          </div>
          
          {auction.status === 'active' && (
            <Countdown
              date={new Date(auction.end_time)}
              renderer={countdownRenderer}
            />
          )}
          
          {auction.status === 'scheduled' && (
            <span className="text-sm text-blue-600">
              Starts {formatDistanceToNow(new Date(auction.start_time), { addSuffix: true })}
            </span>
          )}
          
          {auction.status === 'ended' && (
            <span className="text-sm text-gray-500">Ended</span>
          )}
        </div>

        {/* Buy Now Price */}
        {auction.buy_now_price && (
          <div className="mb-4 p-2 bg-yellow-50 border border-yellow-200 rounded">
            <div className="flex items-center justify-between">
              <span className="text-sm text-yellow-800">Buy Now</span>
              <span className="font-semibold text-yellow-900">
                {formatPrice(auction.buy_now_price)}
              </span>
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex space-x-2">
          {onView && (
            <button
              onClick={() => onView(auction.id)}
              className="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-700 px-4 py-2 rounded-md text-sm font-medium transition-colors duration-200"
            >
              View Details
            </button>
          )}
          
          {auction.status === 'active' && onBid && (
            <button
              onClick={() => onBid(auction.id)}
              className="flex-1 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors duration-200"
            >
              Place Bid
            </button>
          )}
          
          {auction.status === 'active' && auction.buy_now_price && onBid && (
            <button
              onClick={() => onBid(auction.id, true)}
              className="flex-1 bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors duration-200"
            >
              Buy Now
            </button>
          )}
        </div>
      </div>
    </motion.div>
  );
};

export default AuctionCard;
