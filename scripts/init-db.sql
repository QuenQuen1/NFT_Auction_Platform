-- Initialize NFT Auction Database
-- This script runs when the PostgreSQL container starts

-- Create database if it doesn't exist
SELECT 'CREATE DATABASE nft_auction_db'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'nft_auction_db')\gexec

-- Connect to the database
\c nft_auction_db;

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create indexes for better performance
-- These will be created after the tables are created by SQLAlchemy

-- Insert default admin user (password: admin123)
-- Note: In production, change this password immediately
INSERT INTO users (
    username, 
    email, 
    hashed_password, 
    full_name, 
    is_active, 
    is_verified, 
    is_admin,
    created_at,
    updated_at
) VALUES (
    'admin',
    'admin@nftauction.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4L3hJ5.5mK', -- admin123
    'System Administrator',
    true,
    true,
    true,
    NOW(),
    NOW()
) ON CONFLICT (email) DO NOTHING;

-- Create a sample NFT collection
INSERT INTO nft_collections (
    name,
    symbol,
    description,
    contract_address,
    token_standard,
    creator_id,
    total_minted,
    created_at,
    updated_at
) VALUES (
    'Sample Collection',
    'SAMPLE',
    'A sample NFT collection for testing',
    '0x1234567890123456789012345678901234567890',
    'ERC721',
    1,
    0,
    NOW(),
    NOW()
) ON CONFLICT (contract_address) DO NOTHING;

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE nft_auction_db TO postgres;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;

-- Create a function to automatically update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- This trigger will be applied to tables by SQLAlchemy migrations
-- CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
