import sys
from store import load, save


def add(items, text):
    items.append({"text": text, "done": False})


def done(items, n):
    items[n]["done"] = True


def show(items):
    for i, item in enumerate(items):
        mark = "x" if item["done"] else " "
        print(f"{i}. [{mark}] {item['text']}")


def main(argv):
    items = load()
    cmd = argv[1] if len(argv) > 1 else "list"
    if cmd == "add":
        add(items, " ".join(argv[2:]))
    elif cmd == "done":
        done(items, int(argv[2]))
    show(items)
    save(items)


if __name__ == "__main__":
    main(sys.argv)
