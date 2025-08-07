from robocorp.tasks import task
from robocorp import browser

from RPA.HTTP import HTTP
from RPA.Tables import Tables
from RPA.PDF import PDF
from RPA.Archive import Archive

import os

@task
def order_robots_from_RobotSpareBin():
    """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screeenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """
    download_csv_file()
    orders = get_orders()
    open_robot_order_website()
    place_orders(orders)
    archive_receipts()

def download_csv_file():
    """Downloads csv file from the given URL"""
    http = HTTP()
    http.download(url="https://robotsparebinindustries.com/orders.csv", overwrite=True)

def get_orders():
    """Reads CSV as table"""
    library = Tables()
    orders = library.read_table_from_csv("orders.csv",
        columns=["Order number", "Head", "Body", "Legs", "Address"]
    )
    return orders

def open_robot_order_website():
    """Navigates to the given URL"""
    browser.goto("https://robotsparebinindustries.com/#/robot-order")

def give_rights():
    """Gives rights to the robot spare bin"""
    page = browser.page()
    #page.wait_for_selector("button:text('OK')", timeout=2000)
    #page.click('//button[@class="btn btn-dark"][OK]')
    page.click("button:text('OK')")

def fill_in_form(row):
    page = browser.page()
    page.select_option("#head", str(row["Head"]))
    page.click(f'input[type="radio"][name="body"][value="{row["Body"]}"]')
    #page.screenshot(path="before_legs.png")
    page.fill('//input[@placeholder="Enter the part number for the legs"]', str(row["Legs"]))
    page.fill('//input[@placeholder="Shipping address"]', str(row["Address"]))
    page.click("button:text('Preview')")
    page.click("button:text('Order')")
    while page.is_visible('//*[@class="alert alert-danger"][@role="alert"]'):
        page.click("button:text('Order')")

def save_receipt_as_pdf(order_number):
    """Saves the order as screenshot"""
    page = browser.page()
    pdf = PDF()
    output_folder = "output/receipts"
    png_path = f"{output_folder}/receipt_{order_number}.png"
    element = page.locator('//*[@id="receipt"]')
    element.screenshot(path=png_path)

    list_of_files = [png_path]
    pdf.add_files_to_pdf(
        files= list_of_files,
        target_document=f"{output_folder}/{order_number}.pdf",
        append=False
    )

def save_screenshot_of_ordered_robot(order_number):
    """Saves the screenshot of the ordered robot"""
    page = browser.page()
    output_folder = "output/robots"
    robot_path = f"{output_folder}/robot_{order_number}.png"
    element = page.locator('//*[@id="robot-preview-image"]')
    element.screenshot(path=robot_path)

def embed_robot_to_receipt(order_number):
    """Embeds the screenshot of the ordered robot to the PDF receipt"""
    page = browser.page()
    pdf = PDF()
    receipt_path = f"output/receipts/{order_number}.pdf"
    robot_path = f"output/robots/robot_{order_number}.png"
    output_folder= "output/receipts"

    list_of_files = [
        receipt_path, 
        robot_path
    ]
    pdf.add_files_to_pdf(
        files=list_of_files,
        target_document=f"{output_folder}/{order_number}.pdf",
    )

def archive_receipts():
    """Creates ZIP archive of the receipts"""
    lib = Archive()

    lib.archive_folder_with_zip(
        folder="output/receipts",
        archive_name="output/receipts.zip"
    )



def place_orders(orders):
    """Places orders for robots based on the CSV data"""
    page = browser.page()
    
    for row in orders:
        give_rights()
        fill_in_form(row)    
        save_receipt_as_pdf(row["Order number"])   
        save_screenshot_of_ordered_robot(row["Order number"])
        embed_robot_to_receipt(row["Order number"])
        page.click("button:text('Order another robot')")
        page.wait_for_timeout(1000)

