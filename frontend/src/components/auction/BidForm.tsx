/**
 * BidForm Component
 * Form for placing bids on auctions
 */

import React, { useState } from 'react';
import { Auction } from '../../types/auction';
import { CurrencyDollarIcon, ClockIcon } from '@heroicons/react/24/outline';

interface BidFormProps {
  auction: Auction;
  onSubmit: (amount: number, maxBid?: number) => Promise<void>;
  isSubmitting?: boolean;
}

const BidForm: React.FC<BidFormProps> = ({ auction, onSubmit, isSubmitting = false }) => {
  const [bidAmount, setBidAmount] = useState('');
  const [maxBidAmount, setMaxBidAmount] = useState('');
  const [bidType, setBidType] = useState<'manual' | 'auto'>('manual');
  const [errors, setErrors] = useState<{ [key: string]: string }>({});

  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'ETH',
      minimumFractionDigits: 4,
    }).format(price);
  };

  const calculateMinimumBid = () => {
    const currentBid = auction.highest_bid_amount || auction.starting_price;
    return currentBid + auction.minimum_bid_increment;
  };

  const validateForm = () => {
    const newErrors: { [key: string]: string } = {};
    const minBid = calculateMinimumBid();
    const bid = parseFloat(bidAmount);

    if (!bidAmount || isNaN(bid)) {
      newErrors.bidAmount = 'Please enter a valid bid amount';
    } else if (bid < minBid) {
      newErrors.bidAmount = `Bid must be at least ${formatPrice(minBid)}`;
    }

    if (bidType === 'auto') {
      const maxBid = parseFloat(maxBidAmount);
      if (!maxBidAmount || isNaN(maxBid)) {
        newErrors.maxBidAmount = 'Please enter a valid max bid amount';
      } else if (maxBid < bid) {
        newErrors.maxBidAmount = 'Max bid must be at least the current bid amount';
      }
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    try {
      const amount = parseFloat(bidAmount);
      const maxBid = bidType === 'auto' && maxBidAmount ? parseFloat(maxBidAmount) : undefined;
      
      await onSubmit(amount, maxBid);
      
      // Reset form on success
      setBidAmount('');
      setMaxBidAmount('');
      setBidType('manual');
      setErrors({});
    } catch (error) {
      console.error('Bid submission failed:', error);
    }
  };

  const handleQuickBid = (multiplier: number) => {
    const currentBid = auction.highest_bid_amount || auction.starting_price;
    const newBid = currentBid * multiplier;
    setBidAmount(newBid.toString());
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Bid Type Selection */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-3">
          Bid Type
        </label>
        <div className="grid grid-cols-2 gap-4">
          <button
            type="button"
            onClick={() => setBidType('manual')}
            className={`p-4 border-2 rounded-lg text-left transition-colors ${
              bidType === 'manual'
                ? 'border-blue-500 bg-blue-50'
                : 'border-gray-200 hover:border-gray-300'
            }`}
          >
            <div className="font-medium text-gray-900">Manual Bid</div>
            <div className="text-sm text-gray-500">Place a single bid</div>
          </button>
          
          <button
            type="button"
            onClick={() => setBidType('auto')}
            className={`p-4 border-2 rounded-lg text-left transition-colors ${
              bidType === 'auto'
                ? 'border-blue-500 bg-blue-50'
                : 'border-gray-200 hover:border-gray-300'
            }`}
          >
            <div className="font-medium text-gray-900">Auto Bid</div>
            <div className="text-sm text-gray-500">Set maximum bid amount</div>
          </button>
        </div>
      </div>

      {/* Current Bid Info */}
      <div className="bg-gray-50 rounded-lg p-4">
        <div className="flex items-center justify-between">
          <div>
            <div className="text-sm text-gray-500">Current Highest Bid</div>
            <div className="text-xl font-semibold text-gray-900">
              {formatPrice(auction.highest_bid_amount || auction.starting_price)}
            </div>
          </div>
          <div className="text-right">
            <div className="text-sm text-gray-500">Minimum Bid</div>
            <div className="text-lg font-medium text-blue-600">
              {formatPrice(calculateMinimumBid())}
            </div>
          </div>
        </div>
        
        {auction.total_bids > 0 && (
          <div className="mt-3 pt-3 border-t border-gray-200">
            <div className="flex items-center text-sm text-gray-500">
              <ClockIcon className="w-4 h-4 mr-1" />
              <span>{auction.total_bids} bids placed</span>
            </div>
          </div>
        )}
      </div>

      {/* Quick Bid Buttons */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Quick Bid
        </label>
        <div className="grid grid-cols-3 gap-2">
          {[1.1, 1.2, 1.5].map((multiplier) => (
            <button
              key={multiplier}
              type="button"
              onClick={() => handleQuickBid(multiplier)}
              className="px-3 py-2 text-sm bg-gray-100 hover:bg-gray-200 rounded-md transition-colors"
            >
              +{(multiplier - 1) * 100}%
            </button>
          ))}
        </div>
      </div>

      {/* Bid Amount Input */}
      <div>
        <label htmlFor="bidAmount" className="block text-sm font-medium text-gray-700 mb-2">
          Your Bid Amount (ETH)
        </label>
        <div className="relative">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <CurrencyDollarIcon className="h-5 w-5 text-gray-400" />
          </div>
          <input
            type="number"
            id="bidAmount"
            step="0.0001"
            min={calculateMinimumBid()}
            value={bidAmount}
            onChange={(e) => setBidAmount(e.target.value)}
            className={`block w-full pl-10 pr-3 py-2 border rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-blue-500 focus:border-blue-500 ${
              errors.bidAmount ? 'border-red-300' : 'border-gray-300'
            }`}
            placeholder="0.0000"
          />
        </div>
        {errors.bidAmount && (
          <p className="mt-1 text-sm text-red-600">{errors.bidAmount}</p>
        )}
      </div>

      {/* Max Bid Amount (for auto bidding) */}
      {bidType === 'auto' && (
        <div>
          <label htmlFor="maxBidAmount" className="block text-sm font-medium text-gray-700 mb-2">
            Maximum Bid Amount (ETH)
          </label>
          <div className="relative">
            <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <CurrencyDollarIcon className="h-5 w-5 text-gray-400" />
            </div>
            <input
              type="number"
              id="maxBidAmount"
              step="0.0001"
              min={bidAmount || calculateMinimumBid()}
              value={maxBidAmount}
              onChange={(e) => setMaxBidAmount(e.target.value)}
              className={`block w-full pl-10 pr-3 py-2 border rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-blue-500 focus:border-blue-500 ${
                errors.maxBidAmount ? 'border-red-300' : 'border-gray-300'
              }`}
              placeholder="0.0000"
            />
          </div>
          {errors.maxBidAmount && (
            <p className="mt-1 text-sm text-red-600">{errors.maxBidAmount}</p>
          )}
          <p className="mt-1 text-sm text-gray-500">
            Your bid will automatically increase to outbid competitors up to this maximum amount.
          </p>
        </div>
      )}

      {/* Auto-Extension Notice */}
      {auction.auto_extend_on_late_bid && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <div className="flex">
            <div className="flex-shrink-0">
              <ClockIcon className="h-5 w-5 text-blue-400" />
            </div>
            <div className="ml-3">
              <h3 className="text-sm font-medium text-blue-800">
                Auto-Extension Enabled
              </h3>
              <div className="mt-1 text-sm text-blue-700">
                <p>
                  This auction will automatically extend by {auction.extension_time / 60} minutes 
                  if a bid is placed within the last {auction.extension_threshold} seconds.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Submit Button */}
      <button
        type="submit"
        disabled={isSubmitting}
        className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold py-3 px-4 rounded-lg transition-colors duration-200"
      >
        {isSubmitting ? 'Placing Bid...' : 'Place Bid'}
      </button>

      {/* Terms Notice */}
      <div className="text-xs text-gray-500 text-center">
        By placing a bid, you agree to our terms of service. If you are outbid, 
        your funds will be automatically refunded.
      </div>
    </form>
  );
};

export default BidForm;
