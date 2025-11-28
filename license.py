"""
Arizona Osteopathic Medical Board - Doctor Finder
LICENSE NUMBER SEARCH VERSION
Scrapes doctor profiles by license number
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


def search_by_license(driver, license_number, search_type="MD"):
    """
    Search by license number
    
    Args:
        driver: Browser driver
        license_number: The license number to search for
        search_type: "MD" for Medical Doctor or "PA" for Physician Assistant
    """
    print(f"\nSearching by license number...")
    print(f"  Type: {search_type}")
    print(f"  License Number: {license_number}")
    
    try:
        # Wait for page to be fully loaded
        wait = WebDriverWait(driver, 15)
        
        # Step 1: Select doctor type (MD or PA) for LICENSE search
        if search_type.upper() == "MD":
            radio_button = wait.until(
                EC.element_to_be_clickable((By.ID, "ContentPlaceHolder1_rbLicense1"))
            )
            radio_button.click()
            print("✓ Selected Medical Doctor (MD)")
        else:
            radio_button = wait.until(
                EC.element_to_be_clickable((By.ID, "ContentPlaceHolder1_rbLicense3"))
            )
            radio_button.click()
            print("✓ Selected Physician Assistant (PA)")
        
        time.sleep(0.5)
        
        # Step 2: Enter License Number
        license_field = wait.until(
            EC.presence_of_element_located((By.ID, "ContentPlaceHolder1_txtLicNum"))
        )
        license_field.clear()
        license_field.send_keys(license_number)
        print(f"✓ Entered license number: {license_number}")
        time.sleep(0.5)
        
        # Step 3: Click License Number Search button
        submit_button = wait.until(
            EC.element_to_be_clickable((By.ID, "ContentPlaceHolder1_btnLicense"))
        )
        submit_button.click()
        print("✓ Search submitted!")
        
        # Wait for results page to load
        time.sleep(3)
        
        # Check for "No doctors found" error
        try:
            error_field = driver.find_element(By.ID, "ContentPlaceHolder1_txtErrorLicense")
            error_text = error_field.get_attribute('value')
            if error_text and "No doctors found" in error_text:
                print(f"✗ No doctor found with license number: {license_number}")
                return False
        except:
            pass
        
        return True
        
    except Exception as e:
        print(f"✗ Error during search: {e}")
        import traceback
        traceback.print_exc()
        return False


# Count how many results are in the table
def count_results(driver):
    """
    Count how many results are in the table
    """
    try:
        # The table has an ID: ContentPlaceHolder1_dtgList
        rows = driver.find_elements(By.CSS_SELECTOR, "#ContentPlaceHolder1_dtgList tbody tr")
        
        # Filter out header row - data rows have "Show Profile" link
        data_rows = [row for row in rows if len(row.find_elements(By.TAG_NAME, "a")) > 0]
        return len(data_rows)
    except Exception as e:
        print(f"! Error counting results: {e}")
        return 0


# Process all search results
def process_all_results(driver):
    """
    Click through all results, extract data, and save each one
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


