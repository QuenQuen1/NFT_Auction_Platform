/**
 * API service for NFT Auction Platform
 */

import axios, { AxiosInstance, AxiosResponse } from 'axios';
import { 
  Auction, 
  AuctionBid, 
  AuctionCreate, 
  AuctionUpdate, 
  User, 
  NFT, 
  Transaction, 
  Notification 
} from '../types/auction';

class ApiService {
  private api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add auth token to requests
    this.api.interceptors.request.use((config) => {
      const token = localStorage.getItem('access_token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    });

    // Handle token expiration
    this.api.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          localStorage.removeItem('access_token');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  // Auth endpoints
  async login(email: string, password: string) {
    const response = await this.api.post('/users/login', { email, password });
    const { access_token } = response.data;
    localStorage.setItem('access_token', access_token);
    return response.data;
  }

  async register(userData: {
    username: string;
    email: string;
    password: string;
    full_name?: string;
    wallet_address?: string;
  }) {
    return this.api.post('/users/register', userData);
  }

  async getCurrentUser(): Promise<User> {
    const response = await this.api.get('/users/me');
    return response.data;
  }

  // Auction endpoints
  async getAuctions(params?: {
    skip?: number;
    limit?: number;
    status?: string;
    auction_type?: string;
  }): Promise<Auction[]> {
    const response = await this.api.get('/auctions', { params });
    return response.data;
  }

  async getAuction(auctionId: number): Promise<Auction> {
    const response = await this.api.get(`/auctions/${auctionId}`);
    return response.data;
  }

  async createAuction(auctionData: AuctionCreate): Promise<Auction> {
    const response = await this.api.post('/auctions', auctionData);
    return response.data;
  }

  async updateAuction(auctionId: number, auctionData: AuctionUpdate): Promise<Auction> {
    const response = await this.api.put(`/auctions/${auctionId}`, auctionData);
    return response.data;
  }

  async cancelAuction(auctionId: number): Promise<void> {
    await this.api.delete(`/auctions/${auctionId}`);
  }

  // Bid endpoints
  async placeBid(auctionId: number, bidData: {
    amount: number;
    max_bid_amount?: number;
    bid_type?: string;
  }): Promise<AuctionBid> {
    const response = await this.api.post(`/auctions/${auctionId}/bids`, bidData);
    return response.data;
  }

  async getAuctionBids(auctionId: number, params?: {
    skip?: number;
    limit?: number;
  }): Promise<AuctionBid[]> {
    const response = await this.api.get(`/auctions/${auctionId}/bids`, { params });
    return response.data;
  }

  async getHighestBid(auctionId: number): Promise<AuctionBid> {
    const response = await this.api.get(`/auctions/${auctionId}/highest-bid`);
    return response.data;
  }

  async buyNow(auctionId: number): Promise<{ transaction_hash: string }> {
    const response = await this.api.post(`/auctions/${auctionId}/buy-now`);
    return response.data;
  }

  // NFT endpoints
  async getNFTs(params?: {
    skip?: number;
    limit?: number;
    collection_id?: number;
    owner_id?: number;
    creator_id?: number;
  }): Promise<NFT[]> {
    const response = await this.api.get('/nfts', { params });
    return response.data;
  }

  async getNFT(nftId: number): Promise<NFT> {
    const response = await this.api.get(`/nfts/${nftId}`);
    return response.data;
  }

  async createNFT(nftData: {
    token_id: string;
    name: string;
    description?: string;
    collection_id: number;
    contract_address: string;
    token_uri?: string;
    image_url?: string;
    animation_url?: string;
    attributes?: Array<{ trait_type: string; value: string | number }>;
  }): Promise<NFT> {
    const response = await this.api.post('/nfts', nftData);
    return response.data;
  }

  async transferNFT(nftId: number, toUserId: number): Promise<{ transaction_hash: string }> {
    const response = await this.api.post(`/nfts/${nftId}/transfer`, { to_user_id: toUserId });
    return response.data;
  }

  // Collection endpoints
  async getCollections(params?: {
    skip?: number;
    limit?: number;
    creator_id?: number;
  }): Promise<any[]> {
    const response = await this.api.get('/nfts/collections', { params });
    return response.data;
  }

  async getCollection(collectionId: number): Promise<any> {
    const response = await this.api.get(`/nfts/collections/${collectionId}`);
    return response.data;
  }

  async createCollection(collectionData: {
    name: string;
    symbol: string;
    description?: string;
    contract_address: string;
    token_standard?: string;
    image_url?: string;
    banner_url?: string;
    website_url?: string;
    twitter_url?: string;
    discord_url?: string;
  }): Promise<any> {
    const response = await this.api.post('/nfts/collections', collectionData);
    return response.data;
  }

  // Transaction endpoints
  async getUserTransactions(params?: {
    skip?: number;
    limit?: number;
    transaction_type?: string;
    status?: string;
  }): Promise<Transaction[]> {
    const response = await this.api.get('/transactions', { params });
    return response.data;
  }

  async getTransaction(transactionId: number): Promise<Transaction> {
    const response = await this.api.get(`/transactions/${transactionId}`);
    return response.data;
  }

  async retryTransaction(transactionId: number): Promise<{ new_transaction_hash: string }> {
    const response = await this.api.post(`/transactions/${transactionId}/retry`);
    return response.data;
  }

  // Notification endpoints
  async getNotifications(params?: {
    skip?: number;
    limit?: number;
    unread_only?: boolean;
    notification_type?: string;
  }): Promise<Notification[]> {
    const response = await this.api.get('/notifications', { params });
    return response.data;
  }

  async getUnreadCount(): Promise<{ unread_count: number }> {
    const response = await this.api.get('/notifications/unread-count');
    return response.data;
  }

  async markNotificationRead(notificationId: number): Promise<void> {
    await this.api.put(`/notifications/${notificationId}/read`);
  }

  async markAllNotificationsRead(): Promise<void> {
    await this.api.put('/notifications/read-all');
  }

  async deleteNotification(notificationId: number): Promise<void> {
    await this.api.delete(`/notifications/${notificationId}`);
  }

  async updateNotificationPreferences(preferences: {
    email_notifications?: boolean;
    push_notifications?: boolean;
    sms_notifications?: boolean;
  }): Promise<void> {
    await this.api.post('/notifications/preferences', preferences);
  }

  // User endpoints
  async getUser(userId: number): Promise<User> {
    const response = await this.api.get(`/users/${userId}`);
    return response.data;
  }

  async updateUser(userData: {
    full_name?: string;
    wallet_address?: string;
    avatar_url?: string;
    bio?: string;
    email_notifications?: boolean;
    push_notifications?: boolean;
  }): Promise<User> {
    const response = await this.api.put('/users/me', userData);
    return response.data;
  }

  // Admin endpoints
  async getPlatformStats(): Promise<any> {
    const response = await this.api.get('/admin/stats');
    return response.data;
  }

  async getAllUsers(params?: {
    skip?: number;
    limit?: number;
    is_active?: boolean;
    is_verified?: boolean;
  }): Promise<User[]> {
    const response = await this.api.get('/admin/users', { params });
    return response.data;
  }

  async verifyUser(userId: number): Promise<void> {
    await this.api.put(`/admin/users/${userId}/verify`);
  }

  async banUser(userId: number, reason: string): Promise<void> {
    await this.api.put(`/admin/users/${userId}/ban`, { reason });
  }

  async unbanUser(userId: number): Promise<void> {
    await this.api.put(`/admin/users/${userId}/unban`);
  }

  async getAllAuctions(params?: {
    skip?: number;
    limit?: number;
    status?: string;
  }): Promise<Auction[]> {
    const response = await this.api.get('/admin/auctions', { params });
    return response.data;
  }

  async cancelAuctionAdmin(auctionId: number, reason: string): Promise<void> {
    await this.api.put(`/admin/auctions/${auctionId}/cancel`, { reason });
  }

  async getAllTransactions(params?: {
    skip?: number;
    limit?: number;
    status?: string;
    transaction_type?: string;
  }): Promise<Transaction[]> {
    const response = await this.api.get('/admin/transactions', { params });
    return response.data;
  }

  async startMaintenanceMode(message: string): Promise<void> {
    await this.api.post('/admin/maintenance', { message });
  }

  async stopMaintenanceMode(): Promise<void> {
    await this.api.delete('/admin/maintenance');
  }

  // Utility methods
  logout() {
    localStorage.removeItem('access_token');
    window.location.href = '/login';
  }

  isAuthenticated(): boolean {
    return !!localStorage.getItem('access_token');
  }
}

// Export singleton instance
export const apiService = new ApiService();
export default apiService;
