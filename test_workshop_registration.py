"""UI tests for CampusWorkshops, using externally provided driver and url.

Locators use visible text, placeholders and standard form controls rather
than undocumented IDs or React-specific attributes. The live DOM has not
been supplied, so these locators require verification against the app.
"""

import re
from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


TIMEOUT = 10


def control(driver, locator):
    return WebDriverWait(driver, TIMEOUT).until(
        EC.element_to_be_clickable(locator)
    )


def visible_text(driver):
    return driver.find_element(By.TAG_NAME, "body").text


def wait_for(driver, condition):
    return WebDriverWait(driver, TIMEOUT).until(condition)


def button(driver, text):
    return control(driver, (By.XPATH, f"//button[contains(normalize-space(.), '{text}')]"))


def name_field(driver):
    return control(driver, (By.CSS_SELECTOR, 'input[placeholder="Alex Morgan"]'))


def email_field(driver):
    return control(driver, (By.CSS_SELECTOR, 'input[placeholder="alex@example.com"]'))


def tickets(driver):
    return control(driver, (By.CSS_SELECTOR, 'input[type="number"]'))


def promo(driver):
    return control(driver, (By.CSS_SELECTOR, 'input[placeholder="SAVE10"]'))


def student(driver):
    return control(driver, (By.CSS_SELECTOR, 'input[type="checkbox"]'))


def replace_value(element, value):
    element.clear()
    if value != "":
        element.send_keys(str(value))


def choose_workshop(driver, name):
    dropdown = Select(control(driver, (By.TAG_NAME, "select")))
    option = next(option for option in dropdown.options if name in option.text)
    dropdown.select_by_visible_text(option.text)


def total(driver):
    # Read the displayed Total, not the workshop card or price per ticket.
    match = re.search(r"\bTotal\s*\$([\d,]+\.\d{2})", visible_text(driver))
    return Decimal(match.group(1).replace(",", "")) if match else None


def expect_total(driver, amount):
    expected = Decimal(amount)
    assert wait_for(driver, lambda d: total(d) == expected)


def remaining(driver, workshop):
    match = re.search(
        rf"(\d+)\s+seat\(s\) remaining for {re.escape(workshop)}",
        visible_text(driver),
    )
    return int(match.group(1)) if match else None


def expect_seats(driver, workshop, count):
    assert wait_for(driver, lambda d: remaining(d, workshop) == count)


def fill_contact(driver, name="Alex Morgan", email="alex@example.com"):
    replace_value(name_field(driver), name)
    replace_value(email_field(driver), email)


def submit(driver):
    button(driver, "Complete Registration").click()


def assert_not_registered(driver, workshop="Python Basics", seats=8):
    # Check the observable inventory rather than guessing error wording.
    # This is a synchronous, in-memory demo; no backend response is expected.
    assert remaining(driver, workshop) == seats


def test_initial_workshops_and_prices(driver, url):
    text = wait_for(driver, lambda d: visible_text(d) if "Order summary" in visible_text(d) else False)
    for name, price, seats in (
        ("Python Basics", "$20.00", 8),
        ("Web Development", "$30.00", 4),
        ("Introduction to AI", "$40.00", 6),
    ):
        assert re.search(rf"{re.escape(name)}\s+[^\n]*{seats} seats left\s+{re.escape(price)}", text)
    expect_total(driver, "20.00")


def test_web_development_price_and_availability(driver, url):
    choose_workshop(driver, "Web Development")
    expect_total(driver, "30.00")
    expect_seats(driver, "Web Development", 4)


def test_ai_workshop_price_and_availability(driver, url):
    choose_workshop(driver, "Introduction to AI")
    expect_total(driver, "40.00")
    expect_seats(driver, "Introduction to AI", 6)


def test_minimum_one_ticket_price(driver, url):
    replace_value(tickets(driver), 1)
    expect_total(driver, "20.00")


def test_maximum_five_tickets_price(driver, url):
    replace_value(tickets(driver), 5)
    expect_total(driver, "100.00")


def test_student_discount_twenty_percent(driver, url):
    student(driver).click()
    assert student(driver).is_selected()
    expect_total(driver, "16.00")


def test_student_discount_multiple_tickets(driver, url):
    choose_workshop(driver, "Introduction to AI")
    replace_value(tickets(driver), 3)
    student(driver).click()
    expect_total(driver, "96.00")


def test_removing_student_discount_restores_total(driver, url):
    student(driver).click()
    expect_total(driver, "16.00")
    student(driver).click()
    expect_total(driver, "20.00")


def test_optional_promo_code_blank(driver, url):
    # No promo validity or percentage is documented. Verify the optional
    # blank-code case instead of assuming what SAVE10 does.
    assert promo(driver).get_attribute("value") == ""
    assert re.search(r"Promo discount\s+None", visible_text(driver))
    fill_contact(driver)
    submit(driver)
    expect_seats(driver, "Python Basics", 7)


def test_missing_required_name_blocks_registration(driver, url):
    fill_contact(driver, name="")
    submit(driver)
    assert_not_registered(driver)


def test_missing_required_email_blocks_registration(driver, url):
    fill_contact(driver, email="")
    submit(driver)
    assert_not_registered(driver)


def test_zero_tickets_blocks_registration(driver, url):
    fill_contact(driver)
    replace_value(tickets(driver), 0)
    submit(driver)
    assert_not_registered(driver)
    # A zero-seat deduction alone cannot prove rejection; also verify
    # the invalid value was rejected, corrected, or marked invalid.
    field = tickets(driver)
    assert (field.get_attribute("value") != "0" or
            not driver.execute_script("return arguments[0].validity.valid", field) or
            field.get_attribute("aria-invalid") == "true")


def test_six_tickets_exceeds_maximum(driver, url):
    fill_contact(driver)
    replace_value(tickets(driver), 6)
    submit(driver)
    # Input may be constrained to the allowed range instead of rejected.
    assert remaining(driver, "Python Basics") != 2


def test_request_exceeding_available_seats(driver, url):
    fill_contact(driver)
    choose_workshop(driver, "Web Development")
    replace_value(tickets(driver), 5)
    submit(driver)
    assert remaining(driver, "Web Development") == 4


def test_successful_registration_and_reset(driver, url):
    fill_contact(driver)
    replace_value(tickets(driver), 2)
    submit(driver)
    # Inventory change is the observable success criterion; confirmation
    # wording and markup are not supplied.
    expect_seats(driver, "Python Basics", 6)
    button(driver, "Reset demo").click()
    expect_seats(driver, "Python Basics", 8)
    expect_total(driver, "20.00")
