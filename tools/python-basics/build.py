"""Builds the Python Basics sheet: sheets/python-basics/sheet.json and about.json.

    python3 tools/python-basics/build.py

Edit the text here, not the JSON. Every example is run by verify.py.

In the examples, a comment written "#> value" is the value the line gives, or what it
prints, and "#@ value" is what the variable at the start of the line holds afterwards.
verify.py checks both. On the sheet, each is shown as a plain "# value" comment.

Each example is a code block in its entry's detail. Answers stay as text: the format
doesn't allow code blocks in them.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SHEET_DIR = ROOT / "sheets" / "python-basics"

MARKER = re.compile(r"#[>@] ")


class Entry:
    """One idea. `answer` is a line of code (or a short line of text if `answer_is_code`
    is False). `code` is a longer example, shown as a code block, and `note` the explanation
    and common mistake.

    For verify.py: `setup` runs first, hidden. `stdin` is what input() reads.
    `syntax_error` means `code` must fail to compile with that message, instead of run.
    `shell` means the code is shell commands, which verify.py runs separately.
    `output` is what running `code` as a script prints, shown after it in its own block.
    """

    def __init__(self, id, label, answer, code=None, note=None, alt=(), answer_is_code=True,
                 setup="", stdin="", syntax_error=None, shell=False, run_answer=True, output=None):
        self.id, self.label, self.answer, self.code, self.note = id, label, answer, code, note
        self.output = output
        self.alt, self.answer_is_code, self.setup, self.stdin = list(alt), answer_is_code, setup, stdin
        self.syntax_error, self.shell = syntax_error, shell
        self.run_answer = run_answer and answer_is_code and not shell and not syntax_error

    def to_json(self):
        entry = {"id": self.id, "label": self.label}
        alt = []  # each alt name once, and not the label again
        for name in self.alt:
            if name.lower() not in [self.label.lower()] + [a.lower() for a in alt]:
                alt.append(name)
        if alt:
            entry["alt"] = alt
        entry["answer"] = [{"text": shown(self.answer)}]
        detail = []
        if self.code:
            language = "bash" if self.shell else "python"
            detail.append({"code": {"text": shown(self.code.strip("\n")), "language": language}})
        if self.output:
            detail.append({"code": {"text": self.output.strip("\n"), "title": "Output"}})
        if self.note:
            detail.append({"text": self.note})
        if detail:
            entry["detail"] = detail
        return entry


def shown(code):
    """The code as the reader sees it: the checking markers become plain comments."""
    return MARKER.sub("# ", code)


E = Entry

SECTIONS = [
    ("basics", "The basics", [
        E("variables", "Variables", 'age = 42',
          code='''
name = "Ada"
age = 36
age = age + 1
x, y = 1, 2
print(name, age)  #> Ada 37
''',
          note="A variable is made the first time you give it a value. There's no keyword and no type to declare, and the same name can later hold a different type. Names can hold letters, digits and underscores, can't start with a digit, and are case-sensitive: Age and age are two variables.\n\nWatch out: = gives a value, == compares two values.",
          alt=["Assignment", "Assign a value", "Declare a variable", "var", "let"]),
        E("print", "Print to the screen", 'print("Total:", 5)  #> Total: 5',
          code='''
print("a", "b", "c")      #> a b c
print("a", "b", sep="-")  #> a-b
print("Loading", end="")  # no new line after it
print()                   # just a new line
''',
          note="print puts a space between each thing it's given and a new line at the end. sep= and end= change them. It accepts any type, so there's no need to convert numbers first.\n\nWatch out: print needs brackets. print \"hi\" is Python 2, and is a SyntaxError in Python 3.",
          alt=["Output", "Display", "Console", "echo", "printf", "console.log"]),
        E("input", "Ask the user for input", 'name = input("Your name? ")',
          code='''
name = input("Your name? ")
age = int(input("Age? "))
print(age + 1)  #> 42
''',
          stdin="Ada\n41\n",
          note="input shows the prompt, waits for the user to press Enter, and gives back what they typed as a string, without the new line.\n\nWatch out: it's always a string, even if they typed a number. Convert it with int() or float() before doing sums: \"41\" + 1 is a TypeError.",
          alt=["Read input", "Keyboard", "Prompt", "stdin", "raw_input"]),
        E("comments", "Comments", '# A comment runs from the hash to the end of the line',
          code='''
x = 5  # a comment after some code

# Python has no block comment,
# so start each line with a hash.
''',
          note="Python ignores everything after a # on a line, unless the # is inside a string. Use comments to say why, not what.\n\nA string in triple quotes on a line of its own does nothing, so it's sometimes used as a comment over several lines. At the top of a function, it's the function's docstring: see Functions.",
          alt=["Comment", "Hash", "#", "Comment out", "Block comment", "Multi-line comment"]),
        E("indentation", "Indentation and blocks", '4 spaces for each level, after a line that ends in a colon',
          answer_is_code=False,
          code='''
if x > 0:
    print("positive")      #> positive
    print("still in the if")  #> still in the if
print("after the if")      #> after the if

def todo():
    pass                   # an empty block
''',
          setup="x = 3",
          note="Python uses indentation where other languages use braces: the indented lines under a line ending in : are its block, and the block ends where the indentation does. Use 4 spaces for each level.\n\nWatch out: forgetting to indent gives IndentationError: expected an indented block. Mixing tabs and spaces can give TabError. A block can't be empty, so write pass as a placeholder.",
          alt=["Indent", "Whitespace", "Blocks", "Braces", "Curly brackets", "pass", "IndentationError"]),
        E("type", "Find the type of a value", 'type(3.5)  #> <class \'float\'>',
          code='''
type(42)              #> <class 'int'>
type("42")            #> <class 'str'>
isinstance(42, int)   #> True
isinstance(True, int) #> True
''',
          note="type() is handy for finding out why a value doesn't behave as expected, such as a number that's really a string. To test a type in code, use isinstance(), which also accepts a tuple of types: isinstance(x, (int, float)).\n\nA bool is a kind of int, which is why isinstance(True, int) is True.",
          alt=["Type", "isinstance", "typeof", "What type is it", "Data type", "Class"]),
        E("arithmetic", "Arithmetic", '7 / 2  #> 3.5',
          code='''
7 + 2    #> 9
7 - 2    #> 5
7 * 2    #> 14
7 / 2    #> 3.5
7 // 2   #> 3
-7 // 2  #> -4
7 % 2    #> 1
2 ** 10  #> 1024
n = 5
n += 1   #@ 6
''',
          note="/ always gives a float, even for 6 / 2 (3.0). // divides and rounds down, towards minus infinity, so -7 // 2 is -4. % is the remainder, ** is to the power of. Brackets and the usual order of operations apply.\n\nThere's no ++ or --: write n += 1 or n -= 1. Dividing by zero is a ZeroDivisionError.",
          alt=["Maths", "Operators", "Division", "Integer division", "Floor division", "Modulo", "Remainder", "Power"]),
        E("naming", "Naming style", 'total_price = 10  # snake_case for variables and functions',
          code='''
MAX_SIZE = 100          # a constant: capitals

def total_price(items):  # function: snake_case
    ...

class ShoppingBasket:   # class: CapWords
    ...
''',
          note="These are the conventions of PEP 8, Python's style guide, which most Python code follows. Python doesn't enforce them, and a \"constant\" can still be changed.\n\nAvoid naming a variable after a built-in, such as list, str, sum or input: it hides the built-in for the rest of the file, so a later list(...) fails with TypeError: 'list' object is not callable.",
          alt=["PEP 8", "Style guide", "snake_case", "CamelCase", "Constants", "Variable names"]),
        E("help", "Get help inside Python", 'help(str.split)',
          code='''
help(len)         # how to use a function
dir("text")       # every method a string has
''',
          note="help() shows a function's or module's documentation. Press q to leave it. dir() lists the names an object has, such as all its methods. Both work in the interactive shell, which you start by running python3 (py on Windows) with no file name.",
          alt=["help", "dir", "Documentation", "REPL", "Interactive shell"], run_answer=False),
    ]),

    ("types", "Types", [
        E("int", "Whole numbers (int)", 'count = 42',
          code='''
1_000_000         #> 1000000
2 ** 100          #> 1267650600228229401496703205376
0xff              #> 255
0b101             #> 5
abs(-3)           #> 3
''',
          note="An int can be as big as memory allows: it never overflows. Underscores in a number are only there to make it easier to read. 0x, 0o and 0b start a number written in hex, octal and binary.",
          alt=["Integer", "int", "Whole number", "Big numbers", "Hex", "Binary"]),
        E("float", "Decimal numbers (float)", 'price = 9.99',
          code='''
0.1 + 0.2                    #> 0.30000000000000004
import math
math.isclose(0.1 + 0.2, 0.3) #> True
round(2.675, 2)              #> 2.67
round(2.5)                   #> 2
round(3.5)                   #> 4
1.5e3                        #> 1500.0
''',
          note="A float is stored in binary, so most decimals are only close: 0.1 + 0.2 isn't exactly 0.3. Compare floats with math.isclose(), not ==. round() takes halves to the even number, so round(2.5) is 2, and round(2.675, 2) is 2.67 because 2.675 is really stored as a shade under it.\n\nFor money, count in whole pennies as ints, or use the decimal module.",
          alt=["Float", "Decimal", "Floating point", "Real number", "Rounding", "round", "0.1 + 0.2"]),
        E("str", "Text (str)", 'name = "Ada"  # or \'Ada\'',
          code='''
a = 'single quotes'
b = "double quotes can hold 'single'"
c = """triple quotes
can span lines"""
d = "tab:\\there, new line:\\n"
e = r"C:\\new\\folder"   # raw: backslashes kept
''',
          note="Single and double quotes work the same: pick one and use the other inside it. A backslash starts an escape, such as \\n for a new line and \\t for a tab; a raw string (r before the quote) keeps backslashes as they are, which helps with Windows paths and regular expressions.\n\nStrings can't be changed in place. Every string method gives back a new string. See the Strings section.",
          alt=["String", "str", "Text", "Quotes", "Escape characters", "Raw string", "Multi-line string"]),
        E("bool", "True and False (bool)", 'done = True',
          code='''
3 > 2            #> True
True and False   #> False
True + True      #> 2
''',
          note="The two values are True and False, with capital letters. Comparisons give a bool. A bool is a kind of int, with True as 1 and False as 0, so sum() of a list of bools counts the True ones.\n\nWatch out: true and false in lower case are a NameError.",
          alt=["Boolean", "bool", "True", "False", "true", "false"]),
        E("none", "No value (None)", 'result = None',
          code='''
def greet():
    print("hi")        #> hi

result = greet()       # no return, so None
result is None         #> True
nums = [3, 1, 2]
nums = nums.sort()     # sort() gives back None
nums                   #> None
''',
          note="None stands for \"no value\", like null or nil in other languages. A function without a return gives back None, and so do methods that change something in place, such as list.sort().\n\nTest for it with is None or is not None, not == None.",
          alt=["None", "null", "nil", "Nothing", "Empty value", "NoneType"]),
        E("converting", "Convert between types", 'int("42")  #> 42',
          code='''
int("42")      #> 42
float("3.5")   #> 3.5
str(42)        #> '42'
int(3.99)      #> 3
int("3.5")     #> ValueError: invalid literal for int() with base 10: '3.5'
int(float("3.5"))  #> 3
int("ff", 16)  #> 255
bool("False")  #> True
list("abc")    #> ['a', 'b', 'c']
''',
          note="Each type's name converts to it. int() drops the fraction rather than rounding (use round() to round), and can't read a string with a decimal point in it. Converting text that isn't a number is a ValueError.\n\nWatch out: bool() of any string except \"\" is True, even \"False\".",
          alt=["Convert", "Cast", "Type conversion", "parseInt", "String to number", "Number to string", "int()", "str()"]),
        E("truthiness", "True or false in an if", 'if items:  # true if items isn\'t empty',
          code='''
items = [1]
if items:    # true if items isn't empty
    print("not empty")  #> not empty

bool(0)      #> False
bool(0.0)    #> False
bool("")     #> False
bool([])     #> False
bool({})     #> False
bool(None)   #> False
bool("0")    #> True
bool([0])    #> True
bool(-1)     #> True
''',
          note="False, None, zero and anything empty (\"\", [], (), {}, set(), range(0)) count as false in an if or while. Everything else counts as true. So write if items: rather than if len(items) > 0:.\n\nWatch out: if x: is also false when x is 0. If 0 is a valid value, write if x is not None:.",
          alt=["Truthy", "Falsy", "Truthiness", "Empty", "Is it empty", "bool()"], setup="items = [1]", run_answer=False),
    ]),

    ("strings", "Strings", [
        E("f-strings", "Put values in a string (f-strings)", 'f"Hello, {name}!"',
          code='''
name, n = "Ada", 3
f"{name} has {n} cats"   #> 'Ada has 3 cats'
f"{n * 2} paws each"     #> '6 paws each'
f"{n=}"                  #> 'n=3'
f"{{braces}}"            #> '{braces}'
''',
          setup='name = "Ada"',
          note="An f before the quote lets you put any expression in braces, and its value is put into the string. {n=} shows the name and the value, which helps when debugging (3.8+). To show a brace itself, double it.\n\nWatch out: without the f, the braces are printed as they are. Before Python 3.12, the quotes inside the braces must differ from the ones around the string.",
          alt=["f-string", "Format", "String interpolation", "Template string", "Formatted string", "format()"]),
        E("format-spec", "Format numbers and padding", 'f"{3.14159:.2f}"  #> \'3.14\'',
          code='''
x = 1234.5678
f"{x:.2f}"       #> '1234.57'
f"{x:,.2f}"      #> '1,234.57'
f"{0.256:.1%}"   #> '25.6%'
f"{42:5}"        #> '   42'
f"{42:05}"       #> '00042'
f"{'hi':<5}|"    #> 'hi   |'
f"{'hi':>5}"     #> '   hi'
f"{'hi':^6}"     #> '  hi  '
f"{255:x}"       #> 'ff'
f"{5:08b}"       #> '00000101'
''',
          note="After a colon in the braces comes the format. .2f is 2 decimal places, a comma adds thousands separators, % shows a percentage, a number on its own is the width, a 0 before it pads with zeros, and < > ^ line text up left, right and centre. x and b show hex and binary.\n\nThe same formats work in format(x, \".2f\") and \"{:.2f}\".format(x).",
          alt=["Decimal places", ".2f", "Format specifier", "Padding", "Align", "Thousands separator", "Percentage", "Leading zeros"]),
        E("str-index", "Get one character", 's[0]  # the first character',
          code='''
s = "Python"
s[0]     #> 'P'
s[1]     #> 'y'
s[-1]    #> 'n'
s[6]     #> IndexError: string index out of range
''',
          setup='s = "Python"',
          note="Counting starts at 0, so the last character of a 6-letter string is s[5]. Negative indexes count back from the end: -1 is the last.\n\nWatch out: a string can't be changed, so s[0] = \"J\" is a TypeError. Make a new one instead: \"J\" + s[1:].",
          alt=["Index", "Character", "charAt", "First letter", "Last letter", "Negative index"]),
        E("str-slice", "Slice a string", 's[start:stop:step]',
          answer_is_code=False,
          code='''
s = "Python"
s[0:2]    #> 'Py'
s[2:]     #> 'thon'
s[:-1]    #> 'Pytho'
s[-3:]    #> 'hon'
s[::2]    #> 'Pto'
s[::-1]   #> 'nohtyP'
s[10:]    #> ''
''',
          note="A slice runs from start up to, but not including, stop, so s[0:2] is two characters. Leave out start to begin at the start, or stop to go to the end. A step of -1 goes backwards, which reverses it.\n\nA slice never raises an IndexError: a range past the end is just shorter, or empty. Slicing works the same way on lists and tuples.",
          alt=["Slice", "Substring", "substr", "Reverse a string", "Last n characters", "First n characters"]),
        E("len", "Length", 'len("hello")  #> 5',
          code='''
len("")            #> 0
len([1, 2, 3])     #> 3
len({"a": 1})      #> 1
''',
          note="len() works on strings, lists, tuples, dicts, sets and ranges. It's a function, not a method: there's no s.length or s.len().\n\nlen() of an int is a TypeError: object of type 'int' has no len().",
          alt=["Length", "Size", "Count characters", ".length", "How long"]),
        E("split", "Split a string into a list", '"a,b,c".split(",")  #> [\'a\', \'b\', \'c\']',
          code='''
"one  two\\tthree".split()   #> ['one', 'two', 'three']
"a,b,,c".split(",")         #> ['a', 'b', '', 'c']
"key=a=b".split("=", 1)     #> ['key', 'a=b']
"line 1\\nline 2".splitlines()  #> ['line 1', 'line 2']
''',
          note="With no argument, split() splits on any run of spaces, tabs and new lines, and ignores them at the ends. With a separator, it splits on exactly that, so two separators in a row give an empty string. A second argument limits how many splits are made.",
          alt=["Split", "Explode", "Tokenise", "Words", "String to list", "splitlines"]),
        E("join", "Join a list into a string", '", ".join(["a", "b", "c"])  #> \'a, b, c\'',
          code='''
"-".join(["2025", "01", "31"])        #> '2025-01-31'
"".join(["a", "b", "c"])              #> 'abc'
", ".join(str(n) for n in [1, 2, 3])  #> '1, 2, 3'
",".join([1, 2])                      #> TypeError: sequence item 0: expected str instance, int found
''',
          note="join is a method of the separator, not of the list, which surprises people coming from other languages.\n\nWatch out: every item must already be a string. Convert numbers first, as in the third example.",
          alt=["Join", "Implode", "Concatenate a list", "List to string", "Glue"]),
        E("strip", "Trim spaces from the ends", '"  hi  ".strip()  #> \'hi\'',
          code='''
"  hi \\n".strip()           #> 'hi'
"  hi ".lstrip()            #> 'hi '
"  hi ".rstrip()            #> '  hi'
"report.txt".removesuffix(".txt")  #> 'report'
"comet.com".strip(".com")   #> 'et'
''',
          note="strip() removes spaces, tabs and new lines from both ends; lstrip() and rstrip() from the left or right only. None of them touch the middle.\n\nWatch out: an argument to strip() is a set of characters, not a word, so .strip(\".com\") also eats the c, o and m of \"comet\". To remove exact text from one end, use removeprefix() or removesuffix() (3.9+).",
          alt=["Trim", "Strip", "Whitespace", "lstrip", "rstrip", "removeprefix", "removesuffix", "Remove new line"]),
        E("replace", "Replace text", '"cat".replace("c", "h")  #> \'hat\'',
          code='''
s = "a-b-c"
s.replace("-", "+")      #> 'a+b+c'
s.replace("-", "+", 1)   #> 'a+b-c'
s.replace("-", "")       # on its own, changes nothing
s                        #> 'a-b-c'
s = s.replace("-", "")
s                        #> 'abc'
''',
          note="replace() swaps every match, or only the first few if you give a count. It's case-sensitive and matches plain text. For patterns, see the re module.\n\nWatch out: like every string method, it gives back a new string and leaves the original alone, so keep the result.",
          alt=["Replace", "Substitute", "Find and replace", "Remove characters", "sub"]),
        E("case", "Upper and lower case", '"Hello".upper()  #> \'HELLO\'',
          code='''
"Hello".upper()        #> 'HELLO'
"Hello".lower()        #> 'hello'
"hello world".title()  #> 'Hello World'
"hello world".capitalize()  #> 'Hello world'
"Straße".casefold()    #> 'strasse'
"Yes".lower() == "yes" #> True
''',
          note="To compare text without caring about case, lower both sides, or use casefold(), which also handles letters such as the German ß.\n\ntitle() capitalises after any non-letter, so \"it's\" becomes \"It'S\".",
          alt=["Uppercase", "Lowercase", "Capitalise", "Title case", "Case-insensitive", "casefold", "toUpperCase"]),
        E("startswith", "Starts or ends with", '"data.csv".endswith(".csv")  #> True',
          code='''
"Python".startswith("Py")                #> True
"photo.JPG".lower().endswith((".jpg", ".png"))  #> True
"42".isdigit()                           #> True
"abc".isalpha()                          #> True
"   ".isspace()                          #> True
''',
          note="startswith() and endswith() take a tuple to test several options at once. The is…() methods test every character: isdigit(), isalpha(), isalnum(), isspace(), isupper() and islower(). An empty string gives False for all of them.\n\nisdigit() doesn't accept a minus sign or a decimal point, so \"-1\".isdigit() is False. To check for a number, try int() and catch the ValueError.",
          alt=["startswith", "endswith", "Prefix", "Suffix", "isdigit", "isalpha", "Is it a number"]),
        E("str-in", "Search in a string", '"py" in "happy"  #> True',
          code='''
"py" in "happy"        #> True
"Py" in "happy"        #> False
"happy".find("p")      #> 2
"happy".find("z")      #> -1
"happy".index("z")     #> ValueError: substring not found
"happy".count("p")     #> 2
''',
          note="in tests whether one string is part of another, and is case-sensitive. find() gives the position of the first match, or -1 if there isn't one; index() is the same but raises a ValueError instead.\n\nWatch out: -1 is truthy, so if s.find(x): is wrong. Use if x in s:.",
          alt=["Contains", "in", "find", "index", "Search", "Substring", "includes", "indexOf"]),
        E("str-concat", "Join strings with + and *", '"Hello, " + name',
          code='''
"ab" + "cd"       #> 'abcd'
"-" * 10          #> '----------'
"Age: " + 42      #> TypeError: can only concatenate str (not "int") to str
"Age: " + str(42) #> 'Age: 42'
''',
          setup='name = "Ada"',
          note="+ joins two strings and * repeats one. Python never turns a number into a string for you: convert it with str(), or use an f-string, which is usually clearer.\n\nTo build a long string from many pieces, collect them in a list and \"\".join() it at the end.",
          alt=["Concatenate", "Concatenation", "Plus", "Repeat a string", "Add strings"]),
    ]),

    ("lists", "Lists", [
        E("list-make", "Make a list", 'nums = [3, 1, 2]',
          code='''
empty = []
mixed = [1, "two", 3.0, [4]]
list(range(5))    #> [0, 1, 2, 3, 4]
[0] * 3           #> [0, 0, 0]
[1, 2] + [3]      #> [1, 2, 3]
''',
          note="A list is an ordered collection you can change. It can hold any mix of types, including other lists. Python has no separate array type for everyday use.",
          alt=["List", "Array", "Create a list", "Empty list", "Collection"]),
        E("list-index", "Get or change an item", 'nums[0]  # the first item',
          code='''
nums = [10, 20, 30]
nums[0]          #> 10
nums[-1]         #> 30
nums[1] = 99     #@ [10, 99, 30]
nums[3]          #> IndexError: list index out of range
''',
          setup="nums = [3, 1, 2]",
          note="Indexes start at 0, and negative ones count from the end. Unlike a string, a list can be changed by assigning to an index.\n\nWatch out: you can't add an item by assigning past the end: nums[3] = 40 is an IndexError. Use append().",
          alt=["Index", "Element", "Access", "First item", "Last item", "Negative index"]),
        E("list-slice", "Slice a list", 'nums[1:3]  # items 1 and 2',
          code='''
nums = [0, 1, 2, 3, 4, 5]
nums[1:3]    #> [1, 2]
nums[:2]     #> [0, 1]
nums[-2:]    #> [4, 5]
nums[::2]    #> [0, 2, 4]
nums[::-1]   #> [5, 4, 3, 2, 1, 0]
''',
          setup="nums = [0, 1, 2, 3, 4, 5]",
          note="Slices work as for strings: from start up to, but not including, stop. A slice is a new list, so nums[:] is a quick copy.",
          alt=["Slice", "Sublist", "Reverse a list", "First n items", "Last n items"]),
        E("list-add", "Add items", 'nums.append(4)',
          code='''
nums = [1, 2]
nums.append(3)        #@ [1, 2, 3]
nums.extend([4, 5])   #@ [1, 2, 3, 4, 5]
nums.insert(0, 0)     #@ [0, 1, 2, 3, 4, 5]
nums.append([6, 7])   #@ [0, 1, 2, 3, 4, 5, [6, 7]]
''',
          setup="nums = [3, 1, 2]",
          note="append() adds one item to the end, extend() adds each item of another list (as does +=), and insert() puts an item before the given index.\n\nWatch out: append() of a list adds the whole list as one item, as in the last line. And these methods change the list and give back None, so nums = nums.append(3) loses the list.",
          alt=["append", "extend", "insert", "push", "Add to a list", "Add to the end"]),
        E("list-remove", "Remove items", 'nums.pop()  # remove and give back the last item',
          code='''
nums = [10, 20, 30, 20, 40]
nums.pop()          #> 40
nums.pop(0)         #> 10
nums.remove(20)     #@ [30, 20]
del nums[0]         #@ [20]
nums.remove(99)     #> ValueError: list.remove(x): x not in list
nums.clear()        #@ []
''',
          setup="nums = [3, 1, 2]",
          note="pop() removes by position and gives you the item: the last one, or the one at the index given. remove() removes the first item equal to a value. del removes by position, or a whole slice. clear() empties the list.\n\nWatch out: removing items from a list while looping over it skips some. Build a new list instead, with a comprehension.",
          alt=["pop", "remove", "del", "clear", "Delete from a list", "Remove from a list"]),
        E("sort", "Sort: sort() or sorted()", 'sorted(nums)  # a new list; nums.sort() changes nums',
          code='''
nums = [3, 1, 2]
sorted(nums)                  #> [1, 2, 3]
nums                          #> [3, 1, 2]
nums.sort(reverse=True)       #@ [3, 2, 1]
words = ["pear", "Fig", "apple"]
sorted(words)                 #> ['Fig', 'apple', 'pear']
sorted(words, key=str.lower)  #> ['apple', 'Fig', 'pear']
sorted(words, key=len)        #> ['Fig', 'pear', 'apple']
''',
          setup="nums = [3, 1, 2]",
          note="sorted() works on anything you can loop over and gives back a new list. list.sort() changes the list itself and gives back None. reverse=True sorts largest first, and key= gives a function whose result to sort by.\n\nCapital letters sort before small ones, so use key=str.lower for dictionary order. Sorting a mix of numbers and strings is a TypeError. To reverse without sorting, use reversed() or nums.reverse().",
          alt=["Sort", "sorted", "Order", "Reverse", "key=", "Sort by", "Alphabetical order"]),
        E("copy", "Copy a list, not just name it", 'b = a.copy()  # b = a only gives the same list a second name',
          code='''
a = [1, 2, 3]
b = a            # the same list, two names
b.append(4)
a                #> [1, 2, 3, 4]
c = a.copy()     # or a[:] or list(a)
c.append(5)
a                #> [1, 2, 3, 4]
grid = [[0] * 2] * 2
grid[0][0] = 1
grid             #> [[1, 0], [1, 0]]
''',
          setup="a = [1, 2, 3]",
          note="= never copies: it gives a second name for the same list, so a change through one name shows through the other. The same goes for passing a list to a function.\n\ncopy() is shallow: lists inside the list are still shared, which is why the grid above changes both rows. Make a grid with [[0] * 2 for _ in range(2)], and copy nested lists with copy.deepcopy().",
          alt=["Copy", "Clone", "Alias", "Reference", "Shallow copy", "Deep copy", "deepcopy"]),
        E("list-tools", "Count, total, biggest and smallest", 'sum(nums), min(nums), max(nums)',
          code='''
nums = [3, 1, 4, 1]
len(nums)       #> 4
sum(nums)       #> 9
min(nums)       #> 1
max(nums)       #> 4
nums.count(1)   #> 2
nums.index(4)   #> 2
4 in nums       #> True
''',
          setup="nums = [3, 1, 2]",
          note="sum(), min() and max() work on any collection, and min() and max() also take key=, like sorted(). An average is sum(nums) / len(nums), or statistics.mean(nums).\n\nmin() or max() of an empty list is a ValueError; give default= to avoid it. index() raises a ValueError if the item isn't there.",
          alt=["sum", "min", "max", "count", "Average", "Total", "Largest", "Smallest"]),
    ]),

    ("tuples-sets", "Tuples and sets", [
        E("tuple", "Tuples: a fixed group of values", 'point = (3, 4)',
          code='''
point = (3, 4)
point[0]          #> 3
one = (5,)        # one item needs a comma
type((5))         #> <class 'int'>
point[0] = 9      #> TypeError: 'tuple' object does not support item assignment
''',
          note="A tuple is like a list that can't be changed. Use one for a few values that belong together, such as a point, an RGB colour or a date, and for several values given back by a function. Tuples can be dictionary keys and set items; lists can't.\n\nIt's the comma that makes a tuple, not the brackets: (5) is just 5.",
          alt=["Tuple", "Immutable list", "Pair", "Record", "Coordinates"]),
        E("unpacking", "Unpacking", 'x, y = point',
          code='''
x, y = (3, 4)
a, b = 1, 2
a, b = b, a        # swap
(a, b)             #> (2, 1)
first, *rest = [1, 2, 3]
rest               #> [2, 3]
x, y = [1, 2, 3]   #> ValueError: too many values to unpack (expected 2, got 3)
''',
          setup="point = (3, 4)",
          note="Unpacking gives each item of a tuple or list its own name in one line. It's also how a, b = b, a swaps two values. A name with a * collects any items left over, as a list.\n\nThe number of names must match the number of items, unless one has a *.",
          alt=["Unpack", "Destructuring", "Swap", "Multiple assignment", "Star", "*rest"]),
        E("set", "Sets: unique items", 'seen = {1, 2, 3}',
          code='''
s = {3, 1, 3, 2}
s                    #> {1, 2, 3}
s.add(4)
2 in s               #> True
s.discard(9)         # remove if there; no error
empty = set()        # {} is an empty dict
list(dict.fromkeys(["b", "a", "b"]))  #> ['b', 'a']
''',
          note="A set holds each value only once, in no particular order, and in is very fast, even with millions of items. Items must be things that can't change, such as numbers, strings and tuples.\n\nlist(set(items)) removes duplicates from a list but loses the order; list(dict.fromkeys(items)) keeps it. remove() is an error if the item's missing; discard() isn't.",
          alt=["Set", "Unique", "Remove duplicates", "Deduplicate", "Distinct", "Empty set"]),
        E("set-ops", "Set operations", 'a | b, a & b, a - b, a ^ b',
          code='''
a = {1, 2, 3}
b = {3, 4}
a | b      #> {1, 2, 3, 4}
a & b      #> {3}
a - b      #> {1, 2}
a ^ b      #> {1, 2, 4}
{1, 2} <= a  #> True
''',
          setup="a = {1, 2, 3}\nb = {3, 4}",
          note="| is union (in either), & is intersection (in both), - is difference (in a but not b) and ^ is symmetric difference (in one but not both). <= tests for a subset. Each has a method too, such as a.union(b), which accepts any list, not just a set.",
          alt=["Union", "Intersection", "Difference", "Symmetric difference", "Subset", "Venn"]),
        E("which-collection", "List, tuple, set or dict?", 'List: in order, can change. Tuple: fixed. Set: unique, fast in. Dict: look up by key',
          answer_is_code=False,
          note="Use a list for an ordered sequence you'll add to or sort, such as lines of a file. Use a tuple for a fixed group of values, such as (x, y). Use a set for unique values, or to check membership quickly. Use a dict to look values up by a key, such as a name to a phone number.",
          alt=["Data structures", "Collections", "Which to use", "Choosing a type"]),
    ]),

    ("dicts", "Dictionaries", [
        E("dict-make", "Make a dictionary", 'ages = {"Ada": 36, "Alan": 41}',
          code='''
ages = {"Ada": 36, "Alan": 41}
empty = {}
d = dict(a=1, b=2)
d                               #> {'a': 1, 'b': 2}
dict(zip(["x", "y"], [1, 2]))   #> {'x': 1, 'y': 2}
''',
          note="A dict maps each key to a value. Keys are unique, and must be things that can't change, such as strings, numbers or tuples. Values can be anything. A dict keeps the order its keys were added in (3.7+).",
          alt=["Dictionary", "dict", "Map", "Hash map", "Object", "Associative array", "Key-value"]),
        E("dict-read", "Read a value", 'ages["Ada"]  #> 36',
          code='''
ages = {"Ada": 36}
ages["Ada"]     #> 36
ages["Bob"]     #> KeyError: 'Bob'
''',
          setup='ages = {"Ada": 36, "Alan": 41}',
          note="Square brackets look a key up. A missing key is a KeyError, whose message is just the key. Use get() when a key might be missing.",
          alt=["Look up", "Access", "Get a value", "KeyError"]),
        E("dict-get", "Read with a default: get()", 'ages.get("Bob", 0)  #> 0',
          code='''
ages = {"Ada": 36}
ages.get("Ada")       #> 36
ages.get("Bob")       #> None
counts = {}
for word in ["a", "b", "a"]:
    counts[word] = counts.get(word, 0) + 1
counts                #> {'a': 2, 'b': 1}
''',
          setup='ages = {"Ada": 36, "Alan": 41}',
          note="get() gives the value, or the default if the key isn't there: None if you don't give one. It never raises a KeyError. It's the usual way to count things, as above; collections.Counter does the same in one line.",
          alt=["get", "Default value", "Missing key", "Count", "Counter"]),
        E("dict-change", "Add, change or remove", 'ages["Bob"] = 25',
          code='''
ages = {"Ada": 36}
ages["Bob"] = 25      # adds
ages["Ada"] = 37      # changes
ages                  #> {'Ada': 37, 'Bob': 25}
ages.pop("Bob")       #> 25
del ages["Ada"]       #@ {}
ages.setdefault("Ann", []).append("x")
ages                  #> {'Ann': ['x']}
''',
          setup='ages = {"Ada": 36, "Alan": 41}',
          note="Assigning to a key adds it if it's new, or changes its value if not. pop() removes a key and gives you its value; del just removes it. Both are a KeyError if the key's missing, unless you give pop() a default.\n\nsetdefault() gives a key's value, first adding the default if it's missing: handy for building lists in a dict.",
          alt=["Add a key", "Update", "Delete a key", "pop", "del", "setdefault"]),
        E("dict-loop", "Loop over a dictionary", 'for key, value in ages.items():',
          code='''
ages = {"Ada": 36, "Alan": 41}
for name, age in ages.items():
    print(f"{name} is {age}")   #> Ada is 36, Alan is 41
for name in ages:               # just the keys
    print(name)                 #> Ada, Alan
list(ages.values())             #> [36, 41]
''',
          note="items() gives each key and value together, keys() just the keys and values() just the values. Looping over the dict itself gives the keys. They come in the order they were added.\n\nWatch out: adding or removing keys while looping over a dict is a RuntimeError. Loop over list(ages) instead.",
          alt=["items", "keys", "values", "Iterate", "Loop", "for each"]),
        E("dict-in", "Check for a key", '"Ada" in ages  #> True',
          code='''
"Ada" in ages           #> True
"Bob" in ages           #> False
"Bob" not in ages       #> True
36 in ages              #> False
36 in ages.values()     #> True
''',
          setup='ages = {"Ada": 36, "Alan": 41}',
          note="in checks the keys, and is fast however big the dict is. To check the values, use in ages.values(), which has to look at each one.",
          alt=["Has key", "Key exists", "in", "Contains", "hasOwnProperty"]),
        E("dict-merge", "Merge dictionaries", 'a | b  # 3.9+',
          code='''
a = {"x": 1, "y": 2}
b = {"y": 9, "z": 3}
a | b         #> {'x': 1, 'y': 9, 'z': 3}
{**a, **b}    #> {'x': 1, 'y': 9, 'z': 3}
a.update(b)   #@ {'x': 1, 'y': 9, 'z': 3}
''',
          setup='a = {"x": 1, "y": 2}\nb = {"y": 9, "z": 3}',
          note="| (3.9+) and {**a, **b} make a new dict. update() and |= change the first dict. Where both have a key, the value from the right-hand dict wins.",
          alt=["Merge", "Combine", "update", "Join dictionaries", "Spread", "|"]),
    ]),

    ("control", "Control flow", [
        E("if", "if, elif and else", 'elif temp > 10:  # not else if',
          code='''
temp = 15
if temp > 25:
    print("hot")
elif temp > 10:
    print("mild")     #> mild
else:
    print("cold")

label = "hot" if temp > 25 else "not hot"
label                 #> 'not hot'
''',
          note="It's elif, not else if or elseif. Each line ends in a colon and its block is indented. Only the first branch whose test is true runs. The last two lines show the one-line form, a conditional expression, like ? : in other languages.",
          alt=["if", "elif", "else if", "elseif", "Conditional", "Ternary", "?:"]),
        E("compare", "Compare values", '== != < <= > >=',
          answer_is_code=False,
          code='''
x = 5
1 < x < 10          #> True
x == 5.0            #> True
"apple" < "banana"  #> True
a = [1, 2]
b = [1, 2]
a == b              #> True
a is b              #> False
''',
          note="Comparisons can be chained: 1 < x < 10 means 1 < x and x < 10. Strings compare letter by letter, capitals first. == checks values are equal; is checks two names are the same object, so use is only with None, True and False.\n\nWatch out: if x = 5: is a SyntaxError. Comparing with == is two equals signs.",
          alt=["Equals", "Not equal", "Greater than", "Less than", "is", "Comparison operators", "==="]),
        E("logic", "and, or and not", 'if age >= 18 and not banned:',
          code='''
age, banned = 20, False
age >= 18 and not banned  #> True
x = 0
x == 1 or x == 2     #> False
x == 1 or 2          #> 2
x in (1, 2)          #> False
"" or "default"      #> 'default'
not []               #> True
''',
          setup="age = 20\nbanned = False",
          note="Python spells them as words, not && || !. They stop as soon as the answer is known, and and or give back one of their two values rather than True or False, so name or \"anonymous\" gives a default for an empty name.\n\nWatch out: x == 1 or 2 doesn't test x against 2. It means (x == 1) or 2, which is always truthy. Write x in (1, 2).",
          alt=["and", "or", "not", "&&", "||", "!", "Boolean operators", "Logical operators"]),
        E("for-range", "Loop a number of times", 'for i in range(5):  # 0 to 4',
          code='''
for i in range(3):
    print(i)               #> 0, 1, 2
list(range(2, 10, 3))      #> [2, 5, 8]
list(range(5, 0, -1))      #> [5, 4, 3, 2, 1]
for letter in "abc":
    print(letter)          #> a, b, c
''',
          note="range(stop) counts from 0 up to, but not including, stop. range(start, stop, step) changes the start and the step. for loops over any collection directly, one item at a time.\n\nThere's no need for for i in range(len(items)) just to read items[i]: write for item in items, or use enumerate() if you need the index too.",
          alt=["for", "range", "Loop", "Repeat", "Count", "for each", "Iterate"]),
        E("enumerate", "Loop with a counter: enumerate()", 'for i, item in enumerate(items):',
          code='''
fruit = ["apple", "pear"]
for i, name in enumerate(fruit, start=1):
    print(i, name)    #> 1 apple, 2 pear
''',
          note="enumerate() gives each item with its position, counting from 0 unless you give start=.",
          alt=["enumerate", "Index in a loop", "Counter", "Loop with index"]),
        E("zip", "Loop over two lists together: zip()", 'for name, age in zip(names, ages):',
          code='''
names = ["Ada", "Alan", "Grace"]
ages = [36, 41]
for name, age in zip(names, ages):
    print(name, age)    #> Ada 36, Alan 41
list(zip(names, ages, strict=True))  #> ValueError: zip() argument 2 is shorter than argument 1
''',
          note="zip() pairs up the first items of each list, then the second, and so on. It stops at the end of the shortest list without a word, so Grace is left out above. strict=True (3.10+) makes uneven lengths an error instead.",
          alt=["zip", "Parallel lists", "Pair up", "Loop over two lists"]),
        E("while", "Loop while something is true", 'while n > 0:',
          code='''
n = 3
while n > 0:
    print(n)       #> 3, 2, 1
    n -= 1
''',
          note="A while loop runs its block for as long as the test is true. Python has no do…while: write while True: and break out when you're done.\n\nWatch out: if nothing in the loop changes the test, it loops for ever. Press Ctrl+C to stop it.",
          alt=["while", "Loop", "Infinite loop", "do while", "Repeat until"]),
        E("break-continue", "Leave or skip in a loop", 'break leaves the loop; continue skips to the next time round',
          answer_is_code=False,
          code='''
for n in [1, 2, 3, 4, 5]:
    if n == 2:
        continue
    if n == 4:
        break
    print(n)       #> 1, 3

for n in [1, 3, 5]:
    if n % 2 == 0:
        break
else:
    print("no even numbers")  #> no even numbers
''',
          note="break leaves the loop at once. continue skips the rest of this time round and goes on to the next. Both act on the innermost loop only.\n\nA loop can have an else, which runs if the loop finished without a break, as in the second example.",
          alt=["break", "continue", "Exit a loop", "Skip", "for else", "Next iteration"]),
        E("match", "Choose by value: match (3.10+)", 'match command:',
          code='''
command = "go north"
match command.split():
    case ["quit"]:
        print("Bye")
    case ["go", direction]:
        print("Going", direction)   #> Going north
    case ["look" | "examine"]:
        print("You see a door")
    case _:
        print("Unknown command")
''',
          note="match (3.10+) tries each case in turn and runs the first that fits. Like switch in other languages, but there's no fall-through and no break. | means \"or\", and case _ catches anything left. A case can also take a value apart, as [\"go\", direction] does.\n\nWatch out: a plain name in a case, such as case limit:, matches anything and puts the value in that name. To compare with a constant, use a dotted name, such as Colour.RED.",
          alt=["match", "case", "switch", "Pattern matching", "Structural pattern matching", "select case"]),
        E("walrus", "Assign in an expression := (3.8+)", 'if (n := len(items)) > 10:',
          code='''
items = list(range(12))
if (n := len(items)) > 10:
    print(f"{n} items is too many")   #> 12 items is too many
''',
          note="The \"walrus\" operator := gives a name a value and uses the value in the same expression, which saves working something out twice. It needs brackets in most places. Plain = can't be used inside an expression.",
          alt=["Walrus", ":=", "Assignment expression", "Named expression"]),
    ]),

    ("comprehensions", "Comprehensions", [
        E("list-comp", "Make a list from a list", '[n * 2 for n in nums]',
          code='''
nums = [1, 2, 3, 4]
[n * n for n in nums]              #> [1, 4, 9, 16]
[n for n in nums if n % 2 == 0]    #> [2, 4]
["even" if n % 2 == 0 else "odd" for n in nums]  #> ['odd', 'even', 'odd', 'even']
[x for row in [[1, 2], [3]] for x in row]        #> [1, 2, 3]
''',
          setup="nums = [1, 2, 3]",
          note="A list comprehension builds a list in one line. Read it as \"n * n, for each n in nums\". An if at the end leaves items out; an if…else before the for chooses what each item becomes. Two fors work like nested loops, outer one first, which flattens a list of lists.\n\nIf a comprehension needs more than one line to read, a for loop is clearer.",
          alt=["List comprehension", "map", "filter", "Flatten", "One-line loop"]),
        E("dict-comp", "Make a dictionary in one line", '{name: len(name) for name in names}',
          code='''
names = ["Ada", "Grace"]
{name: len(name) for name in names}   #> {'Ada': 3, 'Grace': 5}
ages = {"Ada": 36, "Alan": 41}
{v: k for k, v in ages.items()}       #> {36: 'Ada', 41: 'Alan'}
{k: v for k, v in ages.items() if v > 40}  #> {'Alan': 41}
''',
          setup='names = ["Ada", "Grace"]',
          note="Like a list comprehension, with key: value in braces. Swapping keys and values, as in the second example, loses some if two keys share a value.",
          alt=["Dict comprehension", "Dictionary comprehension", "Invert a dictionary", "Filter a dictionary"]),
        E("set-comp", "Make a set in one line", '{w.lower() for w in words}',
          code='''
words = ["Cat", "cat", "Dog"]
{w.lower() for w in words}   # {'cat', 'dog'}, in any order
{len(w) for w in words}      #> {3}
{n % 3 for n in range(10)}   #> {0, 1, 2}
''',
          setup='words = ["Cat", "cat", "Dog"]',
          note="Braces without a colon make a set, so duplicates are dropped. The order of a set of strings can differ from one run to the next.",
          alt=["Set comprehension", "Unique values"], run_answer=False),
        E("generator", "Add up without making a list", 'sum(n * n for n in nums)',
          code='''
nums = [1, 2, 3]
sum(n * n for n in nums)           #> 14
any(n > 2 for n in nums)           #> True
all(n > 0 for n in nums)           #> True
max(len(w) for w in ["a", "abc"])  #> 3
''',
          setup="nums = [1, 2, 3]",
          note="With round brackets, it's a generator expression: it makes each value as it's needed instead of building a list, so it saves memory on big inputs. Inside a function call, the call's own brackets are enough. any() is True if any value is truthy, all() if every one is.",
          alt=["Generator expression", "any", "all", "Lazy", "Sum of squares"]),
    ]),

    ("functions", "Functions", [
        E("def", "Define a function", 'def area(width, height):',
          code='''
def area(width, height):
    return width * height

area(3, 4)          #> 12

def min_max(nums):
    return min(nums), max(nums)

lo, hi = min_max([3, 1, 4])
(lo, hi)            #> (1, 4)
''',
          note="def names a function and its parameters. return sends a value back and ends the function at once. A function without a return gives back None. To give back several values, return a tuple and unpack it.\n\nWatch out: print() shows a value but doesn't return it, so result = area(3, 4) is None if area prints instead of returning. A function must be defined before the line that calls it runs.",
          alt=["def", "Function", "return", "Define", "Method", "Return several values"]),
        E("defaults", "Default values for parameters", 'def greet(name, greeting="Hello"):',
          code='''
def greet(name, greeting="Hello"):
    return f"{greeting}, {name}!"

greet("Ada")          #> 'Hello, Ada!'
greet("Ada", "Hi")    #> 'Hi, Ada!'
''',
          note="A parameter with a default can be left out of the call. Parameters with defaults must come after those without.",
          alt=["Default argument", "Optional parameter", "Default value"]),
        E("mutable-default", "The mutable default trap", 'def add(item, items=None):',
          code='''
def bad(item, items=[]):
    items.append(item)
    return items

bad(1)    #> [1]
bad(2)    #> [1, 2]

def good(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items

good(1)   #> [1]
good(2)   #> [2]
''',
          note="A default value is made once, when def runs, not on each call. So a list or dict as a default is shared by every call, and remembers what earlier calls put in it. Use None as the default and make a new list inside the function.",
          alt=["Mutable default argument", "Default list", "Shared default", "Gotcha"]),
        E("keyword-args", "Pass arguments by name", 'connect(host="example.com", port=8080)',
          code='''
def connect(host, port=80, *, timeout=10):
    return f"{host}:{port}, {timeout}s"

connect("example.com", timeout=5)      #> 'example.com:80, 5s'
connect(port=8080, host="localhost")   #> 'localhost:8080, 10s'
connect("a", 1, 2)                     #> TypeError: connect() takes from 1 to 2 positional arguments but 3 were given
''',
          setup='def connect(host, port=80, *, timeout=10):\n    return f"{host}:{port}, {timeout}s"',
          note="Arguments given by name can come in any order, can skip defaults, and make a call easier to read. Parameters after a lone * can only be given by name, like timeout above.\n\nArguments by position must come before arguments by name.",
          alt=["Keyword arguments", "Named arguments", "kwargs", "Keyword-only", "Named parameters"]),
        E("args-kwargs", "Any number of arguments: *args, **kwargs", 'def log(*args, **kwargs):',
          code='''
def show(*args, **kwargs):
    print(args, kwargs)

show(1, 2, colour="red")   #> (1, 2) {'colour': 'red'}
nums = [3, 4]
opts = {"sep": "-"}
print(*nums, **opts)       #> 3-4
''',
          note="*args collects any extra arguments by position into a tuple, and **kwargs any extra by name into a dict. Only the stars matter: args and kwargs are just the usual names.\n\nIn a call, * and ** work the other way round, spreading a list or dict out into separate arguments.",
          alt=["*args", "**kwargs", "Variable arguments", "Varargs", "Splat", "Spread", "Unpack arguments"]),
        E("lambda", "Small unnamed functions: lambda", 'lambda x: x * 2',
          code='''
pairs = [("a", 3), ("b", 2)]
sorted(pairs, key=lambda p: p[1])   #> [('b', 2), ('a', 3)]
double = lambda x: x * 2
double(5)                           #> 10
''',
          note="lambda makes a function of one expression, whose value it returns, without needing a name or return. It's mostly used for key= in sorted(), min() and max().\n\nFor a function you'll give a name to, def is clearer, and PEP 8 recommends it over double = lambda.",
          alt=["lambda", "Anonymous function", "Arrow function", "Inline function", "=>"], run_answer=False),
        E("docstring", "Document a function: docstrings", '"""Say what the function does."""',
          code='''
def area(width, height):
    """Return the area of a rectangle."""
    return width * height

area.__doc__     #> 'Return the area of a rectangle.'
''',
          note="A string as the first line of a function's body is its docstring. help(area) shows it, and so do editors when you use the function. Say what the function does and gives back, rather than how.",
          alt=["Docstring", "Documentation", "Comment a function", "help"], run_answer=False),
        E("type-hints", "Type hints", 'def area(width: float, height: float) -> float:',
          code='''
def area(width: float, height: float) -> float:
    return width * height

names: list[str] = []
age: int | None = None
area("2", 3)   #> '222'
''',
          note="Hints say what types a function expects and gives back. Python itself ignores them when running, as the last line shows, but editors and checkers such as mypy use them to catch mistakes. list[str] needs 3.9+, and int | None 3.10+.",
          alt=["Type hints", "Annotations", "Types", "mypy", "Optional", "Typing"]),
        E("scope", "Variables inside functions", 'global count  # only to change a variable outside the function',
          code='''
count = 0

def bump():
    global count
    count += 1

bump()
count    #> 1
''',
          note="Names given a value inside a function are local to it. A function can read a variable from outside, but assigning to the name makes a new local one instead. global lets it change the outer one, though returning the new value is usually better.\n\nWatch out: without global, count += 1 above is an UnboundLocalError: cannot access local variable 'count' where it is not associated with a value.",
          alt=["Scope", "global", "nonlocal", "Local variable", "UnboundLocalError"], run_answer=False),
    ]),

    ("classes", "Classes", [
        E("class", "A class, in brief", 'class Dog:',
          code='''
class Dog:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return f"{self.name} says woof"

rex = Dog("Rex")
rex.speak()     #> 'Rex says woof'
rex.name        #> 'Rex'
''',
          note="A class is a type you define. __init__ sets up each new object, and self is the object itself: every method takes it first, and Python passes it for you. Attributes are made by assigning to self.something.\n\nWatch out: leaving out self gives TypeError: Dog.speak() takes 0 positional arguments but 1 was given. For a class that only holds data, see @dataclass in the dataclasses module.",
          alt=["Class", "Object", "OOP", "self", "__init__", "Constructor", "Method"]),
    ]),

    ("errors", "Errors", [
        E("try-except", "Catch an error: try and except", 'except ValueError:',
          code='''
text = "abc"
try:
    n = int(text)
except ValueError as e:
    print("Not a number:", e)   #> Not a number: invalid literal for int() with base 10: 'abc'
    n = 0
''',
          note="If a line in try raises the error named, Python jumps to the except block instead of stopping. as e gives you the error, to show its message. Catch several with except (ValueError, TypeError):.\n\nWatch out: catch only the errors you expect. A bare except: or except Exception: also hides real bugs, such as a misspelt name.",
          alt=["try", "except", "catch", "Exception", "Handle errors", "try catch"]),
        E("else-finally", "else and finally", 'finally:  # always runs',
          code='''
try:
    n = int("42")
except ValueError:
    print("Not a number")
else:
    print("Got", n)     #> Got 42
finally:
    print("Done")       #> Done
''',
          note="else runs only if try raised no error, which keeps the try block down to the line that might fail. finally always runs, error or not, even after a return, for tidying up such as closing a connection. For files, with does that for you.",
          alt=["else", "finally", "Cleanup", "try else"]),
        E("raise", "Raise an error", 'raise ValueError("Age can\'t be negative")', run_answer=False,
          code='''
def set_age(age):
    if age < 0:
        raise ValueError(f"age can't be negative: {age}")
    return age

set_age(-1)   #> ValueError: age can't be negative: -1

class OutOfStock(Exception):
    pass
''',
          note="raise stops the function and passes the error up to whoever called it, until a try catches it. Pick the built-in error that fits: ValueError for a bad value, TypeError for the wrong type. Make your own by subclassing Exception, as in the last two lines.\n\nInside an except block, raise on its own raises the same error again.",
          alt=["raise", "throw", "Exception", "Custom exception", "Error"]),
        E("traceback", "Read an error message (traceback)", 'Read it from the bottom: the last line is the error, the lines above say where',
          answer_is_code=False,
          code='''
def average(prices):
    return sum(prices) / len(prices)

print(average([]))
''',
          output='''
Traceback (most recent call last):
  File "/home/ada/shop.py", line 4, in <module>
    print(average([]))
          ~~~~~~~^^^^
  File "/home/ada/shop.py", line 2, in average
    return sum(prices) / len(prices)
           ~~~~~~~~~~~~^~~~~~~~~~~~~
ZeroDivisionError: division by zero
''',
          note="Running the first example, saved as shop.py, prints the second. Python prints a traceback when an error isn't caught. The last line names the error and says what went wrong. Just above it is the line of code that failed, with its file and line number. Further up are the calls that led there, oldest first. Look for the lowest line from your own file: that's usually where to fix it. The ~ and ^ marks underline the part of the line that failed (3.11+).",
          alt=["Traceback", "Stack trace", "Error message", "Debugging", "Line number"]),
        E("err-syntax", "SyntaxError", 'Python can\'t read the code: often a missing colon, bracket or quote',
          answer_is_code=False,
          code='''
if x > 3
    print("big")
''',
          syntax_error="expected ':'",
          note="The example gives SyntaxError: expected ':'. Python checks the whole file before running any of it, so nothing runs. The caret (^) shows where it got confused, but the mistake is often on the line before, such as a bracket that was never closed. Python also gives a SyntaxError for Python 2 code, such as print without brackets.",
          alt=["SyntaxError", "Invalid syntax", "expected ':'", "Missing colon", "unexpected EOF", "was never closed"]),
        E("err-indent", "IndentationError", 'The indentation doesn\'t match: a missing indent, or one too many',
          answer_is_code=False,
          code='''
def greet():
print("hi")
''',
          syntax_error="expected an indented block after function definition on line 1",
          note="The example gives IndentationError: expected an indented block after function definition on line 1. Also common: unexpected indent, for a line indented when it shouldn't be, and unindent does not match any outer indentation level, when a line lines up with nothing above it. Set your editor to put 4 spaces when you press Tab.",
          alt=["IndentationError", "TabError", "unexpected indent", "expected an indented block", "unindent does not match"]),
        E("err-name", "NameError", 'A name isn\'t defined: a typo, or used before it\'s given a value',
          answer_is_code=False,
          code='''
prnt("hi")    #> NameError: name 'prnt' is not defined. Did you mean: 'print'?
''',
          note="Check the spelling and capitals, that the variable was given a value earlier on every path through the code, and that the module was imported. Python often suggests the name you meant. A name made inside a function doesn't exist outside it.",
          alt=["NameError", "is not defined", "Undefined variable", "Did you mean"]),
        E("err-type", "TypeError", 'The wrong type for what you\'re doing',
          answer_is_code=False,
          code='''
"Age: " + 42   #> TypeError: can only concatenate str (not "int") to str
len(5)         #> TypeError: object of type 'int' has no len()
result = None
result[0]      #> TypeError: 'NoneType' object is not subscriptable
def area(w, h):
    return w * h
area(3)        #> TypeError: area() missing 1 required positional argument: 'h'
''',
          note="The message names the types involved. Mixing text and numbers is the commonest cause: convert with str() or int(). 'NoneType' in the message means a value is None, often from a function that didn't return anything, or from a method such as sort() that changes in place. Calling a function with the wrong number of arguments is also a TypeError.",
          alt=["TypeError", "can only concatenate str", "NoneType", "not subscriptable", "not callable", "missing required positional argument"]),
        E("err-value", "ValueError", 'The right type, but a value that can\'t be used',
          answer_is_code=False,
          code='''
int("twelve")   #> ValueError: invalid literal for int() with base 10: 'twelve'
import math
math.sqrt(-1)   #> ValueError: expected a nonnegative input, got -1.0
''',
          note="Most often from int() or float() given text that isn't a number, such as \"\" from an empty input. Catch it with try and except ValueError to ask again. Also from unpacking the wrong number of items.",
          alt=["ValueError", "invalid literal for int()", "could not convert string to float", "Bad value"]),
        E("err-index", "IndexError", 'An index past the end of a list or string',
          answer_is_code=False,
          code='''
nums = [10, 20, 30]
nums[3]        #> IndexError: list index out of range
[][0]          #> IndexError: list index out of range
''',
          note="Indexes run from 0 to len - 1, so a 3-item list has no item 3. Often the result of counting from 1, or of reading the first item of an empty list. Check with if nums: first, or use nums[-1] for the last item.",
          alt=["IndexError", "list index out of range", "Out of bounds", "Off by one"]),
        E("err-key", "KeyError", 'A key that isn\'t in the dictionary',
          answer_is_code=False,
          code='''
ages = {"Ada": 36}
ages["ada"]    #> KeyError: 'ada'
''',
          note="The message is the missing key itself. Check its spelling and case, and its type: the key 1 and the key \"1\" are different. Use get() with a default, or check with in, when a key may be missing.",
          alt=["KeyError", "Missing key", "Dictionary key not found"]),
        E("err-attribute", "AttributeError", 'The value has no method or attribute with that name',
          answer_is_code=False,
          code='''
nums = [1, 2]
nums.push(3)   #> AttributeError: 'list' object has no attribute 'push'
''',
          note="Usually a method from another language, such as push for append or length for len(), or a value of a different type than you thought, often None. Python 3.15 suggests the method you meant. dir(value) lists the names it does have.",
          alt=["AttributeError", "has no attribute", "'NoneType' object has no attribute", "Method not found"]),
        E("err-zero", "ZeroDivisionError", 'Dividing by zero',
          answer_is_code=False,
          code='''
total, count = 10, 0
total / count  #> ZeroDivisionError: division by zero
''',
          note="Also from // and %. Often an average of an empty list. Check the divisor first: total / count if count else 0.",
          alt=["ZeroDivisionError", "division by zero", "Divide by zero"]),
        E("err-file", "FileNotFoundError", 'No file at that path, from where the script is run',
          answer_is_code=False,
          code='''
open("data.txt")   #> FileNotFoundError: [Errno 2] No such file or directory: 'data.txt'
''',
          note="A relative path such as data.txt is looked for in the current working directory, which is where the script was started from, not the folder the script is in. Path(__file__).parent / \"data.txt\" finds a file beside the script. Also check the extension, as Windows hides it by default.",
          alt=["FileNotFoundError", "No such file or directory", "Errno 2", "File not found", "Working directory"]),
        E("err-module", "ModuleNotFoundError", 'The module isn\'t installed, or its name is misspelt',
          answer_is_code=False,
          code='''
import reqeusts   #> ModuleNotFoundError: No module named 'reqeusts'
''',
          note="For a module from PyPI, install it with python3 -m pip install, into the same Python, or the same virtual environment, that runs the script. The name you install can differ from the one you import: pip install pillow gives import PIL.",
          alt=["ModuleNotFoundError", "ImportError", "No module named", "pip install"]),
    ]),

    ("files-modules", "Files and modules", [
        E("read-file", "Read a file", 'with open("notes.txt", encoding="utf-8") as f:',
          code='''
with open("notes.txt", encoding="utf-8") as f:
    text = f.read()          # the whole file

with open("notes.txt", encoding="utf-8") as f:
    for line in f:           # one line at a time
        print(line.rstrip("\\n"))  #> first, second
''',
          setup='open("notes.txt", "w", encoding="utf-8").write("first\\nsecond\\n")',
          note="with closes the file when its block ends, even after an error. Looping over the file gives one line at a time, each still ending in \\n, which rstrip() takes off. f.readlines() gives a list of the lines.\n\nGive encoding=\"utf-8\": until Python 3.15, the default depends on the computer, and on Windows it often isn't UTF-8.",
          alt=["open", "Read a file", "with", "Read lines", "Text file", "encoding", "UTF-8"]),
        E("write-file", "Write a file", 'with open("out.txt", "w", encoding="utf-8") as f:',
          code='''
with open("out.txt", "w", encoding="utf-8") as f:
    f.write("first line\\n")
    print("second line", file=f)

with open("out.txt", "a", encoding="utf-8") as f:
    f.write("added to the end\\n")
''',
          note="\"w\" makes the file, or empties it first if it's already there. \"a\" adds to the end, and \"x\" fails if the file exists. write() doesn't add a new line: put \\n in yourself, or use print(…, file=f).",
          alt=["Write a file", "Append", "Save", "Create a file", "Mode", "w", "a"]),
        E("import", "Import a module", 'import math',
          code='''
import math
math.sqrt(16)       #> 4.0
from math import pi, floor
floor(pi)           #> 3
import datetime as dt
dt.date(2025, 1, 31).year   #> 2025
''',
          note="import math gives you math.anything. from math import pi brings in just that name, and as gives a shorter one. Avoid from module import *, which hides where names came from. Your own file, such as helpers.py beside the script, is imported as import helpers.\n\nWatch out: don't name your own file after a module you use, such as random.py. Python imports your file instead, and random.randint() fails with an AttributeError. Since 3.13, the message suggests renaming the file.",
          alt=["import", "from import", "Module", "Library", "Package", "require", "include"]),
        E("main-guard", "Run code only when the file is run", 'if __name__ == "__main__":',
          code='''
def main():
    print("Running")    #> Running

if __name__ == "__main__":
    main()
''',
          note="__name__ is \"__main__\" when you run the file itself, but the module's name when another file imports it. So code under this line runs when you run the file, and not when you import its functions somewhere else.",
          alt=["__main__", "__name__", "Main function", "Entry point", "Script"]),
        E("random", "Random numbers: random", 'random.randint(1, 6)  # 1 to 6, both included',
          code='''
import random
random.randint(1, 6)          # a dice roll
random.random()               # 0 up to but not including 1
random.choice(["a", "b"])     # one item
random.sample(range(50), 6)   # 6 different items
cards = [1, 2, 3]
random.shuffle(cards)         # in place; gives None
random.seed(42)               # the same numbers each run
''',
          setup="import random",
          note="randint() includes both ends, unlike range() and randrange(). seed() makes a run repeatable, which helps with testing. For passwords or tokens, use the secrets module, not random.",
          alt=["random", "randint", "choice", "shuffle", "Dice", "Random number", "secrets"]),
        E("math", "Maths functions: math", 'math.sqrt(2)  #> 1.4142135623730951',
          code='''
import math
math.pi          #> 3.141592653589793
math.floor(2.7)  #> 2
math.ceil(2.1)   #> 3
math.sqrt(16)    #> 4.0
math.gcd(12, 18) #> 6
math.dist((0, 0), (3, 4))  #> 5.0
''',
          setup="import math",
          note="math holds the usual functions and constants: sqrt, floor, ceil, pi, e, sin and cos (in radians, with radians() and degrees() to convert), log, gcd, factorial and isclose. abs(), round(), min(), max() and pow() are built in, so need no import.",
          alt=["math", "sqrt", "Square root", "pi", "floor", "ceil", "Round up", "Round down"]),
        E("datetime", "Dates and times: datetime", 'from datetime import date, datetime, timedelta',
          code='''
from datetime import date, datetime, timedelta
today = date.today()
now = datetime.now()
(date(2025, 12, 25) - date(2025, 12, 1)).days  #> 24
date(2025, 1, 31) + timedelta(days=1)          #> datetime.date(2025, 2, 1)
datetime(2025, 3, 9, 14, 5).strftime("%d/%m/%Y %H:%M")  #> '09/03/2025 14:05'
datetime.strptime("09/03/2025", "%d/%m/%Y").month    #> 3
date.fromisoformat("2025-03-09").isoformat()         #> '2025-03-09'
''',
          note="date is a day, datetime a day and time, and timedelta a length of time. Subtracting two dates gives a timedelta. strftime() turns one into text, strptime() reads text: %d day, %m month, %Y year, %H hour (24-hour), %M minute, %S second.\n\nWatch out: the module and its main type share a name, so after import datetime you write datetime.datetime.now().",
          alt=["datetime", "date", "time", "timedelta", "strftime", "strptime", "Today", "Now"]),
        E("pathlib", "Files and folders: pathlib", 'Path("data") / "notes.txt"',
          code='''
from pathlib import Path
p = Path("reports") / "2025" / "summary.txt"
p.name          #> 'summary.txt'
p.stem          #> 'summary'
p.suffix        #> '.txt'
p.parent.name   #> '2025'
p.exists()      #> False
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("hello", encoding="utf-8")
p.read_text(encoding="utf-8")   #> 'hello'
[f.name for f in Path("reports/2025").glob("*.txt")]  #> ['summary.txt']
''',
          setup="from pathlib import Path",
          note="A Path joins with /, using the right separator for Windows, macOS or Linux. It can read and write a whole file in one line, make folders, list them with glob() (rglob() for subfolders too), and check whether something exists. Path.home() is the user's home folder, and Path.cwd() the current one.",
          alt=["pathlib", "Path", "File path", "Folder", "Directory", "glob", "os.path", "mkdir"]),
        E("json", "Read and write JSON: json", 'json.loads(text)',
          code='''
import json
data = {"name": "Ada", "langs": ["en", "fr"], "admin": True}
text = json.dumps(data)
text                        #> '{"name": "Ada", "langs": ["en", "fr"], "admin": true}'
json.loads(text)["langs"]   #> ['en', 'fr']

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
with open("data.json", encoding="utf-8") as f:
    data = json.load(f)
''',
          setup='import json\ntext = "{}"',
          note="dumps() and loads() (s for string) turn data into JSON text and back. dump() and load() write to and read from a file. indent= makes it readable. JSON's true, false and null become True, False and None.\n\nWatch out: JSON keys are always strings, so {1: \"a\"} comes back as {\"1\": \"a\"}, and tuples come back as lists.",
          alt=["json", "loads", "dumps", "Parse JSON", "Serialise", "API"]),
    ]),

    ("setup", "Setting up", [
        E("version", "Check the version", 'python3 --version',
          shell=True,
          code='''
python3 --version     # macOS and Linux
py --version          # Windows
''',
          note="This sheet is checked on Python 3.14 and 3.15. Features that need a fairly recent version say so, such as match (3.10+).\n\nOn Windows, py and python both run the newest Python installed. On macOS and Linux, use python3: python may be missing. Inside Python, import sys then sys.version shows it.",
          alt=["Version", "python --version", "Which Python", "py", "python3", "Install"]),
        E("run", "Run a script", 'python3 hello.py',
          shell=True,
          code='''
python3 hello.py      # run a file
python3               # interactive shell
exit                  # leave the shell
''',
          note="Run a script from the folder it's in, or give its path. With no file, python3 starts the interactive shell, where each line runs as you type it and its value is shown: handy for trying things out. Leave with exit (3.13+; exit() before that), or Ctrl+D (Ctrl+Z then Enter on Windows). On Windows, use py in place of python3.",
          alt=["Run", "Execute", "REPL", "Interactive", "Shell", "exit", "quit"]),
        E("venv", "Make a virtual environment: venv", 'python3 -m venv .venv',
          shell=True,
          code='''
python3 -m venv .venv
source .venv/bin/activate      # macOS and Linux
.venv\\Scripts\\activate.bat     # Windows Command Prompt
.venv\\Scripts\\Activate.ps1     # Windows PowerShell
deactivate                     # when you're done
''',
          note="A virtual environment is a folder with its own copy of Python's packages, so each project can have the ones it needs without clashing. Make one per project, activate it in each new terminal, and the prompt shows its name. python and pip then use it, on every system.\n\nDon't put the .venv folder in version control: list the packages in requirements.txt instead. Since 3.13, venv adds a .gitignore that keeps it out of Git. If PowerShell refuses to run Activate.ps1, allow scripts with Set-ExecutionPolicy RemoteSigned -Scope CurrentUser.",
          alt=["venv", "Virtual environment", "virtualenv", "activate", "Isolate", "Project environment"]),
        E("pip", "Install packages: pip", 'python3 -m pip install requests',
          shell=True,
          code='''
python3 -m pip install requests
python3 -m pip install --upgrade requests
python3 -m pip list
python3 -m pip freeze > requirements.txt
python3 -m pip install -r requirements.txt
python3 -m pip uninstall requests
''',
          note="pip installs packages from PyPI, the Python Package Index. python3 -m pip makes sure it installs for the same Python that runs your code (py -m pip on Windows). In an active virtual environment, plain pip does the same. uninstall asks before it removes anything.\n\nWatch out: error: externally-managed-environment means the system's Python, as on macOS with Homebrew and many Linux systems, won't let pip install into it. Make a virtual environment and install there.",
          alt=["pip", "Install a package", "PyPI", "requirements.txt", "externally-managed-environment", "Upgrade", "Dependencies"]),
    ]),
]

SHEET = {
    "schemaVersion": 1,
    "title": "Python Basics",
    "description": "The building blocks of Python 3, each with a short example: variables, types, strings, lists, dictionaries, loops, functions, errors, files, modules and setting up, with the common mistakes and what error messages mean.",
    "tags": ["programming", "coding", "beginners", "gcse", "scripting", "python 3"],
}

# What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
PREVIEW = [
    "variables", "indentation", "float", "truthiness", "f-strings", "str-slice", "list-add", "sort",
    "unpacking", "dict-get", "dict-loop", "for-range", "match", "list-comp", "def", "args-kwargs",
    "try-except", "err-key", "read-file", "venv",
]

ABOUT = {"group": "Computing", "licence": "CC-BY-4.0", "credits": [], "preview": PREVIEW}


def sheet():
    out = dict(SHEET)
    out["sections"] = [
        {"id": sid, "title": title, "entries": [e.to_json() for e in entries]}
        for sid, title, entries in SECTIONS
    ]
    return out


def main():
    ids = set()
    for sid, _, entries in SECTIONS:
        for e in entries:
            assert e.id not in ids, f"repeated id {e.id}"
            ids.add(e.id)
    SHEET_DIR.mkdir(parents=True, exist_ok=True)
    for name, data in (("sheet.json", sheet()), ("about.json", ABOUT)):
        (SHEET_DIR / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    count = sum(len(e) for _, _, e in SECTIONS)
    print(f"Wrote {count} entries in {len(SECTIONS)} sections to {SHEET_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
