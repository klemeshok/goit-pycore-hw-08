# КОСТЯНТИН ЛЕМЕШОК, ДЗ № 8 З КУРСУ PYTHON CORE

# Завдання 1

# В цьому домашньому завданні ви повинні додати функціонал збереження адресної книги на диск та відновлення з диска.
# Для цього — ви маєте вибрати pickle протокол серіалізації/десеріалізації даних та реалізувати методи, які дозволять зберегти всі дані у файл і завантажити їх із файлу.
# Головна мета, щоб застосунок не втрачав дані після виходу із застосунку та при запуску відновлював їх з файлу. Повинна зберігатися адресна книга з якою ми працювали на попередньому сеансі.
# Реалізуйте функціонал для збереження стану AddressBook у файл при закритті програми і відновлення стану при її запуску.

# Приклади коду, які стануть в нагоді:

# Серіалізація з pickle

# import pickle

# def save_data(book, filename="addressbook.pkl"):
#     with open(filename, "wb") as f:
#         pickle.dump(book, f)

# def load_data(filename="addressbook.pkl"):
#     try:
#         with open(filename, "rb") as f:
#             return pickle.load(f)
#     except FileNotFoundError:
#         return AddressBook()  # Повернення нової адресної книги, якщо файл не знайдено


# Інтеграція збереження та завантаження в основний цикл

# def main():
#     book = load_data()

#     # Основний цикл програми

#     save_data(book)  # Викликати перед виходом з програми


# Ці приклади допоможуть вам у реалізації домашнього завдання.

# Критерії оцінювання:
#     Реалізовано протокол серіалізації/десеріалізації даних за допомогою pickle
#     Всі дані повинні зберігатися при виході з програми
#     При новому сеансі Адресна книга повинна бути у застосунку, яка була при попередньому запуску.


from collections import UserDict
import logging
from datetime import datetime, timedelta
from functools import wraps
import pickle


logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')


class Field:
    """
    Base class for all record fields.
    """

    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    """
    Class for storing a contact's name. It is a mandatory field.
    """
    pass


class Phone(Field):
    """
    Class for storing a phone number.
    Includes validation to ensure the number consists of exactly 10 digits.
    """

    def __init__(self, value):
        if not (isinstance(value, str) and value.isdigit() and len(value) == 10):
            raise ValueError("Phone number must be a string of 10 digits.")
        super().__init__(value)


class Birthday(Field):
    """
    Class for storing a birthday.
    Includes validation to ensure the date is in DD.MM.YYYY format and not in the future.
    """

    def __init__(self, value):
        try:
            parsed_date = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError(
                "Invalid date format. Use valid date in format DD.MM.YYYY")

        if parsed_date > datetime.today().date():
            raise ValueError("Birthday cannot be in the future.")

        self.value = parsed_date


class Record:
    """
    Class for storing contact information, including name, phones, and birthday.
    """

    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone_number):
        """Adds a phone number to the contact's record."""
        phone = Phone(phone_number)
        self.phones.append(phone)

    def find_phone(self, phone_number):
        """Finds a phone number in the contact's record."""
        for phone in self.phones:
            if phone.value == phone_number:
                return phone
        return None

    def edit_phone(self, old_phone_number, new_phone_number):
        """Edits an existing phone number in the contact's record."""
        phone_to_edit = self.find_phone(old_phone_number)

        if phone_to_edit:
            new_phone = Phone(new_phone_number)
            index = self.phones.index(phone_to_edit)
            self.phones[index] = new_phone
        else:
            raise ValueError(f"Old phone number '{
                             old_phone_number}' not found.")

    def remove_phone(self, phone_number):
        """Removes a phone number from the contact's record."""
        phone_to_remove = self.find_phone(phone_number)
        if phone_to_remove:
            self.phones.remove(phone_to_remove)
        else:
            raise ValueError(f"Phone number '{phone_number}' not found.")

    def add_birthday(self, birthday_str):
        """Adds a birthday to the contact's record."""
        self.birthday = Birthday(birthday_str)
        logging.info(f"Birthday added for {self.name.value}")

    def __str__(self):
        phones = '; '.join(p.value for p in self.phones)
        birthday_str = self.birthday.value.strftime(
            "%d.%m.%Y") if self.birthday else "Not set"
        return f"Contact name: {self.name.value}, phones: {phones}, birthday: {birthday_str}"


