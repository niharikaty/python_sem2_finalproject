# Parking Management System
# Submitted by - Niharika Tyagi
# SAP - 590022720
# Batch - 1

import os
import datetime
import numpy as np
import pandas as pd

# the file where all parking data is saved
DATA_FILE = "parking.txt"

# parking charges (per hour)
CAR_RATE = 50     # rs 50 per hour for car
BIKE_RATE = 20    # rs 20 per hour for bike



# load and save data from/to parking.txt

def load_data():
    # reads all records from the file
    # returns empty list if file doesnt exist or has no data

    # first check if file even exists
    if not os.path.exists(DATA_FILE):
        return []

    # try reading the file
    try:
        df = pd.read_csv(DATA_FILE, header=None)
    except pd.errors.EmptyDataError:
        # file is empty - totally fine, just return empty list
        return []
    except Exception as e:
        print("Couldn't read data file:", e)
        return []

    try:
        # check columns
        if df.shape[1] != 5:
            print("Warning: data file looks corrupted. Starting fresh.")
            return []

        # replace NaN with "None" string - pandas reads empty cells as NaN
        df = df.fillna("None")

        # convert to list and make everything a string
        records = df.values.tolist()
        records = [[str(col).strip() for col in row] for row in records]

        return records

    except Exception as e:
        print("Error processing data:", e)
        return []

def save_data(records):
    # saves all records back to the file
    try:
        if len(records) == 0:
            # if no records, just clear the file
            open(DATA_FILE, "w").close()
            return

        df = pd.DataFrame(records)
        df.to_csv(DATA_FILE, index=False, header=False)

    except Exception as e:
        print("Error while saving data:", e)



# adds new vehicle record with entry time

def vehicle_entry():
    print("\n========== VEHICLE ENTRY ==========")

    try:
        records = load_data()

        vnum = input("Enter vehicle number (e.g. UK07AB1234): ").strip().upper()

        if vnum == "":
            print("Vehicle number cannot be blank!")
            return

        # check if this vehicle is already parked
        for r in records:
            if str(r[1]) == vnum and str(r[4]) == "None":
                print(f"This vehicle ({vnum}) is already parked! Please check again.")
                return

        vtype = input("Vehicle type - car or bike: ").strip().lower()

        if vtype not in ["car", "bike"]:
            print("Invalid type entered. Only 'car' or 'bike' is accepted.")
            return

        # generate new unique ID using numpy
        if len(records) == 0:
            new_id = 1
        else:
            # using numpy to get max id
            all_ids = np.array([int(r[0]) for r in records])
            new_id = int(np.max(all_ids)) + 1

        # storing entry time as string (DD-MM-YYYY HH:MM format)
        entry_time = datetime.datetime.now().strftime("%d-%m-%Y %H:%M")

        new_record = [str(new_id), vnum, vtype, entry_time, "None"]
        records.append(new_record)
        save_data(records)

        print(f"\nVehicle parked successfully!")
        print(f"Parking ID  : {new_id}")
        print(f"Vehicle No  : {vnum}")
        print(f"Type        : {vtype}")
        print(f"Entry Time  : {entry_time}")
        print(f"Rate        : Rs {CAR_RATE}/hr" if vtype == "car" else f"Rate        : Rs {BIKE_RATE}/hr")

    except ValueError:
        print("Something went wrong - please enter valid details.")
    except Exception as e:
        print("Error during vehicle entry:", e)



# records exit time and calculates parking fee


def vehicle_exit():
    print("\n========== VEHICLE EXIT ==========")

    try:
        records = load_data()

        if len(records) == 0:
            print("No records found.")
            return

        vid = input("Enter Parking ID: ").strip()

        found = False

        for i in range(len(records)):
            r = records[i]

            if str(r[0]) == vid and str(r[4]) == "None":
                found = True

                entry_dt = datetime.datetime.strptime(str(r[3]), "%d-%m-%Y %H:%M")
                exit_dt = datetime.datetime.now()

                # calculate how long the vehicle was parked
                duration = exit_dt - entry_dt
                total_minutes = duration.total_seconds() / 60

                # minimum 1 hour charge
                total_hours = total_minutes / 60
                if total_hours < 1:
                    total_hours = 1

                # round up to next hour if there are extra minutes
                hours_charged = int(total_hours)
                if total_hours % 1 != 0:
                    hours_charged += 1

                rate = CAR_RATE if str(r[2]) == "car" else BIKE_RATE
                amount = hours_charged * rate

                # update exit time
                records[i][4] = exit_dt.strftime("%d-%m-%Y %H:%M")
                save_data(records)

                print(f"\nVehicle Exit Successful!")
                print(f"Vehicle No  : {r[1]}")
                print(f"Type        : {r[2]}")
                print(f"Entry Time  : {r[3]}")
                print(f"Exit Time   : {records[i][4]}")
                print(f"Hours       : {hours_charged} hr(s)")
                print(f"Amount Due  : Rs {amount}")
                return

        if not found:
            print("No active vehicle found with that ID. Please check again.")

    except ValueError:
        print("Invalid input. Please try again.")
    except Exception as e:
        print("Error during exit:", e)


# shows active vehicles and full history

