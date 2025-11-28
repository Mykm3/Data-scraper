"""
Arizona Osteopathic Medical Board - Doctor Finder
Selenium Tutorial - Updated to handle actual HTML structure!
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import csv
from datetime import datetime

# STEP 1: Setup the browser
def setup_browser():
    """
    Creates and configures a Chrome browser instance
    """
    print("Setting up Chrome browser...")
    
    # Configure Chrome options
    options = webdriver.ChromeOptions()
    # options.add_argument('--headless')  # Uncomment to run without showing browser
    options.add_argument('--start-maximized')  # Start with maximized window
    
    # Create the browser driver
    driver = webdriver.Chrome(options=options)
    
    # Set implicit wait - browser will wait up to 10 seconds for elements to appear
    driver.implicitly_wait(10)
    
    print("✓ Browser ready!")
    return driver


# STEP 2: Navigate to the website
def navigate_to_site(driver):
    """
    Opens the Arizona DO Board website
    """
    print("\nNavigating to Arizona DO Board...")
    url = "https://azbomv7prod.glsuite.us/GLSuiteWeb/Clients/AZBOM/public/WebVerificationSearch.aspx?q=azmd&t=20251128014355"
    driver.get(url)
    
    # Wait a moment for page to load
    time.sleep(2)
    print(f"✓ Loaded: {driver.title}")


def search_for_doctor(driver, last_name="", first_name="", search_type="MD"):
    """
    Fill in the search form on azmd.gov
    
    Args:
        driver: Browser driver
        last_name: Doctor's last name
        first_name: Doctor's first name
        search_type: "MD" for Medical Doctor or "PA" for Physician Assistant
    """
    print(f"\nSearching for doctor...")
    print(f"  Type: {search_type}")
    print(f"  Last Name: {last_name or 'Any'}")
    print(f"  First Name: {first_name or 'Any'}")
    
    try:
        # Wait for page to be fully loaded
        wait = WebDriverWait(driver, 15)
        
        # Step 1: Select doctor type (MD or PA)
        if search_type.upper() == "MD":
            radio_button = wait.until(
                EC.element_to_be_clickable((By.ID, "ContentPlaceHolder1_rbName1"))
            )
            radio_button.click()
            print("✓ Selected Medical Doctor (MD)")
        else:
            radio_button = wait.until(
                EC.element_to_be_clickable((By.ID, "ContentPlaceHolder1_rbName3"))
            )
            radio_button.click()
            print("✓ Selected Physician Assistant (PA)")
        
        time.sleep(0.5)
        
        # Step 2: Enter Last Name
        if last_name:
            last_name_field = wait.until(
                EC.presence_of_element_located((By.ID, "ContentPlaceHolder1_txtLastName"))
            )
            last_name_field.clear()
            last_name_field.send_keys(last_name)
            print(f"✓ Entered last name: {last_name}")
            time.sleep(0.5)
        
        # Step 3: Enter First Name
        if first_name:
            first_name_field = wait.until(
                EC.presence_of_element_located((By.ID, "ContentPlaceHolder1_txtFirstName"))
            )
            first_name_field.clear()
            first_name_field.send_keys(first_name)
            print(f"✓ Entered first name: {first_name}")
            time.sleep(0.5)
        
        # Step 4: Click Name Search button
        submit_button = wait.until(
            EC.element_to_be_clickable((By.ID, "ContentPlaceHolder1_btnName"))
        )
        submit_button.click()
        print("✓ Search submitted!")
        
        # Wait for results page to load
        time.sleep(3)
        return True
        
    except Exception as e:
        print(f"✗ Error during search: {e}")
        import traceback
        traceback.print_exc()
        return False


# Count how many results are in the table (UPDATED)
def count_results(driver):
    """
    Count how many results are in the table
    Based on actual HTML structure with 2 columns: Link and Name
    """
    try:
        # The table has an ID: ContentPlaceHolder1_dtgList
        # Skip the header row and count data rows
        rows = driver.find_elements(By.CSS_SELECTOR, "#ContentPlaceHolder1_dtgList tbody tr")
        
        # First row is header, so subtract 1
        data_rows = [row for row in rows if "Show Profile" in row.text or "Johnson" in row.text]
        return len(data_rows)
    except Exception as e:
        print(f"! Error counting results: {e}")
        return 0


# Process all search results (UPDATED FOR NEW HTML STRUCTURE)
def process_all_results(driver):
    """
    Click through all results, extract data, and save each one
    UPDATED to match actual HTML structure
    """
    # Count total results
    total_results = count_results(driver)
    print(f"\n✓ Found {total_results} results")
    
    if total_results == 0:
        print("✗ No results to process")
        return False
    
    # Process each result
    for i in range(total_results):
        print(f"\n{'='*60}")
        print(f"Processing result {i+1} of {total_results}")
        print(f"{'='*60}")
        
        try:
            # Re-find all rows (DOM refreshes after going back)
            wait = WebDriverWait(driver, 10)
            
            # Get all data rows (skip header row)
            all_rows = wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "#ContentPlaceHolder1_dtgList tbody tr"))
            )
            
            # Filter out header row - data rows have "Show Profile" link
            data_rows = [row for row in all_rows if len(row.find_elements(By.TAG_NAME, "a")) > 0]
            
            if i >= len(data_rows):
                print(f"✗ Row {i+1} not found")
                continue
            
            current_row = data_rows[i]
            
            # Extract basic info from the table row before clicking
            cells = current_row.find_elements(By.TAG_NAME, "td")
            
            if len(cells) >= 2:
                # Column 0: Link with "Show Profile"
                # Column 1: Name
                table_info = {
                    'table_name': cells[1].text.strip() if len(cells) > 1 else 'N/A',
                }
                
                print(f"Name: {table_info['table_name']}")
                
                # Find and click the "Show Profile" link
                try:
                    profile_link = current_row.find_element(By.CSS_SELECTOR, "a")
                    profile_url = profile_link.get_attribute('href')
                    print(f"Profile URL: {profile_url}")
                    
                    # Store the original window handle
                    original_window = driver.current_window_handle
                    print(f"✓ Stored original window: {original_window}")
                    
                    # Click to open profile (opens in new tab)
                    profile_link.click()
                    print(f"✓ Clicked 'Show Profile'")
                    time.sleep(2)
                    
                    # Wait for new window/tab to open and switch to it
                    wait = WebDriverWait(driver, 10)
                    wait.until(EC.number_of_windows_to_be(2))
                    
                    # Get all window handles
                    windows = driver.window_handles
                    
                    # Switch to the new window (the one that's not the original)
                    for window in windows:
                        if window != original_window:
                            driver.switch_to.window(window)
                            print(f"✓ Switched to new tab")
                            break
                    
                    time.sleep(2)  # Wait for profile page to load
                    
                    # Extract detailed data from profile page
                    doctor_data = extract_doctor_data(driver)
                    
                    # Merge table data with profile data
                    doctor_data.update(table_info)
                    doctor_data['profile_url'] = profile_url
                    
                    # Save this doctor's data
                    save_data(doctor_data)
                    
                    # Close the current tab
                    driver.close()
                    print(f"✓ Closed profile tab")
                    
                    # Switch back to original window
                    driver.switch_to.window(original_window)
                    print(f"✓ Switched back to results tab")
                    time.sleep(1)
                    
                except Exception as e:
                    print(f"✗ Error processing profile: {e}")
                    import traceback
                    traceback.print_exc()
                    # Try to close any open tabs and return to original window
                    try:
                        windows = driver.window_handles
                        if len(windows) > 1:
                            # Close current window if it's not the main one
                            current = driver.current_window_handle
                            driver.close()
                            # Switch to first window
                            driver.switch_to.window(windows[0])
                            print("✓ Cleaned up windows after error")
                    except:
                        pass
            
        except Exception as e:
            print(f"✗ Error processing row {i+1}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    print(f"\n{'='*60}")
    print(f"✓ Completed processing all {total_results} results!")
    print(f"{'='*60}")
    return True


# Extract doctor information (UPDATED FOR ACTUAL PROFILE STRUCTURE)
def extract_doctor_data(driver):
    """
    Extracts information from the doctor's profile page
    Based on the actual HTML structure you provided
    """
    print("\nExtracting doctor information...")
    
    doctor_data = {
        'name': 'N/A',
        'license_number': 'N/A',
        'license_status': 'N/A',
        'licensed_date': 'N/A',
        'license_renewed': 'N/A',
        'renew_by': 'N/A',
        'license_expires': 'N/A',
        'practice_name': 'N/A',
        'street': 'N/A',
        'city': 'N/A',
        'state': 'N/A',
        'zip_code': 'N/A',
        'phone': 'N/A',
        'medical_school': 'N/A',
        'medical_school_location': 'N/A',
        'graduation_date': 'N/A',
        'internship': 'N/A',
        'residency': 'N/A',
        'fellowship': 'N/A',
        'area_of_interest': 'N/A',
        'board_orders': 'N/A',
        'url': driver.current_url,
        'scraped_at': datetime.now().isoformat()
    }
    
    # Wait for profile to load - use explicit wait for the table
    try:
        wait = WebDriverWait(driver, 15)
        # Wait for the main content div to load
        wait.until(
            EC.presence_of_element_located((By.ID, "ContentPlaceHolder1_mainContent"))
        )
        print("✓ Profile page loaded")
        time.sleep(2)  # Additional wait for dynamic content
        
        # Try to find the general info table
        try:
            table = driver.find_element(By.ID, "ContentPlaceHolder1_dtgGeneral")
            print("✓ Found general info table")
        except:
            print("! Could not find ContentPlaceHolder1_dtgGeneral table")
            # Try alternative approach - just get all text from page
            page_text = driver.find_element(By.TAG_NAME, "body").text
            print(f"Page content preview: {page_text[:200]}")
            return doctor_data
        rows = table.find_elements(By.TAG_NAME, "tr")
        
        print(f"✓ Found {len(rows)} rows in profile table")
        
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            
            if len(cells) >= 2:
                # Left column: Name and Address
                left_cell_html = cells[0].get_attribute('innerHTML')
                left_cell = cells[0].text
                # Right column: License Information
                right_cell = cells[1].text
                
                # Extract name from the span with ID or from bold text
                try:
                    name_span = cells[0].find_element(By.ID, "ContentPlaceHolder1_dtgGeneral_lblLeftColumnEntName_0")
                    # Get text and remove HTML tags
                    name_text = name_span.text.strip()
                    doctor_data['name'] = name_text
                    print(f"✓ Name: {name_text}")
                except:
                    # Fallback: extract first line from left cell
                    left_lines = left_cell.split('\n')
                    if left_lines:
                        doctor_data['name'] = left_lines[0].strip()
                        print(f"✓ Name (fallback): {left_lines[0].strip()}")
                
                # Extract address from the address span or from remaining lines
                try:
                    addr_span = cells[0].find_element(By.ID, "ContentPlaceHolder1_dtgGeneral_lblLeftColumnPracAddr_0")
                    addr_text = addr_span.text
                    address_lines = [line.strip() for line in addr_text.split('\n') if line.strip()]
                except:
                    # Fallback: use all lines except the first (name line)
                    left_lines = left_cell.split('\n')
                    address_lines = [line.strip() for line in left_lines[1:] if line.strip()]
                
                # Parse address lines
                for line in address_lines:
                    if 'Phone:' in line:
                        doctor_data['phone'] = line.replace('Phone:', '').strip()
                        print(f"✓ Phone: {doctor_data['phone']}")
                    elif any(state in line for state in [' AZ ', ' CA ', ' NY ', ' TX ', ' MN ', ' FL ', ' IL ', ' OH ']):
                        # This line likely contains city, state, zip
                        parts = line.split()
                        if len(parts) >= 3:
                            doctor_data['zip_code'] = parts[-1]
                            doctor_data['state'] = parts[-2]
                            doctor_data['city'] = ' '.join(parts[:-2])
                            print(f"✓ City: {doctor_data['city']}, State: {doctor_data['state']}, ZIP: {doctor_data['zip_code']}")
                    elif line and not any(x in line for x in ['Attn:', 'Phone:']):
                        # Could be practice name or street
                        if doctor_data['practice_name'] == 'N/A':
                            doctor_data['practice_name'] = line
                            print(f"✓ Practice: {line}")
                        elif doctor_data['street'] == 'N/A':
                            doctor_data['street'] = line
                            print(f"✓ Street: {line}")
                
                # Extract license information from right cell
                right_lines = right_cell.split('\n')
                for line in right_lines:
                    line = line.strip()
                    if 'License Number:' in line:
                        doctor_data['license_number'] = line.replace('License Number:', '').strip()
                        print(f"✓ License Number: {doctor_data['license_number']}")
                    elif 'License Status:' in line:
                        doctor_data['license_status'] = line.replace('License Status:', '').strip()
                        print(f"✓ License Status: {doctor_data['license_status']}")
                    elif 'Licensed Date:' in line:
                        doctor_data['licensed_date'] = line.replace('Licensed Date:', '').strip()
                        print(f"✓ Licensed Date: {doctor_data['licensed_date']}")
                    elif 'License Renewed:' in line:
                        doctor_data['license_renewed'] = line.replace('License Renewed:', '').strip()
                        print(f"✓ License Renewed: {doctor_data['license_renewed']}")
                    elif 'Renew By' in line or 'Due to Renew By' in line:
                        # Handle both "Renew By:" and "Due to Renew By:"
                        value = line.split(':', 1)[-1].strip()
                        doctor_data['renew_by'] = value
                        print(f"✓ Renew By: {doctor_data['renew_by']}")
                    elif 'License Expires:' in line or 'Expires:' in line:
                        # Handle both formats
                        value = line.split(':', 1)[-1].strip()
                        doctor_data['license_expires'] = value
                        print(f"✓ License Expires: {doctor_data['license_expires']}")
        
    except Exception as e:
        print(f"! Error extracting general info: {e}")
        import traceback
        traceback.print_exc()
    
    # === EXTRACT EDUCATION AND TRAINING ===
    try:
        edu_table = driver.find_element(By.ID, "ContentPlaceHolder1_dtgEducation")
        edu_rows = edu_table.find_elements(By.TAG_NAME, "tr")
        
        print(f"✓ Found {len(edu_rows)} education rows")
        
        for row in edu_rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            
            if len(cells) >= 3:
                # Middle cell has the label, right cell has the value
                label_cell = cells[1].text.strip()
                value_cell = cells[2].text.strip()
                
                if 'Medical School:' in label_cell:
                    # Value cell contains school name, location, and graduation date
                    lines = value_cell.split('\n')
                    if len(lines) >= 1:
                        doctor_data['medical_school'] = lines[0].strip()
                        print(f"✓ Medical School: {doctor_data['medical_school']}")
                    if len(lines) >= 2:
                        doctor_data['medical_school_location'] = lines[1].strip()
                        print(f"✓ Medical School Location: {doctor_data['medical_school_location']}")
                
                elif 'Graduation Date:' in label_cell:
                    doctor_data['graduation_date'] = value_cell
                    print(f"✓ Graduation Date: {doctor_data['graduation_date']}")
                
                elif 'Internship:' in label_cell:
                    doctor_data['internship'] = value_cell.replace('\n', ' | ')
                    print(f"✓ Internship: {doctor_data['internship'][:80]}...")
                
                elif 'Residency:' in label_cell:
                    doctor_data['residency'] = value_cell.replace('\n', ' | ')
                    print(f"✓ Residency: {doctor_data['residency'][:80]}...")
                
                elif 'Fellowship:' in label_cell:
                    doctor_data['fellowship'] = value_cell.replace('\n', ' | ')
                    print(f"✓ Fellowship: {doctor_data['fellowship'][:80]}...")
                
                elif 'Area of Interest' in label_cell:
                    doctor_data['area_of_interest'] = value_cell
                    print(f"✓ Area of Interest: {doctor_data['area_of_interest']}")
        
    except Exception as e:
        print(f"! Could not find education section (may not exist for this profile)")
    
    # === EXTRACT BOARD ORDERS ===
    try:
        board_table = driver.find_element(By.ID, "ContentPlaceHolder1_dtgBoard")
        board_rows = board_table.find_elements(By.TAG_NAME, "tr")
        
        if board_rows:
            board_orders = []
            for row in board_rows:
                text = row.text.strip()
                if text and text != '':
                    board_orders.append(text)
            
            if board_orders:
                doctor_data['board_orders'] = ' | '.join(board_orders)
                print(f"✓ Board Orders: {doctor_data['board_orders'][:80]}...")
            else:
                doctor_data['board_orders'] = 'None'
                print(f"✓ Board Orders: None")
    except Exception as e:
        print(f"! Could not find board orders section")
    
    return doctor_data


# Save the data (APPEND MODE)
def save_data(doctor_data, json_file="azmd_collection.json", csv_file="azmd_collection.csv"):
    """
    Saves the extracted data to JSON and CSV files
    APPENDS new data instead of overwriting!
    """
    print("\nSaving data...")
    
    # === SAVE TO JSON (APPEND MODE) ===
    try:
        # Try to read existing data
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
                # Ensure it's a list
                if not isinstance(existing_data, list):
                    existing_data = [existing_data]
        except FileNotFoundError:
            # File doesn't exist yet, start fresh
            existing_data = []
        
        # Append new doctor
        existing_data.append(doctor_data)
        
        # Save back to file
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Appended to {json_file} (Total records: {len(existing_data)})")
    except Exception as e:
        print(f"✗ Error saving JSON: {e}")
    
    # === SAVE TO CSV (APPEND MODE) ===
    try:
        # Check if file exists to determine if we need headers
        import os
        file_exists = os.path.isfile(csv_file)
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=doctor_data.keys())
            
            # Write header only if file is new
            if not file_exists:
                writer.writeheader()
            
            # Append the new row
            writer.writerow(doctor_data)
        
        print(f"✓ Appended to {csv_file}")
    except Exception as e:
        print(f"✗ Error saving CSV: {e}")


# MAIN FUNCTION: Put it all together
def main():
    """
    Main function that runs the complete scraping workflow
    """
    print("=" * 60)
    print("ARIZONA DO BOARD - DOCTOR SCRAPER")
    print("Updated to handle actual HTML structure!")
    print("=" * 60)
    
    driver = None
    
    try:
        # Step 1: Setup
        driver = setup_browser()
        
        # Step 2: Navigate
        navigate_to_site(driver)
        
        # Step 3: Search (you can change these parameters!)
        search_success = search_for_doctor(driver, last_name="Smith", first_name="")
        
        if not search_success:
            print("\n⚠ Search failed. Opening page for manual inspection...")
            input("Press ENTER after inspecting the page...")
            return
        
        # Step 4: Process ALL results
        process_success = process_all_results(driver)
        
        if not process_success:
            print("\n⚠ Could not process results. Opening page for manual inspection...")
            input("Press ENTER after inspecting the page...")
            return
        
        print("\n" + "=" * 60)
        print("✓ SCRAPING COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print(f"\nCheck 'doctors_collection.json' and 'doctors_collection.csv' for results")
        
        # Pause to see the result
        input("\nPress ENTER to close browser...")
        
    except Exception as e:
        print(f"\n✗ An error occurred: {e}")
        import traceback
        traceback.print_exc()
        print("\nBrowser will stay open for inspection...")
        input("Press ENTER to close...")
        
    finally:
        # Always close the browser
        if driver:
            driver.quit()
            print("\n✓ Browser closed")


# Run the script
if __name__ == "__main__":
    main()