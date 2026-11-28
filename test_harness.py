from selenium import webdriver
from test_workshop_registration import test_registration_form_is_visible, test_initial_name_and_email_are_empty, test_default_workshop_and_available_seats, test_initial_price_and_quantity, test_workshop_options_show_advertised_prices, test_name_and_email_accept_valid_values, test_web_workshop_updates_seats_and_unit_price, test_ai_workshop_updates_seats_and_unit_price, test_minimum_one_ticket_costs_twenty_dollars, test_maximum_five_tickets_cost_one_hundred_dollars, test_zero_tickets_violates_declared_minimum, test_student_discount_reduces_single_python_ticket_to_sixteen, test_promo_field_is_optional_and_editable, test_reset_restores_initial_form_state,test_valid_registration_shows_demo_confirmation


def run_tests(driver, url, functions, test_set_title):
    results = []
    for function in functions:
        try:
            driver.get(url)
            function(driver, url)
            results.append({"name": function.__name__, "result": "PASS", "error": ""})
        except Exception as error:
            results.append({
                "name": function.__name__,
                "result": "FAIL",
                "error": f"{type(error).__name__}: {error}",
            })

    passed = sum(test["result"] == "PASS" for test in results)
    failed = len(results) - passed
    print(f"\nTest report: {test_set_title}")
    for test in results:
        print(f"{test['result']}: {test['name']}")
        if test["error"]:
            print(f"  {test['error']}")
    print(f"Summary: {passed} passed, {failed} failed")

    return {"title": test_set_title, "tests": results, "passed": passed, "failed": failed}


def main():
    driver = webdriver.Chrome()
    url = "http://localhost:3000/"

    functions_list = [test_registration_form_is_visible, test_initial_name_and_email_are_empty, test_default_workshop_and_available_seats, test_initial_price_and_quantity, test_workshop_options_show_advertised_prices, test_name_and_email_accept_valid_values, test_web_workshop_updates_seats_and_unit_price, test_ai_workshop_updates_seats_and_unit_price, test_minimum_one_ticket_costs_twenty_dollars, test_maximum_five_tickets_cost_one_hundred_dollars, test_zero_tickets_violates_declared_minimum, test_student_discount_reduces_single_python_ticket_to_sixteen, test_promo_field_is_optional_and_editable, test_reset_restores_initial_form_state,test_valid_registration_shows_demo_confirmation
]

    try:
        report = run_tests(
            driver, url, functions_list, "Rendered DOM Tests"
        )
        return 1 if report["failed"] else 0
    finally:
        driver.quit()


if __name__ == "__main__":
    raise SystemExit(main())
