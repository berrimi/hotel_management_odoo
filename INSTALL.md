# Quick Installation Guide

## Prerequisites
- Odoo 16 installed and running
- Admin access to Odoo instance

## Installation Steps

1. **Copy Module**
   ```bash
   cp -r hotel_management /path/to/odoo/addons/
   ```

2. **Set Permissions** (Linux)
   ```bash
   sudo chown -R odoo:odoo /path/to/odoo/addons/hotel_management
   ```

3. **Restart Odoo**
   ```bash
   sudo systemctl restart odoo
   # OR
   sudo service odoo restart
   ```

4. **Update Apps List**
   - Login to Odoo as Administrator
   - Go to Apps menu
   - Click "Update Apps List"
   - Click "Update" in the confirmation dialog

5. **Install Module**
   - Search for "Hotel Management"
   - Click "Install" button
   - Wait for installation to complete

6. **Initial Configuration**
   - Go to Hotel menu (new menu appears in main navigation)
   - Review Room Types (pre-configured)
   - Create your first rooms: Hotel → Rooms → Rooms → Create
   - Add parking spots: Hotel → Services → Parking → Create
   - Customize services and meals as needed

7. **Website Setup** (Optional)
   - Go to Website menu
   - Navigate to /hotel/rooms to see the public room catalog
   - Test the booking form at /hotel/booking

## Quick Test

Create a test reservation:
1. Hotel → Reservations → Create
2. Create a new guest
3. Select room, check-in, and check-out dates
4. Add services or meals (optional)
5. Click "Confirm"
6. Click "Check In" (if check-in date is today)

## Troubleshooting

**Module not appearing in Apps list:**
- Make sure folder is in the correct addons path
- Check Odoo configuration file for addons_path
- Restart Odoo and update apps list again

**Permission errors:**
- Ensure Odoo user has read access to the module folder
- Check file ownership and permissions

**Website pages not working:**
- Ensure 'website' module is installed
- Clear browser cache
- Check Odoo logs for errors

## Need Help?

Check the full README.md for detailed documentation on features and usage.
