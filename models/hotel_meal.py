# -*- coding: utf-8 -*-

from odoo import models, fields


class HotelMeal(models.Model):
    _name = 'hotel.meal'
    _description = 'Hotel Meal'
    _order = 'meal_type, name'

    name = fields.Char('Meal Name', required=True)
    meal_type = fields.Selection([
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snack/Beverage'),
    ], string='Meal Type', required=True, default='breakfast')
    
    price = fields.Float('Price', required=True)
    description = fields.Text('Description')
    ingredients = fields.Text('Ingredients')
    
    is_vegetarian = fields.Boolean('Vegetarian')
    is_vegan = fields.Boolean('Vegan')
    is_gluten_free = fields.Boolean('Gluten Free')
    
    active = fields.Boolean('Active', default=True)
    image = fields.Binary('Image')
    
    def name_get(self):
        result = []
        for meal in self:
            name = f"[{dict(self._fields['meal_type'].selection).get(meal.meal_type)}] {meal.name}"
            result.append((meal.id, name))
        return result
