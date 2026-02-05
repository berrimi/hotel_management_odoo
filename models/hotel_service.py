# -*- coding: utf-8 -*-

from odoo import models, fields


class HotelService(models.Model):
    _name = 'hotel.service'
    _description = 'Hotel Service'
    _order = 'category, name'

    name = fields.Char('Service Name', required=True)
    category = fields.Selection([
        ('laundry', 'Laundry'),
        ('room_service', 'Room Service'),
        ('transport', 'Transport'),
        ('spa', 'Spa & Wellness'),
        ('other', 'Other'),
    ], string='Category', required=True, default='other')
    
    price = fields.Float('Price', required=True)
    description = fields.Text('Description')
    active = fields.Boolean('Active', default=True)
    image = fields.Binary('Image')
    
    def name_get(self):
        result = []
        for service in self:
            name = f"[{dict(self._fields['category'].selection).get(service.category)}] {service.name}"
            result.append((service.id, name))
        return result
