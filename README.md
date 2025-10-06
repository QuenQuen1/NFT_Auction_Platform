# NFT Auction Platform

A comprehensive NFT auction platform with advanced bidding features including automatic auction extension, outbid refunds, and minimum bid increments.

## Features

- **Automatic Auction Extension**: Auctions are automatically extended when bids are placed near the end time
- **Outbid Refunds**: Automatic refunds to outbid participants
- **Minimum Bid Increments**: Configurable minimum bid step requirements
- **Real-time Bidding**: Live updates for all auction participants
- **Secure Transactions**: Blockchain integration for secure NFT transfers
- **User Management**: Complete user registration and authentication system
- **Admin Panel**: Comprehensive administration tools

## Project Structure

```
nft-auction-platform/
├── backend/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── endpoints/
│   │   │   ├── dependencies/
│   │   │   └── middleware/
│   │   ├── core/
│   │   └── utils/
│   ├── models/
│   │   ├── database/
│   │   ├── schemas/
│   │   └── enums/
│   ├── services/
│   │   ├── auction/
│   │   ├── payment/
│   │   ├── notification/
│   │   └── blockchain/
│   ├── repositories/
│   ├── config/
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── auction/
│   │   │   ├── user/
│   │   │   ├── admin/
│   │   │   └── common/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── store/
│   │   ├── utils/
│   │   └── types/
│   ├── public/
│   └── tests/
├── contracts/
│   ├── solidity/
│   ├── abis/
│   └── migrations/
├── docs/
│   ├── api/
│   ├── deployment/
│   └── architecture/
├── scripts/
│   ├── deployment/
│   ├── database/
│   └── utilities/
├── docker/
├── k8s/
└── monitoring/
```

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
npm install
```

2. Set up environment variables:
```bash
cp .env.example .env
```

3. Run database migrations:
```bash
python manage.py migrate
```

4. Start the development server:
```bash
python manage.py runserver
npm run dev
```

## API Documentation

Visit `/docs` for interactive API documentation.

## License

MIT License
