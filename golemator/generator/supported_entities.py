import re
from enum import Enum

from golemator.generator.entity_generator import CustomEntityGenerator


class SupportedEntities(Enum):

    TICK_TRUE = {
        "name": "tick_true",
        "function": lambda: CustomEntityGenerator.generate_tick(prob=1.0),
        "regex": r"(tick_true|XT)(_[a-zA-Z0-9_]+)?",
    }

    TICK_TICK = {
        "name": "tick_tick",
        "function": CustomEntityGenerator.generate_tick_tick,
        "regex": r"(tick_tick|XT2)(_[a-zA-Z0-9_]+)?",
    }

    TICK_CHECKBOX = {
        "name": "tick_checkbox",
        "function": CustomEntityGenerator.generate_tick_checkbox,
        "regex": r"(tick_checkbox|XC)(_[a-zA-Z0-9_]+)?",
    }

    TICK_BOX = {
        "name": "tick_box",
        "function": CustomEntityGenerator.generate_tick_box,
        "regex": r"(tick_box|XB)(_[a-zA-Z0-9_]+)?",
    }

    TICK = {
        "name": "tick",
        "function": CustomEntityGenerator.generate_tick,
        "regex": r"(tick(?!_(true|tick|checkbox|box))|X(?![TCB]))(_[a-zA-Z0-9_]+)?",
    }

    TICK_LEGACYFUNC = {
        "name": "tick_LEGACYFUNC",
        "function": CustomEntityGenerator.generate_tick,
        "regex": None,
    }

    TICK_NAMED = {
        "name": "tick_named",
        "function": CustomEntityGenerator.generate_tick_checkmark,
        "regex": r"tick_(?!LEGACYFUNC$)[a-zA-Z0-9_]+",
    }

    ADRES = {
        "name": "adres",
        "function": CustomEntityGenerator.generate_address,
        "regex": r"adres(_[a-zA-Z0-9_]+)?",
    }

    # All address types are consolidated under ADRES with regex pattern

    AKCESORIA_SAMOCHODU = {
        "name": "akcesoria_samochodu",
        "function": CustomEntityGenerator.generate_car_accessories,
        "regex": r"akcesoria_samochodu_[a-zA-Z0-9_]+",
    }

    DATA = {
        "name": "data",
        "function": CustomEntityGenerator.generate_date,
        "regex": r"data(_[a-zA-Z0-9_]+)?",
    }

    DAY = {
        "name": "day",
        "function": CustomEntityGenerator.generate_day,
        "regex": r"day_[a-zA-Z][a-zA-Z0-9_]*",
    }

    MONTH = {
        "name": "month",
        "function": CustomEntityGenerator.generate_month,
        "regex": r"month_[a-zA-Z][a-zA-Z0-9_]*",
    }

    YEAR = {
        "name": "year",
        "function": CustomEntityGenerator.generate_year,
        "regex": r"year_[a-zA-Z][a-zA-Z0-9_]*",
    }

    DAY_DIGIT = {
        "name": "day_digit",
        "function": CustomEntityGenerator.generate_day_digit,
        "regex": r"day_\d+",
    }

    MONTH_DIGIT = {
        "name": "month_digit",
        "function": CustomEntityGenerator.generate_month_digit,
        "regex": r"month_\d+",
    }

    YEAR_DIGIT = {
        "name": "year_digit",
        "function": CustomEntityGenerator.generate_year_digit,
        "regex": r"year_\d+",
    }

    PESEL_DIGIT = {
        "name": "pesel_digit",
        "function": CustomEntityGenerator.generate_day_digit,  # Placeholder, will be overridden by postprocessor
        "regex": r"pesel_\d+",
    }

    # All date types are consolidated under DATA with regex pattern

    EMAIL = {
        "name": "email",
        "function": CustomEntityGenerator.generate_email,
        "regex": r"e?-?mail(_[a-zA-Z0-9_]+)?",
    }

    TELEFON = {
        "name": "telefon",
        "function": CustomEntityGenerator.generate_phone_number,
        "regex": r"telefon(_[a-zA-Z0-9_]+)?",
    }

    ELEMENTY_EKSPLOATACYJNE = {
        "name": "elementy_eksploatacyjne",
        "function": CustomEntityGenerator.generate_consumables,
        "regex": r"elementy_eksploatacyjne_[a-zA-Z0-9_]+",
    }

    REGON_9 = {
        "name": "regon_9",
        "function": CustomEntityGenerator.generate_regon_9,
        "regex": r"regon_9(_[a-zA-Z0-9_]+)?",
    }

    REGON_14 = {
        "name": "regon_14",
        "function": CustomEntityGenerator.generate_regon_14,
        "regex": r"regon_14(_[a-zA-Z0-9_]+)?",
    }

    GODZINA = {
        "name": "godzina",
        "function": CustomEntityGenerator.generate_hour,
        "regex": r"godzina(_[a-zA-Z0-9_]+)?",
    }

    IMIE_NAZWISKO = {
        "name": "imie_nazwisko",
        "function": CustomEntityGenerator.generate_name_surname,
        "regex": r"imie_nazwisko(_[a-zA-Z0-9_]+)?",
    }

    IMIE = {
        "name": "imie",
        "function": CustomEntityGenerator.generate_name,
        "regex": r"imie(?!_nazwisko)(_[a-zA-Z0-9_]+)?",
    }

    NAZWISKO = {
        "name": "nazwisko",
        "function": CustomEntityGenerator.generate_surname,
        "regex": r"nazwisko(_[a-zA-Z0-9_]+)?",
    }

    PODPIS = {
        "name": "podpis",
        "function": CustomEntityGenerator.generate_surname,
        "regex": r"podpis(_[a-zA-Z0-9_]+)?",
    }
    NAZWISKO_IMIE = {
        "name": "nazwisko_imie",
        "function": CustomEntityGenerator.generate_surname_name,
        "regex": r"nazwisko_imie(_[a-zA-Z0-9_]+)?",
    }
    NIP = {
        "name": "nip",
        "function": CustomEntityGenerator.generate_nip,
        "regex": r"nip(_[a-zA-Z0-9_]+)?",
    }

    # All NIP variants are consolidated under NIP with regex pattern

    LICZBA = {
        "name": "liczba",
        "function": CustomEntityGenerator.random_number,
        "regex": r"(l_|liczba)(_[a-zA-Z0-9_]+)?",
    }

    MOC = {
        "name": "moc",
        "function": CustomEntityGenerator.random_number,
        "regex": r"moc(_[a-zA-Z0-9_]+)?",
    }

    POCZTA = {
        "name": "poczta",
        "function": CustomEntityGenerator.generate_city,
        "regex": r"poczta(_[a-zA-Z0-9_]+)?",
    }

    KOD_POCZTOWY = {
        "name": "kod_pocztowy",
        "function": CustomEntityGenerator.generate_postal_code,
        "regex": r"kod_[a-zA-Z0-9_]+",
    }

    WOJEWODZTWO = {
        "name": "wojewodztwo",
        "function": CustomEntityGenerator.generate_voivodship,
        "regex": r"wojewodztwo(_[a-zA-Z0-9_]+)?",
    }

    NUMER = {
        "name": "numer",
        "function": CustomEntityGenerator.random_number,
        "regex": r"numer(_[a-zA-Z0-9_]+)?",
    }

    NR_ULICY = {
        "name": "nr_ulicy",
        "function": CustomEntityGenerator.random_street_number,
        "regex": r"nr_ulicy(_[a-zA-Z0-9_]+)?",
    }

    NR_LOKALU = {
        "name": "nr_lokalu",
        "function": CustomEntityGenerator.random_number,
        "regex": r"nr_lokalu_[a-zA-Z0-9_]+",
    }

    NAZWA_FIRMY = {
        "name": "nazwa_firmy",
        "function": CustomEntityGenerator.generate_company_name,
        "regex": r"nazwa_firmy(_[a-zA-Z0-9_]+)?",
    }

    KOLOR = {
        "name": "kolor",
        "function": CustomEntityGenerator.generate_color,
        "regex": r"kolor_[a-zA-Z0-9_]+",
    }

    KWOTA_PLN_SLOWNIE = {
        "name": "kwota_pln_slownie",
        "function": CustomEntityGenerator.generate_pln_amount,
        "regex": r"kwota_[a-zA-Z0-9_]+_pln_slownie",
    }

    MARKA_MODEL_SAMOCHODU = {
        "name": "marka_model_samochodu",
        "function": CustomEntityGenerator.generate_car,
        "regex": r"marka_model_samochodu_[a-zA-Z0-9_]+",
    }

    MARKA_SAMOCHOD = {
        "name": "marka_samochodu",
        "function": CustomEntityGenerator.generate_car_brand,
        "regex": r"marka_samochodu_[a-zA-Z0-9_]+",
    }

    MODEL_SAMOCHOD = {
        "name": "model_samochodu",
        "function": CustomEntityGenerator.generate_car_model,
        "regex": r"model_samochodu_[a-zA-Z0-9_]+",
    }

    MIEJSCOWOSC = {
        "name": "miejscowosc",
        "function": CustomEntityGenerator.generate_city,
        "regex": r"miejscowosc(_[a-zA-Z0-9_]+)?",
    }

    POWIAT = {
        "name": "powiat",
        "function": CustomEntityGenerator.generate_city,
        "regex": r"powiat(_[a-zA-Z0-9_]+)?",
    }

    GMINA = {
        "name": "gmina",
        "function": CustomEntityGenerator.generate_city,
        "regex": r"gmina(_[a-zA-Z0-9_]+)?",
    }

    ULICA = {
        "name": "ulica",
        "function": CustomEntityGenerator.generate_street,
        "regex": r"(nazwa_ulicy|ulica)(_[a-zA-Z0-9_]+)?",
    }

    ADRES_ULICY = {
        "name": "adres_ulicy",
        "function": CustomEntityGenerator.generate_street_address,
        "regex": r"adres_ulicy(_[a-zA-Z0-9_]+)?",
    }

    NUMER_ZASWIADCZENIA = {
        "name": "numer_zaswiadczenia",
        "function": CustomEntityGenerator.random_number,
        "regex": r"numer_zaswiadczenia[a-zA-Z0-9_]*",
    }

    NR_NADWOZIA = {
        "name": "nr_nadwozia",
        "function": CustomEntityGenerator.generate_vin,
        "regex": r"nr_nadwozia(_[a-zA-Z0-9_]+)?",
    }

    NR_REJESTRACYJNY = {
        "name": "nr_rejestracyjny",
        "function": CustomEntityGenerator.generate_license_plate,
        "regex": r"nr_rejestracyjny(_[a-zA-Z0-9_]+)?",
    }

    NR_SILNIKA = {
        "name": "nr_silnika",
        "function": CustomEntityGenerator.generate_engine_number,
        "regex": r"nr_silnika(_[a-zA-Z0-9_]+)?",
    }

    NR_TOZSAMOSCI = {
        "name": "nr_tozsamosci",
        "function": CustomEntityGenerator.generate_identity_number,
        "regex": r"nr_tozsamosci(_[a-zA-Z0-9_]+)?",
    }

    NR_UBEZPIECZENIA = {
        "name": "nr_ubezpieczenia",
        "function": CustomEntityGenerator.generate_insurance_number,
        "regex": r"nr_ubezpieczenia(_[a-zA-Z0-9_]+)?",
    }

    OPIS_USŁUGI = {
        "name": "opis_uslugi",
        "function": CustomEntityGenerator.generate_service_description,
        "regex": r"opis_uslugi(_[a-zA-Z0-9_]+)?",
    }

    PESEL = {
        "name": "pesel",
        "function": CustomEntityGenerator.generate_pesel,
        "regex": r"pesel(_[a-zA-Z][a-zA-Z0-9_]*)?",
    }

    POJEMNOSC_SILNIKA_CM = {
        "name": "pojemnosc_silnika_cm",
        "function": CustomEntityGenerator.generate_engine_capacity,
        "regex": r"pojemnosc_silnika_cm(_[a-zA-Z0-9_]+)?",
    }

    PRZEBIEG = {
        "name": "przebieg",
        "function": CustomEntityGenerator.generate_mileage,
        "regex": r"przebieg(_[a-zA-Z0-9_]+)?",
    }

    RODZAJ_TOZSAMOSCI = {
        "name": "rodzaj_tozsamosci",
        "function": CustomEntityGenerator.generate_identity_number,
        "regex": r"rodzaj_tozsamosci(_[a-zA-Z0-9_]+)?",
    }

    ROK_PRODUKCJI = {
        "name": "rok_produkcji",
        "function": CustomEntityGenerator.generate_production_year,
        "regex": r"rok_produkcji(_[a-zA-Z0-9_]+)?",
    }

    SERIA_NR_DOWODU = {
        "name": "seria_nr_dowodu",
        "function": CustomEntityGenerator.generate_id_card_series,
        "regex": r"seria_nr_dowodu(_[a-zA-Z0-9_]+)?",
    }

    SPOSOB_TRANSAKCJI = {
        "name": "sposob_transakcji",
        "function": CustomEntityGenerator.generate_type_of_help,
        "regex": r"sposob_transakcji(_[a-zA-Z0-9_]+)?",
    }

    STAN_SAMOCHODU = {
        "name": "stan_samochodu",
        "function": CustomEntityGenerator.generate_car_newness_state,
        "regex": r"stan_samochodu_[a-zA-Z0-9_]+",
    }

    TOZSAMOSC_WYDAWCA = {
        "name": "tozsamosc_wydawca",
        "function": CustomEntityGenerator.generate_identity_provider,
        "regex": r"tozsamosc_wydawca(_[a-zA-Z0-9_]+)?",
    }

    UBEZPIECZYCIEL = {
        "name": "ubezpieczyciel",
        "function": CustomEntityGenerator.generate_insurance_company,
        "regex": r"ubezpieczyciel(_[a-zA-Z0-9_]+)?",
    }

    IMIE_NAZWISKO_NAZWA = {
        "name": "imie_nazwisko_nazwa",
        "function": CustomEntityGenerator.generate_name_surname_or_company_name,
        "regex": r"imie_nazwisko_nazwa(_[a-zA-Z0-9_]+)?",
    }

    NAZWA = {
        "name": "nazwa",
        "function": CustomEntityGenerator.generate_company_name,
        "regex": r"nazwa(_[a-zA-Z0-9_]+)?$",
    }

    KWOTA_PLN = {
        "name": "kwota_pln",
        "function": CustomEntityGenerator.generate_pln_amount_number,
        "regex": r"kwota(_[a-zA-Z0-9_]+)?(_pln)?$",
    }

    KWOTA_EURO = {
        "name": "kwota_euro",
        "function": CustomEntityGenerator.generate_euro_amount_number,
        "regex": r"kwota(_[a-zA-Z0-9_]+)?(_euro)?$",
    }

    STANOWISKO_SLUZBOWE = {
        "name": "stanowisko_sluzbowe",
        "function": CustomEntityGenerator.generate_job_name,
        "regex": r"stanowisko_sluzbowe(_[a-zA-Z0-9_]+)?$",
    }

    ORGAN_POMAGAJACY = {
        "name": "organ_pomagajacy",
        "function": CustomEntityGenerator.generate_company_name,
        "regex": r"organ_pomagajacy(_[a-zA-Z0-9_]+)?$",
    }

    PODSTAWA_PRAWNA = {
        "name": "podstawa_prawna",
        "function": CustomEntityGenerator.generate_legal_basis,
        "regex": r"podstawa_prawna(_[a-zA-Z0-9_]+)?$",
    }

    NR_DECYZJI = {
        "name": "nr_decyzji",
        "function": CustomEntityGenerator.generate_decision_number,
        "regex": r"nr_decyzji(_[a-zA-Z0-9_]+)?",
    }

    FORMA_POMOCY = {
        "name": "forma_pomocy",
        "function": CustomEntityGenerator.generate_type_of_help,
        "regex": r"forma_pomocy(_[a-zA-Z0-9_]+)?",
    }

    OPERATOR_SYSTEMU = {
        "name": "operator_systemu",
        "function": CustomEntityGenerator.generate_name_surname,
        "regex": r"operator_systemu(_[a-zA-Z0-9_]+)?",
    }

    OPIS_CHOROBY = {
        "name": "opis_choroby",
        "function": CustomEntityGenerator.generate_disease,
        "regex": r"opis_choroby(_[a-zA-Z0-9_]+)?",
    }

    ROKOWANIE = {
        "name": "rokowanie",
        "function": CustomEntityGenerator.generate_prognosis,
        "regex": r"rokowanie(_[a-zA-Z0-9_]+)?",
    }

    CHOROBA_PODSTAWOWA = {
        "name": "choroba_podstawowa",
        "function": CustomEntityGenerator.generate_underlying_disease,
        "regex": r"choroba_podstawowa(_[a-zA-Z0-9_]+)?",
    }

    KODY_ICD10 = {
        "name": "kody_icd10",
        "function": CustomEntityGenerator.generate_icd10_code,
        "regex": r"kody_icd10(_[a-zA-Z0-9_]+)?",
    }

    ZERO_TO_FIVE = {
        "name": "zero_to_five",
        "function": CustomEntityGenerator.generate_zero_to_five,
        "regex": r"zero_to_five(_[a-zA-Z0-9_]+)?",
    }

    ZERO_TO_TEN = {
        "name": "zero_to_ten",
        "function": CustomEntityGenerator.generate_zero_five_ten,
        "regex": r"zero_to_ten(_[a-zA-Z0-9_]+)?",
    }

    ZERO_TO_FIFTEEN = {
        "name": "zero_to_fifteen",
        "function": CustomEntityGenerator.generate_zero_to_fifteen,
        "regex": r"zero_to_fifteen(_[a-zA-Z0-9_]+)?",
    }

    NAZWA_PLACOWKI = {
        "name": "nazwa_placowki",
        "function": CustomEntityGenerator.generate_institution_name_single,
        "regex": r"nazwa_placowki(_[a-zA-Z0-9_]+)?",
    }

    NAZWY_PLACOWEK = {
        "name": "nazwy_placowek",
        "function": CustomEntityGenerator.generate_institution_name_multiple,
        "regex": r"nazwy_placowek(_[a-zA-Z0-9_]+)?",
    }

    OKOLICA_ZABIEGU = {
        "name": "okolica_zabiegu",
        "function": CustomEntityGenerator.generate_surgical_area,
        "regex": r"okolica_zabiegu(_[a-zA-Z0-9_]+)?",
    }

    RODZAJ_ZABIEGU = {
        "name": "rodzaj_zabiegu",
        "function": CustomEntityGenerator.generate_type_of_surgery,
        "regex": r"rodzaj_zabiegu(_[a-zA-Z0-9_]+)?",
    }

    WAGA = {
        "name": "waga",
        "function": CustomEntityGenerator.generate_random_weight,
        "regex": r"waga(_[a-zA-Z0-9_]+)?",
    }

    WZROST = {
        "name": "wzrost",
        "function": CustomEntityGenerator.generate_random_height,
        "regex": r"wzrost(_[a-zA-Z0-9_]+)?",
    }

    BMI = {
        "name": "bmi",
        "function": CustomEntityGenerator.generate_random_bmi,
        "regex": r"bmi(_[a-zA-Z0-9_]+)?",
    }

    ZABIEGI_LICZBA = {
        "name": "zabiegi",
        "function": CustomEntityGenerator.generate_random_count,
        "regex": r"zabiegi(_[a-zA-Z0-9_]+)?",
    }

    TESTY_WYNIK = {
        "name": "testy",
        "function": CustomEntityGenerator.generate_random_test,
        "regex": r"testy(_[a-zA-Z0-9_]+)?",
    }

    GRUPA_KRWI = {
       "name": "grupa_krwi",
       "function": CustomEntityGenerator.generate_random_blood_group,
       "regex": r"grupa_krwi(_[a-zA-Z0-9_]+)?"
   }

    @property
    def name(self):  # noqa: E0102
        return self.value["name"]

    @property
    def regex(self):
        return self.value.get("regex")

    @property
    def function(self):
        """Return the function that generates the entity"""
        return self.value["function"]

    @staticmethod
    def get_entity_by_name(name: str):
        """Return an entity with a given name"""
        if name == "tick":
            raise ValueError(
                "Bare 'tick' entity is no longer supported. "
                "Use 'tick_LEGACYFUNC' to keep the old behavior (tick is stripped from output text), "
                "or use a named tick like 'tick_<your_name>' (e.g. 'tick_zdrowy') "
                "to have a ✓ symbol placed in the output text."
            )

        for entity in SupportedEntities:

            if entity.name == name:
                return entity

        for entity in SupportedEntities:

            if entity.regex is not None:
                if re.match(entity.regex, name):
                    return entity

        else:
            raise ValueError(f"Entity {name} not found in SupportedEntities")

    def __str__(self):
        return self.name
