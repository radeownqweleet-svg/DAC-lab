# Discretionary access control (DAC) model
# Run: python dac.py --variant 15 --seed 5
import argparse
import random

# variant: (users, objects), Appendix A
VARIANTS = {
    1: (5, 5), 2: (4, 4), 3: (5, 4), 4: (6, 5), 5: (7, 6), 6: (8, 3),
    7: (9, 4), 8: (10, 4), 9: (3, 5), 10: (4, 6), 11: (5, 3), 12: (6, 4),
    13: (7, 4), 14: (8, 5), 15: (9, 6), 16: (10, 3), 17: (3, 4), 18: (4, 4),
    19: (5, 5), 20: (6, 6), 21: (7, 3), 22: (8, 4), 23: (9, 4), 24: (10, 5),
    25: (3, 6), 26: (4, 3), 27: (5, 4), 28: (6, 4), 29: (6, 5), 30: (8, 6),
}
USERS = ["Administrator", "Guest", "Ivanov", "Petrenko", "Akhmetov",
         "Omarov", "Sadykov", "Kim", "Cybulenko", "Nurlanov"]
OBJECTS = ["File_1", "File_2", "CD-RW", "Flash_Drive", "File_3", "File_4"]

# a cell is the sum of these numbers, 7 = full access, 0 = no access
RIGHTS = {"read": 4, "write": 2, "delegate": 1}


def has_right(user, obj, right):
    return matrix[user][obj] // RIGHTS[right] % 2 == 1


def print_matrix():
    print("Access matrix (3-bit codes):")
    print(" " * 15 + "".join(name.ljust(13) for name in objects))
    for user, row in zip(users, matrix):
        print(user.ljust(15) + "".join(f"{v} ({v:03b})".ljust(13) for v in row))
    print()


def show_rights(user):
    print("Your permissions:")
    for obj in range(len(objects)):
        if matrix[user][obj] == 0:
            text = "Full Denial"
        elif matrix[user][obj] == 7:
            text = "Full Access"
        else:
            names = []
            if has_right(user, obj, "read"):
                names.append("Read")
            if has_right(user, obj, "write"):
                names.append("Write")
            if has_right(user, obj, "delegate"):
                names.append("Delegate Rights")
            text = ", ".join(names)
        print(f"  {obj + 1}. {objects[obj]}: {text}")


def find_user(name):
    for i in range(len(users)):
        if users[i].lower() == name.strip().lower():
            return i
    return None


def ask_object(question):
    answer = input(question).strip()
    if answer.isdecimal() and 1 <= int(answer) <= len(objects):
        return int(answer) - 1
    print("Error: there is no such object.")
    return None


def access(user, right):
    obj = ask_object("Which object is the operation performed on? ")
    if obj is None:
        return
    if has_right(user, obj, right):
        print("Operation succeeded.")
    else:
        print("Operation denied. You do not have permission to perform this action.")


def grant(user):
    obj = ask_object("For which object is the right being granted? ")
    if obj is None:
        return
    if not has_right(user, obj, "delegate"):
        print("Operation denied. You do not have permission to perform this action.")
        return

    right = input("Which right is being granted? ").strip().lower()
    if right not in RIGHTS:
        print("Error: unknown right. Use read, write or delegate.")
        return
    if not has_right(user, obj, right):
        print("Operation denied. You cannot grant a right you do not have.")
        return

    target = find_user(input("To which user is the right being granted? "))
    if target is None:
        print("Error: there is no such user.")
        return
    # add the right only if the user does not have it yet
    if not has_right(target, obj, right):
        matrix[target][obj] += RIGHTS[right]
    print("Operation succeeded.")


def session(user):
    print("Identification succeeded. Welcome to the system.")
    show_rights(user)
    while True:
        command = input("Awaiting your commands> ").strip().lower()
        if command == "quit":
            print(f"Session for user {users[user]} ended. Goodbye!\n")
            return
        elif command == "read" or command == "write":
            access(user, command)
        elif command == "grant":
            grant(user)
        elif command == "rights":
            show_rights(user)
        elif command != "":
            print("Unknown command. Use read, write, grant, rights or quit.")


parser = argparse.ArgumentParser()
parser.add_argument("--variant", type=int, default=15, choices=VARIANTS, metavar="1-30")
parser.add_argument("--seed", type=int, help="get the same random matrix every time")
args = parser.parse_args()

user_count, object_count = VARIANTS[args.variant]
users = USERS[:user_count]
objects = OBJECTS[:object_count]

# the first user is the administrator
random.seed(args.seed)
matrix = [[7] * object_count]
for i in range(user_count - 1):
    matrix.append([random.randint(0, 7) for j in range(object_count)])

print(f"Variant {args.variant}: {user_count} subjects, {object_count} objects")
print_matrix()
print("Type exit instead of a user name to close the program.\n")
try:
    while True:
        name = input("User: ")
        if name.strip().lower() == "exit":
            print_matrix()
            break
        user = find_user(name)
        if user is None:
            print("Identification failed. Unknown user.\n")
        else:
            session(user)
except (EOFError, KeyboardInterrupt):
    print("\nProgram closed.")
