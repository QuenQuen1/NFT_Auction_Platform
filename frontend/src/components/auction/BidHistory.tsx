/**
 * BidHistory Component
 * Displays the history of bids for an auction
 */

import React from 'react';
import { AuctionBid } from '../../types/auction';
import { formatDistanceToNow } from 'date-fns';
import { UserIcon, CurrencyDollarIcon } from '@heroicons/react/24/outline';
import { motion } from 'framer-motion';

interface BidHistoryProps {
  bids: AuctionBid[];
}

const BidHistory: React.FC<BidHistoryProps> = ({ bids }) => {
  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'ETH',
      minimumFractionDigits: 4,
    }).format(price);
  };

  const getBidStatusColor = (status: string) => {
    switch (status) {
      case 'winning':
        return 'bg-green-100 text-green-800';
      case 'outbid':
        return 'bg-red-100 text-red-800';
      case 'refunded':
        return 'bg-gray-100 text-gray-800';
      case 'cancelled':
        return 'bg-yellow-100 text-yellow-800';
      default:
        return 'bg-blue-100 text-blue-800';
    }
  };

  const getBidTypeIcon = (type: string) => {
    switch (type) {
      case 'auto':
        return '🤖';
      case 'snipe':
        return '⚡';
      default:
        return '👤';
    }
  };

  if (bids.length === 0) {
    return (
      <div className="text-center py-12">
        <CurrencyDollarIcon className="mx-auto h-12 w-12 text-gray-400" />
        <h3 className="mt-2 text-sm font-medium text-gray-900">No bids yet</h3>
        <p className="mt-1 text-sm text-gray-500">
          Be the first to place a bid on this auction.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="text-sm text-gray-500 mb-4">
        Showing {bids.length} bid{bids.length !== 1 ? 's' : ''}
      </div>

      <div className="space-y-3">
        {bids.map((bid, index) => (
          <motion.div
            key={bid.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: index * 0.05 }}
            className={`p-4 rounded-lg border ${
              bid.is_winning 
                ? 'border-green-200 bg-green-50' 
                : 'border-gray-200 bg-white'
            }`}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                {/* Bidder Avatar */}
                <div className="flex-shrink-0">
                  {bid.bidder?.avatar_url ? (
                    <img
                      src={bid.bidder.avatar_url}
                      alt={bid.bidder.username}
                      className="w-10 h-10 rounded-full"
                    />
                  ) : (
                    <div className="w-10 h-10 bg-gray-300 rounded-full flex items-center justify-center">
                      <UserIcon className="w-5 h-5 text-gray-600" />
                    </div>
                  )}
                </div>

                {/* Bidder Info */}
                <div className="min-w-0 flex-1">
                  <div className="flex items-center space-x-2">
                    <p className="text-sm font-medium text-gray-900 truncate">
                      {bid.bidder?.username || 'Anonymous'}
                    </p>
                    <span className="text-lg" title={`${bid.bid_type} bid`}>
                      {getBidTypeIcon(bid.bid_type)}
                    </span>
                    {bid.bidder?.is_verified && (
                      <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 text-blue-800">
                        Verified
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-gray-500">
                    {formatDistanceToNow(new Date(bid.created_at), { addSuffix: true })}
                  </p>
                </div>
              </div>

              {/* Bid Amount and Status */}
              <div className="text-right">
                <div className="flex items-center space-x-2">
                  <p className="text-lg font-semibold text-gray-900">
                    {formatPrice(bid.amount)}
                  </p>
                  {bid.is_winning && (
                    <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                      Winning
                    </span>
                  )}
                </div>
                
                <div className="flex items-center justify-end space-x-2 mt-1">
                  <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${getBidStatusColor(bid.status)}`}>
                    {bid.status.charAt(0).toUpperCase() + bid.status.slice(1)}
                  </span>
                  
                  {bid.max_bid_amount && bid.max_bid_amount > bid.amount && (
                    <span className="text-xs text-gray-500">
                      (Max: {formatPrice(bid.max_bid_amount)})
                    </span>
                  )}
                </div>

                {bid.transaction_hash && (
                  <div className="mt-1">
                    <a
                      href={`https://etherscan.io/tx/${bid.transaction_hash}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-xs text-blue-600 hover:text-blue-800 underline"
                    >
                      View Transaction
                    </a>
                  </div>
                )}
              </div>
            </div>

            {/* Additional Info for Auto Bids */}
            {bid.bid_type === 'auto' && bid.max_bid_amount && (
              <div className="mt-3 pt-3 border-t border-gray-200">
                <div className="text-xs text-gray-500">
                  <span className="font-medium">Auto-bid:</span> This bid will automatically increase 
                  to outbid competitors up to a maximum of {formatPrice(bid.max_bid_amount)}.
                </div>
              </div>
            )}

            {/* Refund Info */}
            {bid.status === 'refunded' && bid.refund_transaction_hash && (
              <div className="mt-3 pt-3 border-t border-gray-200">
                <div className="text-xs text-gray-500">
                  <span className="font-medium">Refunded:</span> 
                  <a
                    href={`https://etherscan.io/tx/${bid.refund_transaction_hash}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="ml-1 text-blue-600 hover:text-blue-800 underline"
                  >
                    View Refund Transaction
                  </a>
                </div>
              </div>
            )}
          </motion.div>
        ))}
      </div>

      {/* Summary */}
      <div className="mt-6 pt-4 border-t border-gray-200">
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <span className="text-gray-500">Total Bids:</span>
            <span className="ml-2 font-medium text-gray-900">{bids.length}</span>
          </div>
          <div>
            <span className="text-gray-500">Unique Bidders:</span>
            <span className="ml-2 font-medium text-gray-900">
              {new Set(bids.map(bid => bid.bidder_id)).size}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default BidHistory;
