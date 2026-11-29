from selenium import webdriver
from test_workshop_registration import test_initial_workshops_and_prices, test_web_development_price_and_availability, test_ai_workshop_price_and_availability, test_minimum_one_ticket_price, test_maximum_five_tickets_price, test_student_discount_twenty_percent, test_student_discount_multiple_tickets, test_removing_student_discount_restores_total, test_optional_promo_code_blank, test_missing_required_name_blocks_registration, test_missing_required_email_blocks_registration, test_zero_tickets_blocks_registration, test_six_tickets_exceeds_maximum, test_request_exceeding_available_seats, test_successful_registration_and_reset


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

    test_functions = [test_initial_workshops_and_prices, test_web_development_price_and_availability, test_ai_workshop_price_and_availability, test_minimum_one_ticket_price, test_maximum_five_tickets_price, test_student_discount_twenty_percent, test_student_discount_multiple_tickets, test_removing_student_discount_restores_total, test_optional_promo_code_blank, test_missing_required_name_blocks_registration, test_missing_required_email_blocks_registration, test_zero_tickets_blocks_registration, test_six_tickets_exceeds_maximum, test_request_exceeding_available_seats, test_successful_registration_and_reset]

    try:
        report = run_tests(
            driver, url, test_functions, "Screenshot Tests"
        )
        return 1 if report["failed"] else 0
    finally:
        driver.quit()


if __name__ == "__main__":
    raise SystemExit(main())
