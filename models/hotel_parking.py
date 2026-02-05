# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HotelParking(models.Model):
    _name = 'hotel.parking'
    _description = 'Hotel Parking Spot'
    _order = 'name'

    name = fields.Char('Parking Number', required=True)
    location = fields.Selection([
        ('underground', 'Underground'),
        ('ground', 'Ground Level'),
        ('outdoor', 'Outdoor'),
    ], string='Location', required=True, default='outdoor')
    
    status = fields.Selection([
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('maintenance', 'Maintenance'),
    ], string='Status', default='available', required=True)
    
    vehicle_type = fields.Selection([
        ('car', 'Car'),
        ('suv', 'SUV'),
        ('motorcycle', 'Motorcycle'),
        ('van', 'Van'),
    ], string='Suitable For', default='car')
    
    price_per_day = fields.Float('Price per Day', required=True, default=10.0)
    notes = fields.Text('Notes')
    
    current_reservation_id = fields.Many2one('hotel.reservation', string='Current Reservation',
                                            compute='_compute_current_reservation')
    
    def _compute_current_reservation(self):
        today = fields.Date.today()
        for parking in self:
            reservation = self.env['hotel.reservation'].search([
                ('parking_id', '=', parking.id),
                ('check_in', '<=', today),
                ('check_out', '>=', today),
                ('state', 'in', ['confirmed', 'checked_in'])
            ], limit=1)
            parking.current_reservation_id = reservation.id if reservation else False
    
    @api.constrains('name')
    def _check_unique_parking(self):
        for parking in self:
            existing = self.search([
                ('name', '=', parking.name),
                ('id', '!=', parking.id)
            ])
            if existing:
                raise ValidationError(_('Parking spot %s already exists!') % parking.name)
    
    def action_set_maintenance(self):
        self.write({'status': 'maintenance'})
    
    def action_set_available(self):
        self.write({'status': 'available'})
