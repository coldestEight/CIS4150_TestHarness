from selenium import webdriver
from test_workshop_registration import test_initial_defaults_and_python_price, test_empty_name_and_email_show_required_errors, test_one_character_name_rejected, test_two_character_name_accepted, test_invalid_email_rejected, test_zero_tickets_rejected, test_six_tickets_rejected_at_upper_boundary, test_fractional_tickets_rejected, test_five_tickets_price_at_allowed_maximum, test_switching_workshops_updates_prices_and_seats, test_student_discount_reduces_total_by_twenty_percent, test_save10_promo_is_case_insensitive_and_trimmed, test_invalid_promo_code_rejected, test_combined_discounts_apply_sequentially, test_successful_registration_decrements_seats_and_reset_restores_state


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

    test_functions = [test_initial_defaults_and_python_price, test_empty_name_and_email_show_required_errors, test_one_character_name_rejected, test_two_character_name_accepted, test_invalid_email_rejected, test_zero_tickets_rejected, test_six_tickets_rejected_at_upper_boundary, test_fractional_tickets_rejected, test_five_tickets_price_at_allowed_maximum, test_switching_workshops_updates_prices_and_seats, test_student_discount_reduces_total_by_twenty_percent, test_save10_promo_is_case_insensitive_and_trimmed, test_invalid_promo_code_rejected, test_combined_discounts_apply_sequentially, test_successful_registration_decrements_seats_and_reset_restores_state]

    try:
        report = run_tests(
            driver, url, test_functions, "Source Code Tests"
        )
        return 1 if report["failed"] else 0
    finally:
        driver.quit()


if __name__ == "__main__":
    raise SystemExit(main())
