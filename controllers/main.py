# -*- coding: utf-8 -*-

from odoo import http, fields, _
from odoo.http import request
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class HotelWebsite(http.Controller):
    @http.route(["/hotel", "/hotel/rooms"], type="http", auth="public", website=True)
    def hotel_rooms(self, **kwargs):
        """Display available room types"""
        room_types = request.env["hotel.room.type"].sudo().search([])
        return request.render(
            "hotel_management.hotel_rooms_page",
            {
                "room_types": room_types,
            },
        )

    @http.route(["/hotel/booking"], type="http", auth="public", website=True)
    def hotel_booking(self, **kwargs):
        """Booking form page"""
        room_types = request.env["hotel.room.type"].sudo().search([])

        # Get parameters from URL
        room_type_id = kwargs.get("room_type_id")
        check_in = kwargs.get("check_in")
        check_out = kwargs.get("check_out")

        return request.render(
            "hotel_management.hotel_booking_page",
            {
                "room_types": room_types,
                "selected_room_type": int(room_type_id) if room_type_id else False,
                "check_in": check_in,
                "check_out": check_out,
            },
        )

    @http.route(["/hotel/check_availability"], type="json", auth="public", website=True)
    def check_availability(self, room_type_id, check_in, check_out, **kwargs):
        """Check room availability via AJAX"""
        try:
            _logger.info(
                "Checking availability for room_type: %s, check_in: %s, check_out: %s",
                room_type_id,
                check_in,
                check_out,
            )

            check_in_date = fields.Date.from_string(check_in)
            check_out_date = fields.Date.from_string(check_out)

            if check_out_date <= check_in_date:
                return {"error": "Check-out date must be after check-in date"}

            # Find available rooms
            rooms = (
                request.env["hotel.room"]
                .sudo()
                .search(
                    [
                        ("room_type_id", "=", int(room_type_id)),
                        ("status", "=", "available"),
                    ]
                )
            )

            _logger.info("Found %s rooms of this type", len(rooms))

            # Filter out rooms with overlapping reservations
            available_rooms = []
            for room in rooms:
                overlapping = (
                    request.env["hotel.reservation"]
                    .sudo()
                    .search_count(
                        [
                            ("room_id", "=", room.id),
                            ("state", "in", ["confirmed", "checked_in"]),
                            "|",
                            "&",
                            ("check_in", "<=", check_in_date),
                            ("check_out", ">", check_in_date),
                            "&",
                            ("check_in", "<", check_out_date),
                            ("check_out", ">=", check_out_date),
                        ]
                    )
                )
                if not overlapping:
                    available_rooms.append(room)

            _logger.info("Available rooms after filtering: %s", len(available_rooms))

            if available_rooms:
                room_type = (
                    request.env["hotel.room.type"].sudo().browse(int(room_type_id))
                )
                nights = (check_out_date - check_in_date).days
                result = {
                    "available": True,
                    "room_id": available_rooms[0].id,
                    "nights": nights,
                    "price_per_night": room_type.price_per_night,
                    "total": nights * room_type.price_per_night,
                }
                _logger.info("Returning available result: %s", result)
                return result
            else:
                return {
                    "available": False,
                    "error": "No rooms available for selected dates",
                }

        except Exception as e:
            _logger.error("Error in check_availability: %s", str(e), exc_info=True)
            return {"error": "An error occurred. Please try again."}

    @http.route(
        ["/hotel/booking/confirm"],
        type="http",
        auth="public",
        website=True,
        methods=["POST"],
    )
    def booking_confirm(self, **post):
        """Process booking form submission"""
        try:
            # Get or create guest
            guest = (
                request.env["hotel.guest"]
                .sudo()
                .search([("email", "=", post.get("email"))], limit=1)
            )

            if not guest:
                guest = (
                    request.env["hotel.guest"]
                    .sudo()
                    .create(
                        {
                            "name": post.get("name"),
                            "email": post.get("email"),
                            "phone": post.get("phone"),
                        }
                    )
                )

            # Create reservation
            reservation = (
                request.env["hotel.reservation"]
                .sudo()
                .create(
                    {
                        "guest_id": guest.id,
                        "room_id": int(post.get("room_id")),
                        "check_in": post.get("check_in"),
                        "check_out": post.get("check_out"),
                        "adults": int(post.get("adults", 1)),
                        "children": int(post.get("children", 0)),
                        "price_per_night": float(post.get("price_per_night")),
                        "notes": post.get("notes", ""),
                        "source": "website",
                        "state": "draft",
                    }
                )
            )

            return request.redirect(
                "/hotel/booking/thanks?reservation_id=%s" % reservation.id
            )

        except Exception as e:
            return request.render(
                "hotel_management.hotel_booking_error", {"error": str(e)}
            )

    @http.route(["/hotel/booking/thanks"], type="http", auth="public", website=True)
    def booking_thanks(self, reservation_id=None, **kwargs):
        """Thank you page after booking"""
        reservation = (
            request.env["hotel.reservation"].sudo().browse(int(reservation_id))
        )
        return request.render(
            "hotel_management.hotel_booking_thanks",
            {
                "reservation": reservation,
            },
        )