class AddressBook(UserDict):
    """
    Class for storing and managing records in an address book.
    """

    def add_record(self, record: Record):
        """Adds a new record to the address book."""
        self.data[record.name.value] = record
        logging.info(f"Record added for {record.name.value}")

    def find(self, name):
        """Finds a record by name."""
        return self.data.get(name)

    def delete(self, name):
        """Deletes a record by name."""
        if name in self.data:
            del self.data[name]
            logging.info(f"Record deleted for {name}")
        else:
            raise KeyError(f"Contact '{name}' not found.")

    def get_upcoming_birthdays(self) -> list:
        """
        Returns a list of contacts to be congratulated on their upcoming birthdays.
        Checks for birthdays in the next 7 days, including today. Adjusts for weekends (moves to next Monday).
        """
        today = datetime.today().date()
        upcoming_birthdays = []

        for record in self.data.values():
            if record.birthday:
                birthday_date = record.birthday.value

                # Check if birthday has already passed this year
                try:
                    birthday_this_year = birthday_date.replace(year=today.year)
                except ValueError:
                    # Handle leap year birthdays (Feb 29) on non-leap years
                    birthday_this_year = birthday_date.replace(
                        year=today.year, day=28)

                if birthday_this_year < today:
                    # If it passed, check for next year's birthday
                    try:
                        birthday_this_year = birthday_this_year.replace(
                            year=today.year + 1)
                    except ValueError:
                        # Handle leap year birthdays (Feb 29) on non-leap years
                        birthday_this_year = birthday_this_year.replace(
                            year=today.year + 1, day=28)

                # Calculate difference in days
                days_until_birthday = (birthday_this_year - today).days

                # Check if birthday is within the next 7 days (0 to 6)
                if 0 <= days_until_birthday < 7:
                    congr_date = birthday_this_year

                    # Adjust for weekends
                    weekday = congr_date.weekday()
                    if weekday == 5:  # Saturday
                        congr_date += timedelta(days=2)
                    elif weekday == 6:  # Sunday
                        congr_date += timedelta(days=1)

                    upcoming_birthdays.append({
                        "name": record.name.value,
                        "congratulation_date": congr_date.strftime("%d.%m.%Y")
                    })

        return upcoming_birthdays


# --- Bot Logic ---

def save_data(book, filename="addressbook.pkl"):
    """
    Saves the address book to a file using pickle.
    """
    try:
        with open(filename, "wb") as f:
            pickle.dump(book, f)
        logging.info("Address book saved.")
    except Exception as e:
        logging.error(f"Error saving data: {e}")


def load_data(filename="addressbook.pkl"):
    """
    Loads the address book from a file using pickle.
    Returns a new AddressBook if the file is not found.
    """
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        logging.info("Address book file not found. Starting with a new one.")
        return AddressBook()
    except Exception as e:
        logging.error(f"Error loading data: {
                      e}. Starting with a new Address book.")
        return AddressBook()


def input_error(func):
    """
    Decorator to handle common input errors for handler functions.
    Catches ValueError, KeyError, AttributeError and IndexError, returning a specific error message.
    """
    @wraps(func)
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            return "Error: Not enough or wrong arguments for this command."
        except KeyError:
            return "Error: Contact not found."
        except IndexError:
            return "Error: Contact not found."
        except AttributeError:
            return "Error: Contact not found."
    return inner


def parse_input(user_input):
    """
    Parses user input into a command and arguments.
    """
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, args


@input_error
def add_contact(args, book: AddressBook):
    """
    Adds a new contact or a new phone to an existing contact.
    """
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."

    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."

    record.add_phone(phone)

    return message


@input_error
def change_contact(args, book: AddressBook):
    """
    Changes an existing phone number for a contact.
    """
    name, old_phone, new_phone = args
    record = book.find(name)
    record.edit_phone(old_phone, new_phone)

    return f"Phone number updated for {name}."


