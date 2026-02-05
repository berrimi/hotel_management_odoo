# -*- coding: utf-8 -*-

from odoo import models, fields, api


class HotelGuest(models.Model):
    _name = 'hotel.guest'
    _description = 'Hotel Guest'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char('Full Name', required=True, tracking=True)
    email = fields.Char('Email', tracking=True)
    phone = fields.Char('Phone', required=True, tracking=True)
    mobile = fields.Char('Mobile')
    
    id_type = fields.Selection([
        ('passport', 'Passport'),
        ('id_card', 'ID Card'),
        ('driver_license', 'Driver License'),
    ], string='ID Type')
    id_number = fields.Char('ID Number')
    
    address = fields.Text('Address')
    city = fields.Char('City')
    country_id = fields.Many2one('res.country', string='Country')
    
    reservation_ids = fields.One2many('hotel.reservation', 'guest_id', string='Reservations')
    reservation_count = fields.Integer('Reservations', compute='_compute_reservation_count')
    
    notes = fields.Text('Notes')
    
    @api.depends('reservation_ids')
    def _compute_reservation_count(self):
        for guest in self:
            guest.reservation_count = len(guest.reservation_ids)
    
    def action_view_reservations(self):
        return {
            'name': _('Guest Reservations'),
            'type': 'ir.actions.act_window',
            'res_model': 'hotel.reservation',
            'view_mode': 'tree,form',
            'domain': [('guest_id', '=', self.id)],
            'context': {'default_guest_id': self.id}
        }
