/**
 * Type definitions for auction-related data
 */

export interface Auction {
  id: number;
  title: string;
  description?: string;
  creator_id: number;
  nft_id: number;
  starting_price: number;
  reserve_price?: number;
  buy_now_price?: number;
  minimum_bid_increment: number;
  start_time: string;
  end_time: string;
  extension_time: number;
  status: 'scheduled' | 'active' | 'ended' | 'cancelled' | 'completed';
  auction_type: 'english' | 'dutch' | 'sealed_bid';
  total_bids: number;
  highest_bid_amount?: number;
  winner_id?: number;
  auto_extend_on_late_bid: boolean;
  extension_threshold: number;
  created_at: string;
  updated_at: string;
  
  // Related objects
  nft?: NFT;
  creator?: User;
  winner?: User;
}

export interface AuctionBid {
  id: number;
  auction_id: number;
  bidder_id: number;
  amount: number;
  status: 'active' | 'outbid' | 'winning' | 'refunded' | 'cancelled';
  is_winning: boolean;
  is_outbid: boolean;
  transaction_hash?: string;
  refund_transaction_hash?: string;
  bid_type: 'manual' | 'auto' | 'snipe';
  max_bid_amount?: number;
  created_at: string;
  updated_at: string;
  
  // Related objects
  bidder?: User;
}

export interface AuctionCreate {
  title: string;
  description?: string;
  nft_id: number;
  starting_price: number;
  reserve_price?: number;
  buy_now_price?: number;
  minimum_bid_increment: number;
  start_time: string;
  end_time: string;
  extension_time?: number;
  auction_type?: 'english' | 'dutch' | 'sealed_bid';
  auto_extend_on_late_bid?: boolean;
  extension_threshold?: number;
}

export interface AuctionUpdate {
  title?: string;
  description?: string;
  reserve_price?: number;
  buy_now_price?: number;
  minimum_bid_increment?: number;
  end_time?: string;
  extension_time?: number;
  auto_extend_on_late_bid?: boolean;
  extension_threshold?: number;
}

export interface AuctionSettings {
  id: number;
  auction_id: number;
  auto_extend_enabled: boolean;
  extension_duration: number;
  extension_threshold: number;
  minimum_bid_increment: number;
  maximum_bid_increment?: number;
  proxy_bidding_enabled: boolean;
  auto_refund_enabled: boolean;
  refund_delay: number;
  email_notifications: boolean;
  push_notifications: boolean;
  created_at: string;
  updated_at: string;
}

export interface NFT {
  id: number;
  token_id: string;
  name: string;
  description?: string;
  collection_id: number;
  owner_id: number;
  creator_id: number;
  contract_address: string;
  token_uri?: string;
  status: 'minted' | 'listed' | 'auctioned' | 'sold' | 'transferred';
  image_url?: string;
  animation_url?: string;
  attributes?: Array<{
    trait_type: string;
    value: string | number;
  }>;
  created_at: string;
  updated_at: string;
  
  // Related objects
  collection?: NFTCollection;
  owner?: User;
  creator?: User;
}

export interface NFTCollection {
  id: number;
  name: string;
  symbol: string;
  description?: string;
  contract_address: string;
  token_standard: string;
  image_url?: string;
  banner_url?: string;
  website_url?: string;
  twitter_url?: string;
  discord_url?: string;
  creator_id: number;
  total_supply?: number;
  total_minted: number;
  floor_price?: string;
  created_at: string;
  updated_at: string;
  
  // Related objects
  creator?: User;
}

export interface User {
  id: number;
  username: string;
  email: string;
  full_name?: string;
  wallet_address?: string;
  wallet_verified: boolean;
  avatar_url?: string;
  bio?: string;
  is_active: boolean;
  is_verified: boolean;
  is_admin: boolean;
  total_bids: number;
  total_wins: number;
  total_spent: number;
  reputation_score: number;
  email_verified_at?: string;
  created_at: string;
  updated_at: string;
}

export interface Transaction {
  id: number;
  user_id: number;
  auction_id?: number;
  bid_id?: number;
  transaction_type: 'bid' | 'refund' | 'purchase' | 'transfer' | 'withdrawal';
  amount: number;
  currency: 'eth' | 'usdc' | 'usdt' | 'weth';
  transaction_hash?: string;
  block_number?: number;
  gas_used?: number;
  gas_price?: number;
  status: 'pending' | 'confirmed' | 'failed' | 'cancelled';
  description?: string;
  metadata?: string;
  confirmed_at?: string;
  failed_at?: string;
  created_at: string;
  updated_at: string;
}

export interface Notification {
  id: number;
  user_id: number;
  notification_type: 'bid_placed' | 'bid_outbid' | 'auction_ending' | 'auction_extended' | 'auction_won' | 'auction_lost' | 'refund_received' | 'nft_transferred';
  title: string;
  message: string;
  auction_id?: number;
  bid_id?: number;
  nft_id?: number;
  is_read: boolean;
  is_sent: boolean;
  email_sent: boolean;
  push_sent: boolean;
  sms_sent: boolean;
  read_at?: string;
  sent_at?: string;
  metadata?: any;
  created_at: string;
  updated_at: string;
}
