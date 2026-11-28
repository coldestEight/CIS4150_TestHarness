"""UI checks grounded in the supplied CampusWorkshops rendered DOM.

The application is freshly loaded by the test harness before each test.
Unknown promo-code rules and exact validation/confirmation messages are not
invented here; the checks use the visible labels, constraints and copy.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def visible(driver, test_id):
    return WebDriverWait(driver, 10).until(
        lambda d: next(
            (e for e in d.find_elements(By.CSS_SELECTOR, f'[data-testid="{test_id}"]')
             if e.is_displayed()),
            None,
        )
    )


def text_is(driver, test_id, expected):
    return WebDriverWait(driver, 10).until(
        lambda d: visible(d, test_id).text.strip() == expected
    )


def fill(driver, test_id, value):
    field = visible(driver, test_id)
    field.clear()
    field.send_keys(value)


def test_registration_form_is_visible(driver, url):
    assert visible(driver, "registration-form").is_displayed()
    assert driver.find_element(By.ID, "form-heading").text == "Workshop Registration"


def test_initial_name_and_email_are_empty(driver, url):
    assert visible(driver, "full-name").get_attribute("value") == ""
    assert visible(driver, "email").get_attribute("value") == ""


def test_default_workshop_and_available_seats(driver, url):
    assert Select(visible(driver, "workshop")).first_selected_option.get_attribute("value") == "python"
    assert text_is(driver, "seats-remaining", "8 seat(s) remaining for Python Basics")


def test_initial_price_and_quantity(driver, url):
    assert visible(driver, "unit-price").text == "$20.00"
    assert visible(driver, "quantity-summary").text == "1"
    assert visible(driver, "total-price").text == "$20.00"


def test_workshop_options_show_advertised_prices(driver, url):
    options = Select(visible(driver, "workshop")).options
    assert [(o.get_attribute("value"), o.text) for o in options] == [
        ("python", "Python Basics — $20.00"),
        ("web", "Web Development — $30.00"),
        ("ai", "Introduction to AI — $40.00"),
    ]


def test_name_and_email_accept_valid_values(driver, url):
    fill(driver, "full-name", "Alex Morgan")
    fill(driver, "email", "alex@example.com")
    assert visible(driver, "full-name").get_attribute("value") == "Alex Morgan"
    assert visible(driver, "email").get_attribute("value") == "alex@example.com"


def test_web_workshop_updates_seats_and_unit_price(driver, url):
    Select(visible(driver, "workshop")).select_by_value("web")
    assert text_is(driver, "seats-remaining", "4 seat(s) remaining for Web Development")
    assert text_is(driver, "unit-price", "$30.00")


def test_ai_workshop_updates_seats_and_unit_price(driver, url):
    Select(visible(driver, "workshop")).select_by_value("ai")
    assert text_is(driver, "seats-remaining", "6 seat(s) remaining for Introduction to AI")
    assert text_is(driver, "unit-price", "$40.00")


def test_minimum_one_ticket_costs_twenty_dollars(driver, url):
    fill(driver, "quantity", "1")
    assert text_is(driver, "quantity-summary", "1")
    assert text_is(driver, "total-price", "$20.00")


def test_maximum_five_tickets_cost_one_hundred_dollars(driver, url):
    fill(driver, "quantity", "5")
    assert text_is(driver, "quantity-summary", "5")
    assert text_is(driver, "total-price", "$100.00")


def test_zero_tickets_violates_declared_minimum(driver, url):
    fill(driver, "quantity", "0")
    quantity = visible(driver, "quantity")
    assert quantity.get_attribute("min") == "1"
    assert driver.execute_script("return arguments[0].validity.rangeUnderflow", quantity)


def test_student_discount_reduces_single_python_ticket_to_sixteen(driver, url):
    visible(driver, "student-discount").click()
    assert visible(driver, "student-discount").is_selected()
    assert text_is(driver, "total-price", "$16.00")  # $20 less advertised 20%.


def test_promo_field_is_optional_and_editable(driver, url):
    promo = visible(driver, "promo-code")
    assert promo.get_attribute("placeholder") == "SAVE10"
    assert not promo.get_attribute("required")
    fill(driver, "promo-code", "SAVE10")
    assert visible(driver, "promo-code").get_attribute("value") == "SAVE10"


def test_reset_restores_initial_form_state(driver, url):
    fill(driver, "full-name", "Alex Morgan")
    fill(driver, "quantity", "3")
    Select(visible(driver, "workshop")).select_by_value("web")
    visible(driver, "reset-demo").click()
    assert WebDriverWait(driver, 10).until(
        lambda d: visible(d, "full-name").get_attribute("value") == ""
        and visible(d, "quantity").get_attribute("value") == "1"
        and Select(visible(d, "workshop")).first_selected_option.get_attribute("value") == "python"
    )


def test_valid_registration_shows_demo_confirmation(driver, url):
    initial_page_text = driver.find_element(By.TAG_NAME, "body").text
    fill(driver, "full-name", "Alex Morgan")
    fill(driver, "email", "alex@example.com")
    visible(driver, "register-button").click()
    # Intro promises an instant demo confirmation, but supplies no markup or
    # exact success message; check only for the advertised concept.
    assert WebDriverWait(driver, 10).until(
        lambda d: "confirmation" in d.find_element(By.TAG_NAME, "body").text.lower()
        and d.find_element(By.TAG_NAME, "body").text != initial_page_text
    )

