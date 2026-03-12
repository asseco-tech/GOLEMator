import os
import random
import string
from typing import List

from faker import Faker
from golemator.utils.enums import DefaultFiles, DefaultValues, PossibleValuesKeys, TickSymbols
from golemator.utils.file_ops import load_json
from num2words import num2words

letters = string.ascii_uppercase
digits = string.digits


class CustomEntityGenerator:

    fake = Faker("pl_PL")
    possible_entities = load_json(
        os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "data",
            DefaultFiles.DEFAULT_POSSIBLE_ENTITIES_JSON,
        )
    )

    @staticmethod
    def generate_service_description():
        """
        Generate a random service description.

        Returns:
            str: A random service description.
        """
        return CustomEntityGenerator.fake.text()

    @staticmethod
    def generate_tick(prob: float = 1):
        """
        Generate a random tick.

        Returns:
            str: A tick.
        """
        return (
            TickSymbols.TICK_X if random.random() < prob else TickSymbols.EMPTY
        )

    @staticmethod
    def generate_tick_checkmark(prob: float = 0.5):
        """
        Generate a random tick as a checkmark symbol (✓).
        Used for named ticks (tick_zdrowy, tick_whatever, etc.)
        where the checkmark should appear in the generated text output.

        Returns:
            str: A checkmark symbol or empty string.
        """
        return (
            TickSymbols.TICK_CHECKMARK
            if random.random() < prob
            else TickSymbols.EMPTY
        )

    @staticmethod
    def generate_day_digit():
        """
        Generate a random day digit (0-9).
        Note: Should be used with a postprocessor to ensure valid date.

        Returns:
            str: A single digit.
        """
        return str(random.randint(0, 9))

    @staticmethod
    def generate_month_digit():
        """
        Generate a random month digit (0-9).
        Note: Should be used with a postprocessor to ensure valid date.

        Returns:
            str: A single digit.
        """
        return str(random.randint(0, 9))

    @staticmethod
    def generate_year_digit():
        """
        Generate a random year digit (0-9).
        Note: Should be used with a postprocessor to ensure valid date.

        Returns:
            str: A single digit.
        """
        return str(random.randint(0, 9))

    @staticmethod
    def generate_day_1():
        """
        Generate a random day of the month with leading zero.

        Returns:
            str: A day of the month with leading zero.
        """
        day = random.randint(0, 2)
        return f"{day:02}"

    @staticmethod
    def generate_day_2():
        """
        Generate a random day of the month with leading zero.

        Returns:
            str: A day of the month with leading zero.
        """
        day = random.randint(1, 9)
        return f"{day:02}"

    @staticmethod
    def generate_tick_tick(prob: float = 1):
        """
        Generate a random tick using checkmark symbol.

        Returns:
            str: A checkmark (✓) or empty string.
        """
        return "✓" if random.random() < prob else ""

    @staticmethod
    def generate_tick_checkbox(prob: float = 1):
        """
        Generate a random tick using X symbol.

        Returns:
            str: An X or empty string.
        """
        return "X" if random.random() < prob else ""

    @staticmethod
    def generate_tick_box(prob: float = 1):
        """
        Generate a random tick using box symbol.

        Returns:
            str: A box (■) or empty string.
        """
        return "■" if random.random() < prob else ""

    @staticmethod
    def generate_regon_9():
        """
        Generate a random REGON number. 9 digits.

        Returns:
            str: A random REGON number.
        """
        return CustomEntityGenerator.fake.regon()

    @staticmethod
    def generate_regon_14():
        """
        Generate a random REGON number. 14 digits.

        Returns:
            str: A random REGON number.
        """
        return (
            CustomEntityGenerator.fake.regon()
            + CustomEntityGenerator.random_number(10000, 99999)
        )

    @staticmethod
    def random_number(min_value: int = 1, max_value: int = 999999) -> str:
        """
        Generate a random number within a given range.

        Args:
            min_value (int): The minimum value of the range.
            max_value (int): The maximum value of the range.

        Returns:
            int: The generated number.
        """

        return str(random.randint(min_value, max_value))

    @staticmethod
    def random_digit() -> str:
        """
        Generate a random digit (0-9).

        Returns:
            int: The generated number.
        """

        return str(random.randint(0, 9))

    @staticmethod
    def random_street_number(
        min_value: int = 1, max_value: int = 999, letter_prob: float = 0.1
    ) -> str:
        """
        Generate a random number within a given range.

        Args:
            min_value (int): The minimum value of the range.
            max_value (int): The maximum value of the range.

        Returns:
            int: The generated number.
        """

        return f'{random.randint(min_value, max_value)}{random.choice(letters) if random.random() < letter_prob else ""}'

    @staticmethod
    def random_string(chars: str, length: int) -> str:
        """
        Generate a random string of a given length.

        Args:
            chars (str): The characters to choose from.
            length (int): The length of the string.

        Returns:
            str: The generated string.
        """
        return "".join(random.choices(chars, k=length))

    @staticmethod
    def generate_id_card_series():
        """
        Generates a personal ID card series number.

        The series number consists of 9 characters in the following format:
            - 3 letters
            - 6 digits

        Returns:
            str: The generated ID card series number.
        """

        id_card_series = CustomEntityGenerator.random_string(
            letters, 3
        ) + CustomEntityGenerator.random_string(digits, 6)

        return id_card_series

    @staticmethod
    def generate_engine_number():
        """
        Generates a vehicle engine number.

        The engine number consists of 12 characters in the following format:
            - 2 letters
            - 6 digits
            - 1 letter
            - 3 digits

        Returns:
            str: The generated engine number.
        """

        engine_number = (
            CustomEntityGenerator.random_string(letters, 2)
            + CustomEntityGenerator.random_string(digits, 6)
            + CustomEntityGenerator.random_string(letters, 1)
            + CustomEntityGenerator.random_string(digits, 3)
        )

        return engine_number

    @staticmethod
    def generate_license_plate():
        """
        Generates a vehicle license plate number.

        The license plate consists of 8 characters in the following format:
            - 2 letters
            - 4 digits
            - 2 letters

        Returns:
            str: The generated license plate number.
        """

        license_plate = (
            CustomEntityGenerator.random_string(letters, 2)
            + CustomEntityGenerator.random_string(digits, 4)
            + CustomEntityGenerator.random_string(letters, 2)
        )

        return license_plate

    @staticmethod
    def generate_vin():
        """
        Generates a Vehicle Identification Number (VIN).

        The VIN consists of 17 characters in the following format:
            - 3 letters
            - 5 digits
            - 4 letters
            - 5 digits

        Returns:
            str: The generated VIN.
        """

        vin = (
            CustomEntityGenerator.random_string(letters, 3)
            + CustomEntityGenerator.random_string(digits, 5)
            + CustomEntityGenerator.random_string(letters, 4)
            + CustomEntityGenerator.random_string(digits, 5)
        )

        return vin

    @staticmethod
    def generate_nip():
        """
        Generate a random NIP (Numer Identyfikacji Podatkowej) number.

        Returns:
            str: A random NIP number.
        """

        def calculate_check_digit(
            allowed_digits: List[int], weights=[6, 5, 7, 2, 3, 4, 5, 6, 7]
        ) -> int:
            """
            Calculate the check digit for a given list of digits using weights.

            Args:
                allowed_digits (List[int]): A list of digits.
                weights (List[int], optional): A list of weights. Defaults to [6, 5, 7, 2, 3, 4, 5, 6, 7].

            Returns:
                int: The check digit.
            """

            sum_of_products = sum(
                d * w for d, w in zip(allowed_digits, weights)
            )
            check_digit = sum_of_products % 11
            return check_digit if check_digit < 10 else 0

        # Generation of 9 random digits
        random_digits = [random.randint(0, 9) for _ in range(9)]

        # calculation of the check digit
        check_digit = calculate_check_digit(random_digits)

        # Adding the check digit to the list of random digits
        nip_digits = random_digits + [check_digit]

        # Formatting the NIP number
        nip = "".join([str(digit) for digit in nip_digits])

        return nip

    @staticmethod
    def generate_name_surname_or_company_name():
        """
        Generate a random name, surname or company name.

        Returns:
            str: A random name, surname or company name.
        """
        return (
            CustomEntityGenerator.fake.name()
            if random.choice([True, False])
            else CustomEntityGenerator.fake.company()
        )

    @staticmethod
    def generate_name():
        """
        Generate a random name.

        Returns:
            str: A random name.
        """
        return CustomEntityGenerator.fake.first_name()

    @staticmethod
    def generate_surname():
        """
        Generate a random surname.

        Returns:
            str: A random surname.
        """
        return CustomEntityGenerator.fake.last_name()

    @staticmethod
    def generate_name_surname():
        """
        Generate a random name and surname.

        Returns:
            str: A random name and surname.
        """
        return CustomEntityGenerator.fake.name()

    @staticmethod
    def generate_surname_name():
        """
        Generate a random surname and name (reversed order).

        Returns:
            str: A random surname and name.
        """
        first_name = CustomEntityGenerator.fake.first_name()
        last_name = CustomEntityGenerator.fake.last_name()
        return f"{last_name} {first_name}"

    @staticmethod
    def generate_company_name():
        """
        Generate a random company name.

        Returns:
            str: A random company name.
        """

        return CustomEntityGenerator.fake.company()

    @staticmethod
    def generate_address():
        """
        Generate a random address.

        Returns:
            str: A random address.
        """
        return CustomEntityGenerator.fake.address()

    @staticmethod
    def generate_pln_amount():
        """
        Generate a random amount in PLN.

        Returns:
            str: A random amount in PLN.
        """

        kwota = CustomEntityGenerator.fake.random_number(digits=6)
        # 50/50 chance of returning the number as a word or as a number; if a number, add commas 50% of the time
        result = (
            num2words(kwota, lang="pl")
            if random.choice([True, False])
            else f"{kwota:,}" if random.choice([True, False]) else f"{kwota}"
        )
        # equal chances of adding "PLN", "zł", "złotych" or nothing
        result += " " + random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.KONCOWKI_PLN
            )
        )

        return result

    @staticmethod
    def generate_euro_amount():
        """
        Generate a random amount in EUR.

        Returns:
            str: A random amount in EUR.
        """
        kwota = CustomEntityGenerator.fake.random_number(digits=6)
        # 50/50 chance of returning the number as a word or as a number; if a number, add commas 50% of the time
        result = (
            num2words(kwota, lang="pl")
            if random.choice([True, False])
            else f"{kwota:,}" if random.choice([True, False]) else f"{kwota}"
        )
        # equal chances of adding "EUR", "€" or nothing
        result += " " + random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.KONCOWKI_EURO
            )
        )

        return result

    @staticmethod
    def generate_pln_amount_number():
        """
        Generate a random amount in PLN.

        Returns:
            str: A random amount in PLN.
        """

        kwota = CustomEntityGenerator.fake.random_number(digits=6)
        result = f"{kwota:,}" if random.choice([True, False]) else f"{kwota}"

        return result

    @staticmethod
    def generate_euro_amount_number():
        """
        Generate a random amount in EUR.

        Returns:

            str: A random amount in EUR.
        """
        kwota = CustomEntityGenerator.fake.random_number(digits=6)
        result = f"{kwota:,}" if random.choice([True, False]) else f"{kwota}"
        return result

    @staticmethod
    def generate_job_name():
        """
        Generate a random job name.

        Returns:
            str: A random job name.
        """

        return CustomEntityGenerator.fake.job()

    @staticmethod
    def generate_date():
        """
        Generate a random date.

        Returns:
            str: A random date.
        """

        return CustomEntityGenerator.fake.date()

    @staticmethod
    def generate_day(format="leading_zero"):
        """
        Generate a random day of the month.

        Args:
            format (str, optional): The format of the day. Defaults to "leading_zero".
                - "leading_zero": Day with leading zero (01-31)
                - "no_leading_zero": Day without leading zero (1-31)

        Returns:
            str: A random day of the month.
        """
        day = random.randint(1, 31)
        if format == "leading_zero":
            return f"{day:02}"
        else:
            return str(day)

    @staticmethod
    def generate_month(format="leading_zero"):
        """
        Generate a random month.

        Args:
            format (str, optional): The format of the month. Defaults to "leading_zero".
                - "leading_zero": Month with leading zero (01-12)
                - "no_leading_zero": Month without leading zero (1-12)

        Returns:
            str: A random month.
        """
        month = random.randint(1, 12)
        if format == "leading_zero":
            return f"{month:02}"
        else:
            return str(month)

    @staticmethod
    def generate_year(min_year=1990, max_year=2026):
        """
        Generate a random year.

        Args:
            min_year (int, optional): The minimum year to generate. Defaults to 1990.
            max_year (int, optional): The maximum year to generate. Defaults to 2026.

        Returns:
            str: A random year.
        """
        return str(random.randint(min_year, max_year))

    @staticmethod
    def generate_legal_basis():
        """
        Generate a random legal basis.

        Returns:
            str: A random legal basis.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.PODSTAWA_PRAWNA
            )
        )

    @staticmethod
    def generate_decision_number():
        """
        Generate a random decision number.

        Returns:
            str: A random decision number.
        """
        return CustomEntityGenerator.fake.uuid4()

    @staticmethod
    def generate_type_of_help():
        """
        Generate a random type of help.

        Returns:
            str: A random type of help.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.FORMA_POMOCY
            )
        )

    @staticmethod
    def generate_car_brand():
        """
        Generate a random car brand.

        Returns:
            str: A random car brand.
        """
        return random.choice(
            list(
                CustomEntityGenerator.possible_entities.get(
                    PossibleValuesKeys.SAMOCHODY
                ).keys()
            )
        )

    @staticmethod
    def generate_car_model():
        """
        Generate a random car model.

        Returns:
            str: A random car model.
        """
        brand = CustomEntityGenerator.generate_car_brand()
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.SAMOCHODY
            ).get(brand)
        )

    @staticmethod
    def generate_car():
        """
        Generate a random car brand and model.

        Returns:
            str: A random car brand and model.
        """
        return f"{CustomEntityGenerator.generate_car_brand()} {CustomEntityGenerator.generate_car_model()}"

    @staticmethod
    def generate_city():
        """
        Generate a random city.

        Returns:
            str: A random city.
        """
        return CustomEntityGenerator.fake.city()

    @staticmethod
    def generate_voivodship():
        """
        Generate a random voivodship.

        Returns:
            str: A random voivodship.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.WOJEWODZTWO
            )
        )

    @staticmethod
    def generate_color():
        """
        Generate a random color.

        Returns:
            str: A random color.
        """
        return CustomEntityGenerator.fake.color_name()

    @staticmethod
    def generate_postal_code():
        """
        Generate a random postal code.

        Returns:
            str: A random postal code.
        """
        return CustomEntityGenerator.fake.postcode()

    @staticmethod
    def generate_hour():
        """
        Generate a random hour. The hour is in the format HH:MM. 24-hour format.

        Returns:
            str: A random hour.
        """
        result = CustomEntityGenerator.fake.time()
        # get only the hour and minute part
        result = result.split(":")[0] + ":" + result.split(":")[1]
        return result

    @staticmethod
    def generate_identity_number():
        """
        Generate a random identity number. The number can be either a passport number or an ID card series number.

        Returns:
            str: A random identity number.
        """
        return (
            CustomEntityGenerator.generate_id_card_series()
            if random.choice([True, False])
            else CustomEntityGenerator.fake.passport_number()
        )

    @staticmethod
    def generate_identity_provider():
        """
        Generate a random identity provider.

        Returns:
            str: A random identity provider.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.ORGAN_TOZSAMOSCI
            )
        )

    @staticmethod
    def generate_insurance_number():
        """
        Generate a random insurance number.

        Returns:
            str: A random insurance number.
        """
        return CustomEntityGenerator.fake.uuid4()

    @staticmethod
    def generate_insurance_company():
        """
        Generate a random insurance company.

        Returns:
            str: A random insurance company.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.UBEZPIECZYCIELE
            )
        )

    @staticmethod
    def generate_pesel():
        """
        Generate a random PESEL number.

        Returns:
            str: A random PESEL number.
        """
        return CustomEntityGenerator.fake.pesel()

    @staticmethod
    def generate_engine_capacity():
        """
        Generate a random engine capacity.

        Returns:
            str: A random engine capacity.
        """
        capacity = CustomEntityGenerator.fake.random_number(digits=4)
        result = f"{capacity} cm³"
        return result

    @staticmethod
    def generate_street_address():
        """
        Generate a random street address.

        Returns:
            str: A random street address.
        """
        return CustomEntityGenerator.fake.street_address()

    @staticmethod
    def generate_street():
        """
        Generate a random street.

        Returns:
            str: A random street.
        """
        return CustomEntityGenerator.fake.street_name()

    @staticmethod
    def generate_phone_number():
        """
        Generate a random phone number.

        Returns:
            str: A random phone number.
        """
        return CustomEntityGenerator.fake.phone_number()

    @staticmethod
    def generate_email():
        """
        Generate a random email address.

        Returns:
            str: A random email address.
        """
        return CustomEntityGenerator.fake.email()

    @staticmethod
    def generate_production_year(
        min_year=DefaultValues.MIN_PRODUCTION_YEAR,
        max_year=DefaultValues.MAX_PRODUCTION_YEAR,
    ):
        """
        Generate a random production year.

        Args:
            min_year (int, optional): The minimum year to generate. Defaults to 1900.
            max_year (int, optional): The maximum year to generate. Defaults to 2022.

        Returns:
            int: A random production year.
        """
        return random.randint(min_year, max_year)

    @staticmethod
    def generate_mileage():
        """
        Generate a random mileage value.

        Returns:
            str: A random mileage value.
        """
        milage = CustomEntityGenerator.fake.random_number(digits=6)
        result = (
            f"{milage:,}"
            if random.choice([True, False])
            else f"{milage} {PossibleValuesKeys.KM}"
        )
        return result

    @staticmethod
    def generate_car_accessories(max_accessories=5):
        """
        Generate a random list of car accessories.

        Args:
            max_accessories (int, optional): The maximum number of accessories to generate. Defaults to 5.

        Returns:
            List[str]: A random list of car accessories.
        """
        return random.sample(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.AKCESORIA_SAMOCHODOWE
            ),
            random.randint(1, max_accessories),
        )

    @staticmethod
    def generate_consumables(max_consumables=5):
        """
        Generate a random list of consumables.

        Args:
            max_consumables (int, optional): The maximum number of consumables to generate. Defaults to 5.

        Returns:
            List[str]: A random list of consumables.
        """
        return random.sample(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.ELEMENTY_EKSPLOATACYJNE
            ),
            random.randint(1, max_consumables),
        )

    @staticmethod
    def generate_car_newness_state():
        """
        Generate a random car newness state.

        Returns:
            str: A random car newness state.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.STAN_SAMOCHODU
            )
        )

    @staticmethod
    def generate_disease():
        """
        Generate a random disease.

        Returns:
            str: A random disease.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.OPIS_CHOROBY
            )
        )

    @staticmethod
    def generate_prognosis():
        """
        Generate a random prognosis.

        Returns:
            str: A random prognosis.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.ROKOWANIE
            )
        )

    @staticmethod
    def generate_underlying_disease():
        """
        Generate a random underlying disease.

        Returns:
            str: A random underlying disease.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.CHOROBA_PODSTAWOWA
            )
        )

    @staticmethod
    def generate_icd10_code():
        """
        Generate a random ICD-10 code.

        Returns:
            str: A random ICD-10 code.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.KODY_ICD10
            )
        )

    @staticmethod
    def generate_facility_name():
        """
        Generate a random medical facility/practice name.

        Returns:
            str: A random facility name (hospital, clinic, practice).
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.NAZWY_PLACOWEK
            )
        )

    @staticmethod
    def generate_medical_interview():
        """
        Generate a random medical interview/history description.

        Returns:
            str: A random medical interview text.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.WYWIADY_MEDYCZNE
            )
        )

    @staticmethod
    def generate_medical_examination():
        """
        Generate a random medical examination/test result description.

        Returns:
            str: A random medical examination result text.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.WYKONANE_BADANIA
            )
        )

    @staticmethod
    def generate_rtg_examination():
        """
        Generate a random RTG/X-ray examination result description.

        Returns:
            str: A random RTG examination result text.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.BADANIA_RTG
            )
        )

    @staticmethod
    def generate_applied_treatment():
        """
        Generate a random applied treatment description.

        Returns:
            str: A random applied treatment text.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.ZASTOSOWANE_LECZENIE
            )
        )

    @staticmethod
    def generate_medical_recommendations():
        """
        Generate a random medical recommendations description.

        Returns:
            str: A random medical recommendations text.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.ZALECENIA_LEKARSKIE
            )
        )

    @staticmethod
    def generate_zero_five_ten():
        """
        Generate a random value from 0, 5 or 10.

        Returns:
            str: A random value (0, 5 or 10).
        """
        return str(random.choice([0, 5, 10]))

    @staticmethod
    def generate_zero_to_fifteen():
        """
        Generate a random value from 0, 5 or 10, 15.

        Returns:
            str: A random value (0, 5 or 10, 15).
        """
        return str(random.choice([0, 5, 10, 15]))

    @staticmethod
    def generate_zero_to_five():
        """
        Generate a random value from 0 to 5.

        Returns:
            str: A random value (0 to 5).
        """
        return str(random.randint(0, 5))

    @staticmethod
    def generate_institution_name_multiple():
        """
        Generate a random institution name.

        Returns:
            str: A random institution name.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.NAZWY_PLACOWEK
            )
        )

    @staticmethod
    def generate_institution_name_single():
        """
        Generate a random institution name.

        Returns:
            str: A random institution name.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.NAZWA_PLACOWKI
            )
        )

    @staticmethod
    def generate_surgical_area():
        """
        Generate a random surgical area.

        Returns:
            str: A random surgical area.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.OKOLICA_ZABIEGU
            )
        )

    @staticmethod
    def generate_type_of_surgery():
        """
        Generate a random type of surgery.

        Returns:
            str: A random type of surgery.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.RODZAJ_ZABIEGU
            )
        )

    @staticmethod
    def generate_random_weight():
        """
        Generate a random weight.

        Returns:
            str: A random weight.
        """
        return str(random.randint(50, 130))

    @staticmethod
    def generate_random_height():
        """
        Generate a random height.

        Returns:
            str: A random height.
        """
        return str(random.randint(150, 200))

    @staticmethod
    def generate_random_bmi():
        """
        Generate a random BMI.

        Returns:
            str: A random BMI.
        """
        return str(round(random.uniform(18.5, 30.0), 1))

    @staticmethod
    def generate_random_count():
        """
        Generate a random count.

        Returns:
            str: A random count.
        """
        return str(round(random.uniform(1, 20), 1))

    @staticmethod
    def generate_random_test():
        """
        Generate a random test.

        Returns:
            str: A random test.
        """
        return str(round(random.uniform(1, 5), 1))

    @staticmethod
    def generate_random_blood_group():
        """
        Generate a random blood group.

        Returns:
            str: A random blood group.
        """
        return random.choice(
            CustomEntityGenerator.possible_entities.get(
                PossibleValuesKeys.GRUPA_KRWI
            )
        )
