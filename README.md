# Hotel Management System for Odoo 16

A comprehensive hotel management application for Odoo 16 that handles all aspects of hotel operations.

## Features

### 🏨 Room Management
- **Room Types**: Define different room categories (Single, Double, Suite, Family)
- **Room Inventory**: Manage individual rooms with floor and number
- **Room Status**: Track availability (Available, Occupied, Cleaning, Maintenance)
- **Room Amenities**: List features and amenities for each room type

### 📅 Reservation Management
- **Full Booking Workflow**: Draft → Confirmed → Checked In → Checked Out
- **Date Validation**: Automatic checking for overlapping reservations
- **Multi-channel Bookings**: Track reservations from website, phone, email, or walk-in
- **Guest Capacity**: Manage adults and children count per reservation
- **Special Requests**: Record guest special needs and preferences

### 👥 Guest Management
- **Guest Profiles**: Store complete guest information
- **Contact Details**: Email, phone, and address
- **Identification**: Record ID type and number for check-in
- **Booking History**: View all past and future reservations per guest
- **Activity Tracking**: Follow up on guest communications

### 🍽️ Meal Management
- **Meal Types**: Breakfast, Lunch, Dinner, Snacks
- **Dietary Options**: Vegetarian, Vegan, Gluten-free flags
- **Meal Ordering**: Add meals to reservations with dates
- **Pricing**: Automatic calculation of meal costs

### 🅿️ Parking Management
- **Parking Spots**: Manage parking inventory
- **Location Types**: Underground, Ground level, Outdoor
- **Vehicle Types**: Car, SUV, Motorcycle, Van compatibility
- **Availability Tracking**: Real-time parking spot status
- **Daily Pricing**: Automatic calculation based on stay duration

### 🛎️ Service Management (Logistics)
- **Service Categories**: 
  - Laundry
  - Room Service
  - Transport
  - Spa & Wellness
  - Other services
- **Service Pricing**: Define prices for each service
- **Service Booking**: Add services to reservations with dates and quantities

### 🌐 Website Integration
- **Public Room Display**: Show available room types on website
- **Online Booking**: Complete reservation form with validation
- **Availability Checker**: Real-time room availability checking
- **Booking Confirmation**: Automated confirmation pages
- **Guest Portal**: Customers can view their reservations online

### 📊 Dashboard & Reporting
- **Calendar View**: Visual representation of reservations
- **Quick Filters**: Today's check-ins/check-outs
- **Status Tracking**: Monitor reservation states
- **Occupancy Overview**: Track room and parking utilization

## Installation

1. Copy the `hotel_management` folder to your Odoo addons directory
2. Update the apps list: Go to Apps → Update Apps List
3. Search for "Hotel Management"
4. Click Install

## Configuration

### Initial Setup

1. **Room Types**: Go to Hotel → Rooms → Room Types
   - Default types are created automatically (Single, Double, Suite, Family)
   - Customize prices and amenities as needed

2. **Create Rooms**: Go to Hotel → Rooms → Rooms
   - Add individual rooms with numbers and floors
   - Assign room types

3. **Setup Services**: Go to Hotel → Services → Hotel Services
   - Add laundry, transport, spa services, etc.

4. **Configure Meals**: Go to Hotel → Services → Meals
   - Default meals are pre-configured
   - Add custom menu items as needed

5. **Add Parking Spots**: Go to Hotel → Services → Parking
   - Create parking spots with numbers and locations

### User Roles

- **Hotel User**: Can create reservations, manage daily operations
- **Hotel Manager**: Full access including configuration and reports

## Usage

### Creating a Reservation

1. Go to Hotel → Reservations → All Reservations
2. Click "New"
3. Select or create a guest
4. Choose room, dates, and guest count
5. Add optional services, meals, and parking
6. Click "Confirm" to finalize the reservation

### Check-in Process

1. Find the reservation (use "Today Check-ins" filter)
2. Open the reservation
3. Click "Check In" button
4. Room status automatically changes to "Occupied"

### Check-out Process

1. Find the reservation (use "Today Check-outs" filter)
2. Open the reservation
3. Review total charges (room + services + meals + parking)
4. Click "Check Out" button
5. Room status changes to "Cleaning"

### Website Bookings

Guests can:
1. Browse rooms at `/hotel/rooms`
2. Select a room and click "Book Now"
3. Fill in the booking form at `/hotel/booking`
4. Check availability automatically
5. Receive confirmation with reservation number

Guests can view their reservations in the portal:
- Login to the website
- Go to "My Account" → "Reservations"
- View reservation details and status

## Technical Details

### Models

- `hotel.room.type`: Room type definitions
- `hotel.room`: Individual room records
- `hotel.guest`: Guest information
- `hotel.reservation`: Main reservation model
- `hotel.reservation.service`: Service line items
- `hotel.reservation.meal`: Meal line items
- `hotel.service`: Service catalog
- `hotel.meal`: Meal catalog
- `hotel.parking`: Parking spot inventory

### Views

- Tree, Form, Kanban, and Calendar views for all models
- Dashboard with quick access to key information
- Search filters and grouping options
- Status-based color coding

### Security

- Record rules for data access
- User groups (User, Manager)
- Portal access for guests

### Website

- Public room catalog
- Online booking form with AJAX validation
- Guest portal for reservation management
- Responsive design

## Dependencies

- base
- mail
- website
- portal

## Support

For issues, questions, or feature requests, please contact your system administrator.

## License

LGPL-3

## Version

16.0.1.0.0