@input_error
def show_phone(args, book: AddressBook):
    """
    Shows all phone numbers for a specific contact.
    """
    name = args[0]
    record = book.find(name)
    return f"{name}'s phones: {'; '.join(p.value for p in record.phones)}"


@input_error
def delete_contact(args, book: AddressBook):
    """
    Deletes a contact from the address book.
    """
    name = args[0]
    book.delete(name)
    return f"Contact {name} deleted."


@input_error
def show_all(args, book: AddressBook):
    """
    Displays all contacts in the address book.
    """
    if not book.data:
        return "Address book is empty."
    return "\n".join(str(record) for record in book.data.values())


@input_error
def add_birthday(args, book: AddressBook):
    """
    Adds a birthday to a specific contact.
    """
    name, birthday_str = args
    record = book.find(name)
    record.add_birthday(birthday_str)
    return f"Birthday added for {name}."


@input_error
def show_birthday(args, book: AddressBook):
    """
    Shows the birthday of a specific contact.
    """
    name = args[0]
    record = book.find(name)

    if record.birthday:
        return f"{name}'s birthday: {record.birthday.value.strftime('%d.%m.%Y')}"
    else:
        return f"{name}'s birthday is not set."


@input_error
def birthdays(args, book: AddressBook):
    """
    Shows upcoming birthdays for the next week.
    """
    upcoming = book.get_upcoming_birthdays()

    if not upcoming:
        return "No upcoming birthdays in the next week."

    lines = ["Upcoming birthdays:"]
    for entry in upcoming:
        lines.append(f"Congratulate {entry['name']} on {
                     entry['congratulation_date']}")

    return "\n".join(lines)


def show_help():
    """
    Displays the help message with all available commands and their usage.
    """
    print("\nAvailable commands:")
    print("  hello                                 - Get a greeting from the bot.")
    print("  add [name] [phone]                    - Add a new contact or a new phone to an existing contact. A phone number must be 10 digits long and contain digits only.")
    print("  change [name] [old phone] [new phone] - Change a phone number for a contact. A phone number must be 10 digits long and contain digits only.")
    print(
        "  phone [name]                          - Show all phone numbers for a contact.")
    print(
        "  delete [name]                         - Delete a contact from the address book.")
    print("  all                                   - Show all contacts in the address book.")
    print(
        "  add-birthday [name] [DD.MM.YYYY]      - Add a birthday for a contact.")
    print(
        "  show-birthday [name]                  - Show the birthday for a contact.")
    print("  birthdays                             - Show upcoming birthdays for the next week.")
    print("  help                                  - Show this help message.")
    print("  close, exit                           - Close the program.\n")


def main():
    """
    Main function for the assistant bot.
    """
    book = load_data()
    print("Welcome to the assistant bot!")
    show_help()

    while True:
        try:
            user_input = input("Enter a command: ")
            if not user_input:
                continue

            command, args = parse_input(user_input)

            if command in ["close", "exit"]:
                save_data(book)
                print("Good bye!")
                break

            elif command == "hello":
                print("How can I help you?")

            elif command == "help":
                show_help()

            elif command == "add":
                print(add_contact(args, book))

            elif command == "change":
                print(change_contact(args, book))

            elif command == "phone":
                print(show_phone(args, book))

            elif command == "delete":
                print(delete_contact(args, book))

            elif command == "all":
                print(show_all(args, book))

            elif command == "add-birthday":
                print(add_birthday(args, book))

            elif command == "show-birthday":
                print(show_birthday(args, book))

            elif command == "birthdays":
                print(birthdays(args, book))

            else:
                print("Invalid command. Type 'help' to see available commands.")

        except EOFError:
            # Handle Ctrl+D (End of File)
            save_data(book)
            print("\nGood bye!")
            break
        except KeyboardInterrupt:
            # Handle Ctrl+C
            save_data(book)
            print("\nGood bye!")
            break
        except Exception as e:
            # Catch any other unexpected errors
            logging.error(f"An unexpected error occurred: {e}")
            print("An unexpected error occurred. Please try again.")


if __name__ == '__main__':
    main()
