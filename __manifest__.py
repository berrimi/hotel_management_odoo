# -*- coding: utf-8 -*-
{
    'name': 'Hotel Management',
    'version': '16.0.1.0.0',
    'category': 'Services/Hotel',
    'summary': 'Complete Hotel Management System',
    'description': """
        Hotel Management System
        =======================
        * Website Reservations
        * Room Management
        * Logistics Management
        * Meal Management
        * Parking Management
    """,
    'author': 'Your Company',
    'website': 'https://www.yourcompany.com',
    'depends': [
        'base',
        'mail',
        'website',
        'portal',
    ],
    'data': [
        # Security
        'security/hotel_security.xml',
        'security/ir.model.access.csv',
        
        # Data
        'data/room_type_data.xml',
        'data/meal_data.xml',
        'data/sequence_data.xml',
        
        # Views
        'views/hotel_room_views.xml',
        'views/hotel_reservation_views.xml',
        'views/hotel_guest_views.xml',
        'views/hotel_service_views.xml',
        'views/hotel_parking_views.xml',
        'views/hotel_meal_views.xml',
        'views/hotel_dashboard_views.xml',
        
        # Website
        'views/website_templates.xml',
        'views/website_reservation_templates.xml',
        
        # Menu
        'views/hotel_menu.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'hotel_management/static/src/css/website_hotel.css',
            'hotel_management/static/src/js/website_reservation.js',
        ],
    },
    'demo': [],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