# Extract doctor information
def extract_doctor_data(driver):
    """
    Extracts information from the doctor's profile page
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
    
    # Wait for profile to load
    try:
        wait = WebDriverWait(driver, 15)
        wait.until(
            EC.presence_of_element_located((By.ID, "ContentPlaceHolder1_mainContent"))
        )
        print("✓ Profile page loaded")
        time.sleep(2)
        
        # Try to find the general info table
        try:
            table = driver.find_element(By.ID, "ContentPlaceHolder1_dtgGeneral")
            print("✓ Found general info table")
        except:
            print("! Could not find ContentPlaceHolder1_dtgGeneral table")
            return doctor_data
            
        rows = table.find_elements(By.TAG_NAME, "tr")
        print(f"✓ Found {len(rows)} rows in profile table")
        
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            
            if len(cells) >= 2:
                left_cell = cells[0].text
                right_cell = cells[1].text
                
                # Extract name
                try:
                    name_span = cells[0].find_element(By.ID, "ContentPlaceHolder1_dtgGeneral_lblLeftColumnEntName_0")
                    doctor_data['name'] = name_span.text.strip()
                    print(f"✓ Name: {doctor_data['name']}")
                except:
                    left_lines = left_cell.split('\n')
                    if left_lines:
                        doctor_data['name'] = left_lines[0].strip()
                        print(f"✓ Name (fallback): {doctor_data['name']}")
                
                # Extract address
                try:
                    addr_span = cells[0].find_element(By.ID, "ContentPlaceHolder1_dtgGeneral_lblLeftColumnPracAddr_0")
                    addr_text = addr_span.text
                    address_lines = [line.strip() for line in addr_text.split('\n') if line.strip()]
                except:
                    left_lines = left_cell.split('\n')
                    address_lines = [line.strip() for line in left_lines[1:] if line.strip()]
                
                # Parse address lines
                for line in address_lines:
                    if 'Phone:' in line:
                        doctor_data['phone'] = line.replace('Phone:', '').strip()
                        print(f"✓ Phone: {doctor_data['phone']}")
                    elif any(state in line for state in [' AZ ', ' CA ', ' NY ', ' TX ', ' MN ', ' FL ', ' IL ', ' OH ', ' WA ', ' CO ']):
                        parts = line.split()
                        if len(parts) >= 3:
                            doctor_data['zip_code'] = parts[-1]
                            doctor_data['state'] = parts[-2]
                            doctor_data['city'] = ' '.join(parts[:-2])
                            print(f"✓ City: {doctor_data['city']}, State: {doctor_data['state']}, ZIP: {doctor_data['zip_code']}")
                    elif line and not any(x in line for x in ['Attn:', 'Phone:']):
                        if doctor_data['practice_name'] == 'N/A':
                            doctor_data['practice_name'] = line
                            print(f"✓ Practice: {line}")
                        elif doctor_data['street'] == 'N/A':
                            doctor_data['street'] = line
                            print(f"✓ Street: {line}")
                
                # Extract license information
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
                        value = line.split(':', 1)[-1].strip()
                        doctor_data['renew_by'] = value
                        print(f"✓ Renew By: {doctor_data['renew_by']}")
                    elif 'License Expires:' in line or 'Expires:' in line:
                        value = line.split(':', 1)[-1].strip()
                        doctor_data['license_expires'] = value
                        print(f"✓ License Expires: {doctor_data['license_expires']}")
        
    except Exception as e:
        print(f"! Error extracting general info: {e}")
        import traceback
        traceback.print_exc()
    
    # Extract education and training
    try:
        edu_table = driver.find_element(By.ID, "ContentPlaceHolder1_dtgEducation")
        edu_rows = edu_table.find_elements(By.TAG_NAME, "tr")
        print(f"✓ Found {len(edu_rows)} education rows")
        
        for row in edu_rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            
            if len(cells) >= 3:
                label_cell = cells[1].text.strip()
                value_cell = cells[2].text.strip()
                
                if 'Medical School:' in label_cell:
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
    except:
        print(f"! Could not find education section")
    
    # Extract board orders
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
    except:
        print(f"! Could not find board orders section")
    
    return doctor_data


# Save the data
def save_data(doctor_data, json_file="azmd_license_collection.json", csv_file="azmd_license_collection.csv"):
    """
    Saves the extracted data to JSON and CSV files (APPEND MODE)
    """
    print("\nSaving data...")
    
    # Save to JSON
    try:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
                if not isinstance(existing_data, list):
                    existing_data = [existing_data]
        except FileNotFoundError:
            existing_data = []
        
        existing_data.append(doctor_data)
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Appended to {json_file} (Total records: {len(existing_data)})")
    except Exception as e:
        print(f"✗ Error saving JSON: {e}")
    
    # Save to CSV
    try:
        import os
        file_exists = os.path.isfile(csv_file)
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=doctor_data.keys())
            
            if not file_exists:
                writer.writeheader()
            
            writer.writerow(doctor_data)
        
        print(f"✓ Appended to {csv_file}")
    except Exception as e:
        print(f"✗ Error saving CSV: {e}")


# Process multiple license numbers from a list
def process_license_list(driver, license_numbers, search_type="MD"):
    """
    Process a list of license numbers
    
    Args:
        driver: Browser driver
        license_numbers: List of license numbers to search
        search_type: "MD" or "PA"
    """
    total = len(license_numbers)
    successful = 0
    failed = 0
    
    print(f"\n{'='*60}")
    print(f"PROCESSING {total} LICENSE NUMBERS")
    print(f"{'='*60}")
    
    for idx, license_num in enumerate(license_numbers, 1):
        print(f"\n{'='*60}")
        print(f"LICENSE {idx} of {total}: {license_num}")
        print(f"{'='*60}")
        
        # Navigate back to search page for each new search
        navigate_to_site(driver)
        
        # Search by license
        search_success = search_by_license(driver, license_num, search_type)
        
        if not search_success:
            print(f"✗ Failed to find license: {license_num}")
            failed += 1
            continue
        
        # Process results
        process_success = process_all_results(driver)
        
        if process_success:
            successful += 1
            print(f"✓ Successfully processed license: {license_num}")
        else:
            failed += 1
            print(f"✗ Failed to process license: {license_num}")
    
    print(f"\n{'='*60}")
    print(f"SUMMARY")
    print(f"{'='*60}")
    print(f"Total: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"{'='*60}")


# MAIN FUNCTION
def main():
    """
    Main function that runs the license number search workflow
    """
    print("=" * 60)
    print("ARIZONA MEDICAL BOARD - LICENSE NUMBER SCRAPER")
    print("=" * 60)
    
    driver = None
    
    try:
        # Step 1: Setup
        driver = setup_browser()
        
        # ===== OPTION 1: Search single license =====
        # Uncomment these lines to search a single license number:
        """
        navigate_to_site(driver)
        search_success = search_by_license(driver, "51023", search_type="MD")
        
        if search_success:
            process_all_results(driver)
        """
        
        # ===== OPTION 2: Search multiple licenses from a list =====
        # Add your license numbers here:
        license_numbers = [
            "51023",
            "005331",
            "12345",
            # Add more license numbers here...
        ]
        
        process_license_list(driver, license_numbers, search_type="MD")
        
        print("\n" + "=" * 60)
        print("✓ SCRAPING COMPLETED!")
        print("=" * 60)
        print(f"\nCheck 'azmd_license_collection.json' and 'azmd_license_collection.csv' for results")
        
        input("\nPress ENTER to close browser...")
        
    except Exception as e:
        print(f"\n✗ An error occurred: {e}")
        import traceback
        traceback.print_exc()
        print("\nBrowser will stay open for inspection...")
        input("Press ENTER to close...")
        
    finally:
        if driver:
            driver.quit()
            print("\n✓ Browser closed")


# Run the script
if __name__ == "__main__":
    main()