# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import timedelta


class HotelReservation(models.Model):
    _name = "hotel.reservation"
    _description = "Hotel Reservation"
    _inherit = ["mail.thread", "mail.activity.mixin", "portal.mixin"]
    _order = "check_in desc, id desc"

    name = fields.Char(
        "Reservation Number", required=True, readonly=True, default="New", copy=False
    )

    guest_id = fields.Many2one(
        "hotel.guest", string="Guest", required=True, tracking=True
    )
    guest_email = fields.Char(
        related="guest_id.email", string="Guest Email", readonly=True
    )
    guest_phone = fields.Char(
        related="guest_id.phone", string="Guest Phone", readonly=True
    )

    room_id = fields.Many2one("hotel.room", string="Room", required=True, tracking=True)
    room_type_id = fields.Many2one(
        related="room_id.room_type_id", string="Room Type", store=True
    )

    check_in = fields.Date("Check In", required=True, tracking=True)
    check_out = fields.Date("Check Out", required=True, tracking=True)
    nights = fields.Integer("Nights", compute="_compute_nights", store=True)

    adults = fields.Integer("Adults", default=1, required=True)
    children = fields.Integer("Children", default=0)

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("checked_in", "Checked In"),
            ("checked_out", "Checked Out"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        tracking=True,
        required=True,
    )

    # Pricing
    price_per_night = fields.Float("Price per Night", required=True)
    room_total = fields.Float("Room Total", compute="_compute_totals", store=True)
    service_total = fields.Float(
        "Services Total", compute="_compute_totals", store=True
    )
    meal_total = fields.Float("Meals Total", compute="_compute_totals", store=True)
    parking_total = fields.Float("Parking Total", compute="_compute_totals", store=True)
    total_amount = fields.Float(
        "Total Amount", compute="_compute_totals", store=True, tracking=True
    )

    # Relations
    service_ids = fields.One2many(
        "hotel.reservation.service", "reservation_id", string="Services"
    )
    meal_ids = fields.One2many(
        "hotel.reservation.meal", "reservation_id", string="Meals"
    )
    parking_id = fields.Many2one("hotel.parking", string="Parking Spot")

    notes = fields.Text("Special Requests")

    source = fields.Selection(
        [
            ("website", "Website"),
            ("phone", "Phone"),
            ("email", "Email"),
            ("walk_in", "Walk-in"),
        ],
        string="Reservation Source",
        default="website",
    )

    @api.model
    def create(self, vals):
        if vals.get("name", "New") == "New":
            vals["name"] = (
                self.env["ir.sequence"].next_by_code("hotel.reservation") or "New"
            )
        return super(HotelReservation, self).create(vals)

    @api.depends("check_in", "check_out")
    def _compute_nights(self):
        for reservation in self:
            if reservation.check_in and reservation.check_out:
                delta = reservation.check_out - reservation.check_in
                reservation.nights = delta.days
            else:
                reservation.nights = 0

    @api.depends(
        "nights",
        "price_per_night",
        "service_ids.total",
        "meal_ids.total",
        "parking_id.price_per_day",
    )
    def _compute_totals(self):
        for reservation in self:
            reservation.room_total = reservation.nights * reservation.price_per_night
            reservation.service_total = sum(reservation.service_ids.mapped("total"))
            reservation.meal_total = sum(reservation.meal_ids.mapped("total"))

            if reservation.parking_id:
                reservation.parking_total = (
                    reservation.nights * reservation.parking_id.price_per_day
                )
            else:
                reservation.parking_total = 0.0

            reservation.total_amount = (
                reservation.room_total
                + reservation.service_total
                + reservation.meal_total
                + reservation.parking_total
            )

    @api.onchange("room_id")
    def _onchange_room_id(self):
        if self.room_id:
            self.price_per_night = self.room_id.room_type_id.price_per_night

    @api.constrains("check_in", "check_out")
    def _check_dates(self):
        for reservation in self:
            if reservation.check_out <= reservation.check_in:
                raise ValidationError(_("Check-out date must be after check-in date!"))

    @api.constrains("room_id", "check_in", "check_out", "state")
    def _check_room_availability(self):
        for reservation in self:
            if reservation.state not in ["cancelled", "checked_out"]:
                overlapping = self.search(
                    [
                        ("room_id", "=", reservation.room_id.id),
                        ("id", "!=", reservation.id),
                        ("state", "in", ["confirmed", "checked_in"]),
                        "|",
                        "&",
                        ("check_in", "<=", reservation.check_in),
                        ("check_out", ">", reservation.check_in),
                        "&",
                        ("check_in", "<", reservation.check_out),
                        ("check_out", ">=", reservation.check_out),
                    ]
                )
                if overlapping:
                    raise ValidationError(
                        _("Room %s is not available for the selected dates!")
                        % reservation.room_id.name
                    )

    def action_confirm(self):
        self.write({"state": "confirmed"})
        self.room_id.write({"status": "occupied"})
        # Send confirmation email
        template = self.env.ref(
            "hotel_management.email_template_reservation_confirmation",
            raise_if_not_found=False,
        )
        if template:
            template.send_mail(self.id, force_send=True)

    def action_check_in(self):
        self.write({"state": "checked_in"})
        self.room_id.write({"status": "occupied"})

    def action_check_out(self):
        self.write({"state": "checked_out"})
        self.room_id.write({"status": "cleaning"})

    def action_cancel(self):
        self.write({"state": "cancelled"})
        if (
            self.room_id.status == "occupied"
            and not self.room_id.current_reservation_id
        ):
            self.room_id.write({"status": "available"})

    def _compute_access_url(self):
        super(HotelReservation, self)._compute_access_url()
        for reservation in self:
            reservation.access_url = "/my/reservations/%s" % reservation.id

    def action_view_reservations(self):
        """View guest's reservation history"""
        self.ensure_one()
        if not self.guest_id:
            raise UserWarning(_("Please select a guest first."))

        # Return an action to view all reservations for this guest
        return {
            "type": "ir.actions.act_window",
            "name": _("Reservation History for %s") % self.guest_id.name,
            "res_model": "hotel.reservation",
            "view_mode": "tree,form",
            "domain": [("guest_id", "=", self.guest_id.id)],
            "context": {
                "default_guest_id": self.guest_id.id,
                "search_default_guest_id": self.guest_id.id,
            },
        }


