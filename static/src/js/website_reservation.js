/** @odoo-module **/

import publicWidget from '@web/legacy/js/public/public_widget';
import { jsonrpc } from "@web/core/network/rpc_service";

publicWidget.registry.HotelReservation = publicWidget.Widget.extend({
    selector: '.hotel_booking_form',
    events: {
        'click #check_availability_btn': '_onCheckAvailability',
    },

    /**
     * Check room availability
     */
    _onCheckAvailability: function (ev) {
        ev.preventDefault();
        
        var self = this;
        var room_type_id = this.$('#room_type_id').val();
        var check_in = this.$('#check_in').val();
        var check_out = this.$('#check_out').val();
        
        if (!room_type_id || !check_in || !check_out) {
            this._showError('Please fill in all required fields');
            return;
        }
        
        // Show loading
        this.$('#check_availability_btn').prop('disabled', true).text('Checking...');
        
        jsonrpc('/hotel/check_availability', {
            room_type_id: room_type_id,
            check_in: check_in,
            check_out: check_out,
        }).then(function (result) {
            self.$('#check_availability_btn').prop('disabled', false).text('Check Availability');
            
            if (result.error) {
                self._showError(result.error);
            } else if (result.available) {
                self._showSuccess(result);
            } else {
                self._showError('No rooms available for selected dates');
            }
        }).catch(function (error) {
            self.$('#check_availability_btn').prop('disabled', false).text('Check Availability');
            self._showError('An error occurred. Please try again.');
        });
    },
    
    /**
     * Show availability success
     */
    _showSuccess: function (result) {
        // Hide error
        this.$('#availability_result').hide();
        
        // Show summary
        this.$('#summary_nights').text(result.nights);
        this.$('#summary_price').text('$' + result.price_per_night.toFixed(2));
        this.$('#summary_total').text('$' + result.total.toFixed(2));
        this.$('#booking_summary').show();
        
        // Set hidden fields
        this.$('#room_id').val(result.room_id);
        this.$('#price_per_night').val(result.price_per_night);
        
        // Show confirm button
        this.$('#confirm_booking_btn').show();
        
        // Show success message
        this.$('#availability_result')
            .removeClass('alert-danger')
            .addClass('alert-success')
            .text('Room is available! Please review and confirm your booking.')
            .show();
    },
    
    /**
     * Show error message
     */
    _showError: function (message) {
        this.$('#booking_summary').hide();
        this.$('#confirm_booking_btn').hide();
        
        this.$('#availability_result')
            .removeClass('alert-success')
            .addClass('alert-danger')
            .text(message)
            .show();
    },
});

export default publicWidget.registry.HotelReservation;
