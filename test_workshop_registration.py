"""Selenium UI tests for the in-memory CampusWorkshops registration app.

The test runner supplies a fresh Chrome driver/page and the application URL to
 each test. No test relies on another test's state.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


TIMEOUT = 10


def visible(driver, selector):
    """Wait for a CSS-selected element to be visible."""
    return WebDriverWait(driver, TIMEOUT).until(
        lambda d: (element if (element := d.find_element(By.CSS_SELECTOR, selector)).is_displayed() else False)
    )


def text_is(driver, selector, expected):
    """Wait for an element's rendered text to equal the expected value."""
    return WebDriverWait(driver, TIMEOUT).until(
        lambda d: d.find_element(By.CSS_SELECTOR, selector).text.strip() == expected
    )


def set_field(driver, test_id, value):
    element = visible(driver, f'[data-testid="{test_id}"]')
    element.clear()
    element.send_keys(value)


def choose_workshop(driver, workshop_id):
    Select(visible(driver, '[data-testid="workshop"]')).select_by_value(workshop_id)


def submit(driver):
    visible(driver, '[data-testid="register-button"]').click()


def fill_valid_details(driver):
    set_field(driver, 'full-name', 'Alex Morgan')
    set_field(driver, 'email', 'alex@example.com')


def test_initial_defaults_and_python_price(driver, url):
    assert visible(driver, '[data-testid="workshop"]').get_attribute('value') == 'python'
    assert visible(driver, '[data-testid="quantity"]').get_attribute('value') == '1'
    assert text_is(driver, '[data-testid="unit-price"]', '$20.00')
    assert text_is(driver, '[data-testid="total-price"]', '$20.00')
    assert text_is(driver, '[data-testid="seats-remaining"]', '8 seat(s) remaining for Python Basics')


def test_empty_name_and_email_show_required_errors(driver, url):
    submit(driver)
    assert text_is(driver, '#name-error', 'Enter your full name (at least 2 characters).')
    assert text_is(driver, '#email-error', 'Enter a valid email address.')
    assert text_is(driver, '[data-testid="form-warning"]', 'Please correct the highlighted fields.')


def test_one_character_name_rejected(driver, url):
    set_field(driver, 'full-name', 'A')
    set_field(driver, 'email', 'alex@example.com')
    submit(driver)
    assert text_is(driver, '#name-error', 'Enter your full name (at least 2 characters).')
    assert visible(driver, '[data-testid="full-name"]').get_attribute('aria-invalid') == 'true'


def test_two_character_name_accepted(driver, url):
    set_field(driver, 'full-name', 'Al')
    set_field(driver, 'email', 'al@example.com')
    submit(driver)
    assert 'Al: 1 ticket(s) for Python Basics. Total: $20.00.' in visible(driver, '#confirmation').text


def test_invalid_email_rejected(driver, url):
    set_field(driver, 'full-name', 'Alex Morgan')
    set_field(driver, 'email', 'alex-at-example.com')
    submit(driver)
    assert text_is(driver, '#email-error', 'Enter a valid email address.')
    assert visible(driver, '[data-testid="email"]').get_attribute('aria-invalid') == 'true'


def test_zero_tickets_rejected(driver, url):
    fill_valid_details(driver)
    set_field(driver, 'quantity', '0')
    submit(driver)
    assert text_is(driver, '#quantity-error', 'Choose between 1 and 5 tickets.')
    assert text_is(driver, '[data-testid="total-price"]', '$0.00')


def test_six_tickets_rejected_at_upper_boundary(driver, url):
    fill_valid_details(driver)
    set_field(driver, 'quantity', '6')
    submit(driver)
    assert text_is(driver, '#quantity-error', 'Choose between 1 and 5 tickets.')
    assert visible(driver, '[data-testid="quantity"]').get_attribute('aria-invalid') == 'true'


def test_fractional_tickets_rejected(driver, url):
    fill_valid_details(driver)
    set_field(driver, 'quantity', '1.5')
    submit(driver)
    assert text_is(driver, '#quantity-error', 'Choose between 1 and 5 tickets.')
    assert text_is(driver, '[data-testid="total-price"]', '$0.00')


def test_five_tickets_price_at_allowed_maximum(driver, url):
    set_field(driver, 'quantity', '5')
    assert text_is(driver, '[data-testid="quantity-summary"]', '5')
    assert text_is(driver, '[data-testid="total-price"]', '$100.00')


def test_switching_workshops_updates_prices_and_seats(driver, url):
    choose_workshop(driver, 'web')
    assert text_is(driver, '[data-testid="unit-price"]', '$30.00')
    assert text_is(driver, '[data-testid="seats-remaining"]', '4 seat(s) remaining for Web Development')
    choose_workshop(driver, 'ai')
    assert text_is(driver, '[data-testid="unit-price"]', '$40.00')
    assert text_is(driver, '[data-testid="total-price"]', '$40.00')
    assert text_is(driver, '[data-testid="seats-remaining"]', '6 seat(s) remaining for Introduction to AI')


def test_student_discount_reduces_total_by_twenty_percent(driver, url):
    visible(driver, '[data-testid="student-discount"]').click()
    assert text_is(driver, '[data-testid="total-price"]', '$16.00')
    assert visible(driver, '[data-testid="student-discount"]').is_selected()


def test_save10_promo_is_case_insensitive_and_trimmed(driver, url):
    set_field(driver, 'promo-code', ' save10 ')
    assert text_is(driver, '[data-testid="total-price"]', '$18.00')
    fill_valid_details(driver)
    submit(driver)
    assert 'Total: $18.00.' in visible(driver, '#confirmation').text


def test_invalid_promo_code_rejected(driver, url):
    fill_valid_details(driver)
    set_field(driver, 'promo-code', 'NOTVALID')
    submit(driver)
    assert text_is(driver, '#promo-error', 'Invalid code. Try SAVE10 or leave it blank.')
    assert visible(driver, '[data-testid="promo-code"]').get_attribute('aria-invalid') == 'true'


def test_combined_discounts_apply_sequentially(driver, url):
    choose_workshop(driver, 'web')
    set_field(driver, 'quantity', '2')
    visible(driver, '[data-testid="student-discount"]').click()
    set_field(driver, 'promo-code', 'SAVE10')
    # $60 * 0.80 * 0.90 = $43.20, not a flat 30% reduction.
    assert text_is(driver, '[data-testid="total-price"]', '$43.20')


def test_successful_registration_decrements_seats_and_reset_restores_state(driver, url):
    fill_valid_details(driver)
    choose_workshop(driver, 'web')
    set_field(driver, 'quantity', '3')
    submit(driver)
    assert 'Alex Morgan: 3 ticket(s) for Web Development. Total: $90.00.' in visible(driver, '#confirmation').text
    assert text_is(driver, '[data-testid="seats-remaining"]', '1 seat(s) remaining for Web Development')
    # A second request for 3 exceeds the one remaining seat.
    submit(driver)
    assert text_is(driver, '#quantity-error', 'Only 1 seat(s) left for this workshop.')
    visible(driver, '[data-testid="reset-demo"]').click()
    assert text_is(driver, '[data-testid="total-price"]', '$20.00')
    assert text_is(driver, '[data-testid="seats-remaining"]', '8 seat(s) remaining for Python Basics')
    assert visible(driver, '[data-testid="full-name"]').get_attribute('value') == ''
    assert visible(driver, '[data-testid="email"]').get_attribute('value') == ''
    assert not driver.find_elements(By.ID, 'confirmation')
    choose_workshop(driver, 'web')
    assert text_is(driver, '[data-testid="seats-remaining"]', '4 seat(s) remaining for Web Development')
