# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HotelRoomType(models.Model):
    _name = "hotel.room.type"
    _description = "Hotel Room Type"
    _order = "sequence, name"
    _inherit = ["mail.thread", "mail.activity.mixin"]  # ADD THIS LINE

    name = fields.Char("Room Type", required=True)
    sequence = fields.Integer("Sequence", default=10)
    capacity = fields.Integer("Max Capacity", required=True, default=2)
    description = fields.Text("Description")
    price_per_night = fields.Float("Price per Night", required=True)
    amenities = fields.Text("Amenities")
    image = fields.Binary("Image")

    room_ids = fields.One2many("hotel.room", "room_type_id", string="Rooms")
    room_count = fields.Integer("Number of Rooms", compute="_compute_room_count")

    @api.depends("room_ids")
    def _compute_room_count(self):
        for record in self:
            record.room_count = len(record.room_ids)


class HotelRoom(models.Model):
    _name = "hotel.room"
    _description = "Hotel Room"
    _order = "floor, number"

    name = fields.Char("Room Name", required=True, compute="_compute_name", store=True)
    number = fields.Char("Room Number", required=True)
    floor = fields.Integer("Floor", required=True)
    room_type_id = fields.Many2one("hotel.room.type", string="Room Type", required=True)

    status = fields.Selection(
        [
            ("available", "Available"),
            ("occupied", "Occupied"),
            ("maintenance", "Maintenance"),
            ("cleaning", "Cleaning"),
        ],
        string="Status",
        default="available",
        required=True,
        tracking=True,
    )

    notes = fields.Text("Notes")

    current_reservation_id = fields.Many2one(
        "hotel.reservation",
        string="Current Reservation",
        compute="_compute_current_reservation",
    )

    @api.depends("floor", "number")
    def _compute_name(self):
        for room in self:
            room.name = f"Room {room.number} - Floor {room.floor}"

    def _compute_current_reservation(self):
        today = fields.Date.today()
        for room in self:
            reservation = self.env["hotel.reservation"].search(
                [
                    ("room_id", "=", room.id),
                    ("check_in", "<=", today),
                    ("check_out", ">=", today),
                    ("state", "in", ["confirmed", "checked_in"]),
                ],
                limit=1,
            )
            room.current_reservation_id = reservation.id if reservation else False

    @api.constrains("number", "floor")
    def _check_unique_room(self):
        for room in self:
            existing = self.search(
                [
                    ("number", "=", room.number),
                    ("floor", "=", room.floor),
                    ("id", "!=", room.id),
                ]
            )
            if existing:
                raise ValidationError(
                    _("Room number %s on floor %s already exists!")
                    % (room.number, room.floor)
                )

    def action_set_maintenance(self):
        self.write({"status": "maintenance"})

    def action_set_cleaning(self):
        self.write({"status": "cleaning"})

    def action_set_available(self):
        self.write({"status": "available"})