class HotelReservationService(models.Model):
    _name = "hotel.reservation.service"
    _description = "Hotel Reservation Service"

    reservation_id = fields.Many2one(
        "hotel.reservation", string="Reservation", required=True, ondelete="cascade"
    )
    service_id = fields.Many2one("hotel.service", string="Service", required=True)
    quantity = fields.Integer("Quantity", default=1, required=True)
    unit_price = fields.Float("Unit Price", required=True)
    total = fields.Float("Total", compute="_compute_total", store=True)
    date = fields.Date("Service Date", default=fields.Date.today)
    notes = fields.Char("Notes")

    @api.depends("quantity", "unit_price")
    def _compute_total(self):
        for line in self:
            line.total = line.quantity * line.unit_price

    @api.onchange("service_id")
    def _onchange_service_id(self):
        if self.service_id:
            self.unit_price = self.service_id.price


class HotelReservationMeal(models.Model):
    _name = "hotel.reservation.meal"
    _description = "Hotel Reservation Meal"

    reservation_id = fields.Many2one(
        "hotel.reservation", string="Reservation", required=True, ondelete="cascade"
    )
    meal_id = fields.Many2one("hotel.meal", string="Meal", required=True)
    date = fields.Date("Date", required=True, default=fields.Date.today)
    quantity = fields.Integer("Quantity", default=1, required=True)
    unit_price = fields.Float("Unit Price", required=True)
    total = fields.Float("Total", compute="_compute_total", store=True)
    notes = fields.Char("Special Instructions")

    @api.depends("quantity", "unit_price")
    def _compute_total(self):
        for line in self:
            line.total = line.quantity * line.unit_price

    @api.onchange("meal_id")
    def _onchange_meal_id(self):
        if self.meal_id:
            self.unit_price = self.meal_id.price
