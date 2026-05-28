from functools import wraps
from collections import UserDict

# Colors
RED = "\033[91m"
GREEN = "\033[92m"
GRAY = "\033[90m"
BLUE = "\033[94m"
RESET = "\033[0m"


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, value):
        if not self.validate_phone(value):
            raise ValueError("Phone number must contain exactly 10 digits")

        super().__init__(value)

    @staticmethod
    def validate_phone(phone):
        return phone.isdigit() and len(phone) == 10


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []

    def add_phone(self, phone_number):
        phone = Phone(phone_number)
        self.phones.append(phone)

    def remove_phone(self, phone_number):
        phone = self.find_phone(phone_number)

        if phone:
            self.phones.remove(phone)

    def edit_phone(self, old_number, new_number):
        phone = self.find_phone(old_number)

        if not phone:
            raise ValueError(f"Phone {old_number} not found in record.")

        new_phone = Phone(new_number)
        phone.value = new_phone.value

    def find_phone(self, phone_number):
        for phone in self.phones:
            if phone.value == phone_number:
                return phone

        return None

    def __str__(self):
        phones = "; ".join(phone.value for phone in self.phones)
        return f"Contact name: {self.name.value}, phones: {phones}"


class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]


# Decorator

def input_error(func):
    """Decorator for handling command errors."""

    @wraps(func)
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)

        except KeyError:
            return f"\n{RED}Contact not found.{RESET}"

        except IndexError:
            return f"\n{RED}Enter the argument for the command.{RESET}"

        except ValueError as error:
            return f"\n{RED}{error}{RESET}"

    return inner


# Command parser

def parse_input(user_input):
    parts = user_input.strip().split()

    if not parts:
        return "", []

    cmd = parts[0].lower()
    args = parts[1:]

    return cmd, args


# Help menu

def show_help():
    return f"""
{GRAY}
----------
Available commands:
hello                                    - greeting
add [name] [phone]                       - add new contact
change [name] [old] [new]                - change phone
phone [name]                             - show phone numbers
all                                      - show all contacts
close or exit                            - exit the program
----------{RESET}
"""


# Commands

@input_error
def add_contact(args, book):
    if len(args) < 2:
        raise IndexError

    name, phone = args

    record = book.find(name)

    if record:
        record.add_phone(phone)
    else:
        record = Record(name)
        record.add_phone(phone)
        book.add_record(record)

    return f"\n{GREEN}Contact added.{RESET}"


@input_error
def change_contact(args, book):
    if len(args) < 3:
        raise IndexError

    name, old_phone, new_phone = args

    record = book.find(name)

    if not record:
        raise KeyError

    record.edit_phone(old_phone, new_phone)

    return f"\n{GREEN}Contact updated.{RESET}"


@input_error
def show_phone(args, book):
    if len(args) < 1:
        raise IndexError

    name = args[0]

    record = book.find(name)

    if not record:
        raise KeyError

    phones = "; ".join(phone.value for phone in record.phones)

    return f"\n{GREEN}{phones}{RESET}"


def show_all(book):
    if not book.data:
        return f"\n{RED}No contacts saved.{RESET}"

    result = ""

    for record in book.data.values():
        result += f"{record}\n"

    return "\n" + result.strip()


# Main program

def main():
    book = AddressBook()

    print(f"\n{BLUE}Welcome to the assistant bot!{RESET}")

    while True:
        print(show_help())

        user_input = input("\nEnter a command: ")

        if not user_input.strip():
            print(f"\n{RED}Invalid command.{RESET}")
            continue

        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            print(f"\n{BLUE}Good bye!{RESET}")
            break

        elif command == "hello":
            print(f"\n{GREEN}How can I help you?{RESET}")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all(book))

        else:
            print(f"\n{RED}Invalid command.{RESET}")


if __name__ == "__main__":
    main()