
# QueueLess – Invisible Queue Intelligence System

## About the Project
QueueLess is a smart queue management system designed to reduce waiting time and improve customer experience through digital queue tracking.

Customers can generate tokens and track their queue status in real time without standing in long physical queues.

## Features
- Digital Token Generation
- Admin Dashboard
- Automatic Queue Management
- Live Token Tracking
- Customer Turn Notification
- Customer History
- FIFO Queue Processing
- Mobile Responsive Interface

## Technologies Used

### Frontend
- HTML
- CSS
- JavaScript

### Backend
- Python
- Flask
- Flask-CORS

### Database
- SQLite

## Project Structure
```text
queueless/
│
├── backend/
├── frontend/
├── database/
└── README.md
```

## How It Works
1. Customer enters their name and generates a token.
2. Admin monitors customers through the dashboard.
3. Admin calls the next customer.
4. Customer tracks their token status.
5. The system displays a notification when the customer's turn arrives.
6. Queue records can be viewed in Customer History.

## Installation and Execution

### Backend Setup
```bash
cd backend
pip install flask flask-cors
python app.py
```

### Frontend Setup
Open `frontend/index.html` using VS Code Live Server.

## Future Enhancements
- SMS and Email Notifications
- Advanced Queue Analytics
- Multi-Service Support
- Cloud Database Integration

## Project Name
QueueLess – Invisible Queue Intelligence System