def view_active_vehicles():
    print("\n========== CURRENTLY PARKED VEHICLES ==========")

    try:
        records = load_data()

        active = []
        for r in records:
            if str(r[4]) == "None":
                active.append(r)

        if len(active) == 0:
            print("No vehicles currently parked.")
            return

        df = pd.DataFrame(active, columns=["ID", "Vehicle No", "Type", "Entry Time", "Exit Time"])
        df = df.drop(columns=["Exit Time"])  # no need to show exit time here

        print(df.to_string(index=False))
        print(f"\nTotal vehicles parked right now: {len(active)}")

    except Exception as e:
        print("Error viewing active vehicles:", e)


def view_full_history():
    print("\n========== FULL PARKING HISTORY ==========")

    try:
        records = load_data()

        if len(records) == 0:
            print("No records found.")
            return

        df = pd.DataFrame(records, columns=["ID", "Vehicle No", "Type", "Entry Time", "Exit Time"])
        print(df.to_string(index=False))

        # numpy to count active vs exited
        total = len(records)
        still_parked = sum(1 for r in records if str(r[4]) == "None")
        exited = total - still_parked

        print(f"\nTotal Records : {total}")
        print(f"Still Parked  : {still_parked}")
        print(f"Exited        : {exited}")

    except Exception as e:
        print("Error viewing history:", e)


# search vehicle by vehicle number

def search_vehicle():
    print("\n========== SEARCH VEHICLE ==========")

    try:
        vnum = input("Enter vehicle number to search: ").strip().upper()

        if vnum == "":
            print("Please enter a vehicle number.")
            return

        records = load_data()
        results = []

        for r in records:
            if str(r[1]) == vnum:
                results.append(r)

        if len(results) == 0:
            print(f"No record found for vehicle: {vnum}")
        else:
            df = pd.DataFrame(results, columns=["ID", "Vehicle No", "Type", "Entry Time", "Exit Time"])
            print(df.to_string(index=False))
            print(f"\nTotal records found: {len(results)}")

    except Exception as e:
        print("Search error:", e)


# calculates and shows total earnings

def total_earnings():
    print("\n========== EARNINGS REPORT ==========")

    try:
        records = load_data()

        if len(records) == 0:
            print("No data to calculate earnings.")
            return

        total = 0
        car_total = 0
        bike_total = 0
        completed = 0

        earning_list = []  

        for r in records:
            if str(r[4]) != "None":
                try:
                    entry_dt = datetime.datetime.strptime(str(r[3]), "%d-%m-%Y %H:%M")
                    exit_dt = datetime.datetime.strptime(str(r[4]), "%d-%m-%Y %H:%M")

                    mins = (exit_dt - entry_dt).total_seconds() / 60
                    hrs = mins / 60
                    if hrs < 1:
                        hrs = 1

                    hrs = int(hrs)
                    if hrs % 1 != 0:
                        hrs += 1
                    rate = CAR_RATE if str(r[2]) == "car" else BIKE_RATE
                    amount = hrs * rate

                    earning_list.append(amount)
                    total += amount
                    completed += 1

                    if str(r[2]) == "car":
                        car_total += amount
                    else:
                        bike_total += amount

                except:
                    # skip if date format is messed up for some record
                    continue

        if completed == 0:
            print("No completed transactions yet.")
            return

        arr = np.array(earning_list)

        print(f"Completed Transactions : {completed}")
        print(f"Car Earnings           : Rs {car_total}")
        print(f"Bike Earnings          : Rs {bike_total}")
        print(f"Total Earnings         : Rs {int(np.sum(arr))}")
        print(f"Average per vehicle    : Rs {round(np.mean(arr), 2)}")
        print(f"Highest single charge  : Rs {int(np.max(arr))}")

    except Exception as e:
        print("Error calculating earnings:", e)



# deletes a record by ID

def delete_record():
    print("\n========== DELETE RECORD ==========")

    try:
        records = load_data()

        if len(records) == 0:
            print("No records to delete.")
            return

        vid = input("Enter Parking ID to delete: ").strip()

        new_records = []
        found = False

        for r in records:
            if str(r[0]) == vid:
                found = True
              
                if str(r[4]) == "None":
                    confirm = input(f"Vehicle {r[1]} is currently parked. Still delete? (yes/no): ").strip().lower()
                    if confirm != "yes":
                        print("Delete cancelled.")
                        return
            else:
                new_records.append(r)

        if not found:
            print("No record found with that ID.")
            return

        save_data(new_records)
        print(f"Record with ID {vid} deleted successfully.")

    except Exception as e:
        print("Error deleting record:", e)


# MENU + MAIN

def show_menu():
    print("=" * 42)
    print("      PARKING MANAGEMENT SYSTEM")
    print("      Made by: Niharika Tyagi")
    print("=" * 42)
    print("  1. Vehicle Entry")
    print("  2. Vehicle Exit")
    print("  3. View Active Vehicles")
    print("  4. View Full History")
    print("  5. Search Vehicle")
    print("  6. Total Earnings Report")
    print("  7. Delete Record")
    print("  8. Exit Program")
    print("=" * 42)


def main():
    print("\nWelcome to Parking Management System!")

    while True:
        show_menu()

        choice = input("Enter your choice (1-8): ").strip()

        if choice == "1":
            vehicle_entry()

        elif choice == "2":
            vehicle_exit()

        elif choice == "3":
            view_active_vehicles()

        elif choice == "4":
            view_full_history()

        elif choice == "5":
            search_vehicle()

        elif choice == "6":
            total_earnings()

        elif choice == "7":
            delete_record()

        elif choice == "8":
            print("\nThank you! Exiting the system. Goodbye :)")
            break

        else:
            print("Wrong choice! Please enter a number from 1 to 8.")


# start the program
main()