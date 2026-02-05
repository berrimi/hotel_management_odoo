# -*- coding: utf-8 -*-

from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class HotelPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'reservation_count' in counters:
            reservation_count = request.env['hotel.reservation'].search_count([
                ('guest_id.email', '=', request.env.user.email)
            ]) if request.env.user.email else 0
            values['reservation_count'] = reservation_count
        return values

    @http.route(['/my/reservations', '/my/reservations/page/<int:page>'], type='http', auth="user", website=True)
    def portal_my_reservations(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        """Display user's reservations in portal"""
        values = self._prepare_portal_layout_values()
        Reservation = request.env['hotel.reservation']

        domain = [('guest_id.email', '=', request.env.user.email)]

        searchbar_sortings = {
            'date': {'label': _('Newest'), 'order': 'check_in desc'},
            'name': {'label': _('Name'), 'order': 'name'},
        }

        if not sortby:
            sortby = 'date'
        order = searchbar_sortings[sortby]['order']

        # Count for pager
        reservation_count = Reservation.search_count(domain)

        # Pager
        pager = portal_pager(
            url="/my/reservations",
            url_args={'date_begin': date_begin, 'date_end': date_end, 'sortby': sortby},
            total=reservation_count,
            page=page,
            step=self._items_per_page
        )

        # Content according to pager and archive selected
        reservations = Reservation.search(domain, order=order, limit=self._items_per_page, offset=pager['offset'])

        values.update({
            'reservations': reservations,
            'page_name': 'reservation',
            'pager': pager,
            'default_url': '/my/reservations',
            'searchbar_sortings': searchbar_sortings,
            'sortby': sortby,
        })
        return request.render("hotel_management.portal_my_reservations", values)

    @http.route(['/my/reservations/<int:reservation_id>'], type='http', auth="user", website=True)
    def portal_reservation_page(self, reservation_id=None, **kw):
        """Display specific reservation details"""
        reservation = request.env['hotel.reservation'].browse(reservation_id)
        
        # Check access
        if reservation.guest_id.email != request.env.user.email:
            return request.redirect('/my')

        values = {
            'reservation': reservation,
            'page_name': 'reservation',
        }
        return request.render("hotel_management.portal_reservation_page", values)
