"""Builds the SQL sheet: sheets/sql/sheet.json and about.json.

    python3 tools/sql/build.py

Edit the text here, then run it, then run verify.py to check the examples still work.

Every example is a C(...) part, holding only SQL: a code block in a detail, text in an
answer. An answer that's a whole query is a Q(...), which also puts it in a code block.
C(..., run=False) marks an example SQLite can't run, such as SQL Server's TOP: verify.py
skips those, and they were checked against each database's documentation instead.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET_DIR = os.path.join(HERE, "..", "..", "sheets", "sql")
sys.path.insert(0, HERE)
import drawings

STYLE = "rows"  # join diagrams: "rows" or "venn" (see drawings.py)
DIAGRAM_NOTE = {
    "rows": "In the diagrams, the blue rows are the first table and the orange rows the second. Lines join rows that match, and the filled rows are the ones that come back.",
    "venn": "In the diagrams, the left circle is the first table and the right circle the second. The filled part is what comes back. Cross and self joins are drawn as rows.",
}
IMAGE_SIZE = "8em"
IMAGE_POSITION = "centre"

# ---- The sample database ---------------------------------------------------

SCHEMA = """
CREATE TABLE customers (
  id          INTEGER PRIMARY KEY,
  name        VARCHAR(100) NOT NULL,
  city        VARCHAR(50),
  email       VARCHAR(200) UNIQUE,
  referred_by INTEGER,
  FOREIGN KEY (referred_by) REFERENCES customers (id)
);
CREATE TABLE products (
  id       INTEGER PRIMARY KEY,
  name     VARCHAR(100) NOT NULL,
  category VARCHAR(50) NOT NULL,
  price    DECIMAL(10, 2) NOT NULL CHECK (price >= 0)
);
CREATE TABLE orders (
  id          INTEGER PRIMARY KEY,
  customer_id INTEGER,
  product_id  INTEGER NOT NULL,
  quantity    INTEGER NOT NULL DEFAULT 1,
  ordered_on  DATE NOT NULL,
  FOREIGN KEY (customer_id) REFERENCES customers (id),
  FOREIGN KEY (product_id) REFERENCES products (id)
);
INSERT INTO customers VALUES
  (1, 'Ann',  'Leeds', 'ann@example.com',  NULL),
  (2, 'Bob',  'York',  NULL,               1),
  (3, 'Cara', 'Leeds', 'cara@example.com', 1),
  (4, 'Dev',  'Bath',  'dev@example.com',  3),
  (5, 'Eve',  NULL,    'eve@example.com',  NULL);
INSERT INTO products VALUES
  (1, 'Teapot', 'Kitchen', 24.00),
  (2, 'Mug',    'Kitchen',  6.50),
  (3, 'Lamp',   'Home',    35.00),
  (4, 'Rug',    'Home',    80.00);
INSERT INTO orders VALUES
  (1, 1,    1, 1, '2026-01-05'),
  (2, 1,    2, 4, '2026-01-05'),
  (3, 2,    3, 1, '2026-02-11'),
  (4, 3,    2, 2, '2026-02-20'),
  (5, 3,    1, 1, '2026-03-02'),
  (6, 4,    2, 6, '2026-03-15'),
  (7, NULL, 3, 1, '2026-03-20');
"""

# Extra tables some examples need. verify.py creates them; the sheet explains them.
SETUP = """
CREATE TABLE archived_orders AS SELECT * FROM orders WHERE 0;
"""


# Results some examples share, for verify.py.
JOINED = [("Ann", 1), ("Ann", 2), ("Bob", 3), ("Cara", 4), ("Cara", 5), ("Dev", 6)]
RUNNING = [(1, "2026-01-05", 1, 1), (2, "2026-01-05", 4, 5), (3, "2026-02-11", 1, 6), (4, "2026-02-20", 2, 8),
           (5, "2026-03-02", 1, 9), (6, "2026-03-15", 6, 15), (7, "2026-03-20", 1, 16)]

# ---- Building blocks -------------------------------------------------------

class C:
    """An SQL example: code only, no prose. In a detail it's a code block, and in an answer,
    which can't have one, it's text. expect: the rows it should return, for verify.py."""
    def __init__(self, sql, run=True, expect=None, title=None):
        self.sql, self.run, self.expect, self.title = sql.strip("\n"), run, expect, title

    def text(self):
        return {"text": self.sql}

    def block(self):
        code = {"text": self.sql}
        if self.title:
            code["title"] = self.title
        return {"code": {**code, "language": "sql"}}


class Q(C):
    """An answer that's a whole query, laid out over several lines. The answer shows it on one
    line, and E() puts it, as laid out, in a code block at the start of the detail."""
    def line(self):
        sql = re.sub(r"\(\s*\n\s*", "(", self.sql)
        sql = re.sub(r"\s*\n\s*\)", ")", sql)
        return C(re.sub(r"\s*\n\s*", " ", sql), self.run, self.expect)


class D:
    """Sample data, laid out in columns, in a code block."""
    def __init__(self, rows):
        self.rows = rows.strip("\n")

    def block(self):
        return {"code": {"text": self.rows}}


def T(text):
    return {"text": text}


def I(join):
    return {"image": f"join-{join}"}


def E(id, label, answer, detail=None, alt=None):
    e = {"id": id, "label": label}
    if alt:
        e["alt"] = alt
    detail = [p for p in answer if isinstance(p, Q)] + (detail or [])
    answer = [p.line() if isinstance(p, Q) else p for p in answer]
    e["answer"] = [p.text() if isinstance(p, C) else (T(p) if isinstance(p, str) else p) for p in answer]
    if detail:
        e["detail"] = [p.block() if isinstance(p, (C, D)) else (T(p) if isinstance(p, str) else p) for p in detail]
    e["_code"] = [p for p in answer + detail if isinstance(p, C)]
    return e


def S(id, title, entries):
    return {"id": id, "title": title, "entries": entries}


# ---- The sheet -------------------------------------------------------------

SECTIONS = [
S("start", "Reading this sheet", [
    E("sample-customers", "Sample table: customers",
      ["id, name, city, email, referred_by"],
      ["Every example on this sheet uses the same three small tables. referred_by is the id of the customer who recommended them. Bob has no email, Eve has no city, and Eve has never ordered.",
       D("""
id | name | city  | email            | referred_by
 1 | Ann  | Leeds | ann@example.com  | NULL
 2 | Bob  | York  | NULL             | 1
 3 | Cara | Leeds | cara@example.com | 1
 4 | Dev  | Bath  | dev@example.com  | 3
 5 | Eve  | NULL  | eve@example.com  | NULL""")],
      alt=["Sample database", "Example schema"]),
    E("sample-products", "Sample table: products",
      ["id, name, category, price"],
      ["Nobody has ordered the rug.",
       D("""
id | name   | category | price
 1 | Teapot | Kitchen  | 24.00
 2 | Mug    | Kitchen  |  6.50
 3 | Lamp   | Home     | 35.00
 4 | Rug    | Home     | 80.00""")]),
    E("sample-orders", "Sample table: orders",
      ["id, customer_id, product_id, quantity, ordered_on"],
      ["Each order is one product. Order 7 was a guest checkout, so it has no customer.",
       D("""
id | customer_id | product_id | quantity | ordered_on
 1 | 1           | 1          | 1        | 2026-01-05
 2 | 1           | 2          | 4        | 2026-01-05
 3 | 2           | 3          | 1        | 2026-02-11
 4 | 3           | 2          | 2        | 2026-02-20
 5 | 3           | 1          | 1        | 2026-03-02
 6 | 4           | 2          | 6        | 2026-03-15
 7 | NULL        | 3          | 1        | 2026-03-20"""),
       "The Create a table entry, under Tables, shows how these tables are made."]),
    E("standard-sql", "Standard SQL, then the differences",
      ["Examples are standard SQL. Each detail says where PostgreSQL, MySQL, SQL Server, SQLite or Oracle differ"],
      ["The notes are for recent versions. Where an older version lacks something, they say which version added it, such as \"MySQL 8.0 or later\".",
       "Examples that only some databases accept, such as SQL Server's TOP, say so."]),
    E("keywords-case", "Capitals, quotes and semicolons",
      ["Keywords aren't case-sensitive. Text goes in 'single quotes'. End each statement with ;"],
      ["SELECT, select and Select all work. Capitals for keywords are just a habit that makes queries easier to read.",
       "Single quotes are for text. Double quotes are for names, such as a column called \"order date\" with a space in it. MySQL uses `backticks` for names, and accepts double quotes only in its ANSI_QUOTES mode. SQL Server also accepts [square brackets].",
       "A comment runs from -- to the end of the line, or sits between /* and */. MySQL needs a space after --."],
      alt=["Quoting names", "Comments", "Case sensitivity of keywords"]),
]),

S("selecting", "Selecting", [
    E("select-columns", "Choose columns",
      [C("SELECT name, city FROM customers;", expect=[("Ann", "Leeds"), ("Bob", "York"), ("Cara", "Leeds"), ("Dev", "Bath"), ("Eve", None)])],
      ["Returns every row, with just the columns you list, in that order.",
       "Without ORDER BY, the database can return rows in any order, and the order can change from one run to the next."],
      alt=["SELECT", "Pick columns"]),
    E("select-star", "Every column",
      [C("SELECT * FROM customers;")],
      ["Handy for a quick look. In code and saved queries, name the columns, so adding a column to the table later doesn't change what comes back."],
      alt=["SELECT *", "All columns"]),
    E("alias", "Rename a column in the result",
      [Q("""
SELECT name AS customer, city AS town
FROM customers;""")],
      ["AS gives a result column a new name, called an alias. AS is optional: name customer works too.",
       "Put an alias with a space in double quotes: AS \"home town\".",
       "Tables get aliases too, as in FROM customers c, to make joins shorter. Oracle doesn't allow AS before a table's alias, so leave it out there.",
       "WHERE can't use a column alias, because it runs before SELECT. See The order a query runs in."],
      alt=["Column alias", "AS"]),
    E("distinct", "Leave out repeated rows",
      [C("SELECT DISTINCT city FROM customers;", expect=[("Leeds",), ("York",), ("Bath",), (None,)])],
      ["Returns Leeds, York, Bath and NULL: Leeds once, though two customers live there. All NULLs count as one value.",
       "DISTINCT applies to the whole row: SELECT DISTINCT city, name compares both columns together.",
       "PostgreSQL also has DISTINCT ON (column), to keep the first row for each value."],
      alt=["DISTINCT", "Unique values", "Remove duplicates"]),
    E("calculated", "Calculated column",
      [Q("""
SELECT name, price,
       ROUND(price * 1.2, 2) AS with_vat
FROM products;""")],
      ["Any expression can be a column: + - * / and functions such as ROUND.",
       "Dividing two whole numbers gives a whole number in PostgreSQL, SQL Server and SQLite: 7 / 2 is 3. MySQL and Oracle give 3.5. Write 7 / 2.0, or multiply by 1.0 first, to get 3.5 everywhere.",
       "% gives the remainder: 7 % 2 is 1. Oracle uses MOD(7, 2) instead. PostgreSQL and MySQL accept both."],
      alt=["Expression", "Arithmetic", "Computed column", "Integer division"]),
    E("case", "If-then-else: CASE",
      [Q("""
SELECT name,
       CASE
         WHEN price < 10 THEN 'cheap'
         WHEN price < 50 THEN 'mid'
         ELSE 'dear'
       END AS band
FROM products;""",
         expect=[("Teapot", "mid"), ("Mug", "cheap"), ("Lamp", "mid"), ("Rug", "dear")])],
      ["The first WHEN that's true wins, so order them with care. With no ELSE, a row no WHEN matches gets NULL.",
       "To compare one value with a list of others, there's a shorter form:",
       C("""
SELECT name,
       CASE category
         WHEN 'Kitchen' THEN 'K'
         WHEN 'Home' THEN 'H'
       END AS code
FROM products;"""),
       "CASE works anywhere a value can go, including ORDER BY, GROUP BY and inside SUM or COUNT."],
      alt=["CASE WHEN", "IF", "Conditional"]),
    E("concatenate", "Join text together",
      [Q("""
SELECT name || ' (' || city || ')' AS label
FROM customers;""")],
      ["|| is standard, and works in PostgreSQL, SQLite, Oracle and SQL Server 2025.",
       "MySQL: use CONCAT(name, ' (', city, ')'). There, || means OR unless the PIPES_AS_CONCAT mode is on. Older SQL Server: use + or CONCAT.",
       "NULL makes the whole result NULL with ||, so Eve's label is NULL. Oracle is the exception: it treats NULL as empty text there. CONCAT skips NULLs in PostgreSQL and SQL Server, but returns NULL in MySQL."],
      alt=["Concatenation", "||", "CONCAT", "String concatenation"]),
    E("coalesce", "Replace NULL with a value",
      [Q("""
SELECT name,
       COALESCE(email, 'no email') AS email
FROM customers;""")],
      ["COALESCE returns the first of its values that isn't NULL. It's standard and works everywhere.",
       "Each database has a two-value version too: IFNULL in MySQL and SQLite, ISNULL in SQL Server, NVL in Oracle.",
       "NULLIF(a, b) does the opposite: NULL if a equals b, otherwise a. NULLIF(quantity, 0) avoids dividing by zero."],
      alt=["COALESCE", "IFNULL", "ISNULL", "NVL", "NULLIF", "Default for NULL"]),
    E("cast", "Change a value's type",
      [Q("""
SELECT id,
       CAST(quantity AS DECIMAL(10, 2)) AS qty
FROM orders;""")],
      ["CAST(value AS type) is standard. PostgreSQL also has the shorthand value::type.",
       "MySQL can only CAST to some types: SIGNED rather than INTEGER, and CHAR rather than VARCHAR.",
       "Turning 6.5 into a whole number rounds it to 7 in some databases and cuts it to 6 in others. Use ROUND, FLOOR or CEILING to be sure which you get."],
      alt=["CAST", "Convert type", "::"]),
]),

S("filtering", "Filtering", [
    E("where", "Rows that match: WHERE",
      [Q("""
SELECT name
FROM customers
WHERE city = 'Leeds';""", expect=[("Ann",), ("Cara",)])],
      ["Keeps only the rows where the condition is true.",
       "Whether 'leeds' matches 'Leeds' depends on the database: MySQL and SQL Server usually ignore case, as their default settings do. PostgreSQL, SQLite and Oracle don't. To ignore case anywhere, compare LOWER(city) = 'leeds'."],
      alt=["WHERE", "Filter", "Equals"]),
    E("not-equal", "Not equal, greater, less",
      [Q("""
SELECT name
FROM products
WHERE category <> 'Kitchen';""", expect=[("Lamp",), ("Rug",)])],
      ["<> is standard. != also works in all five databases.",
       "The others: < > <= >=. They compare numbers, text (alphabetically) and dates.",
       "A row whose value is NULL matches neither = nor <>. See Why = NULL never matches."],
      alt=["<>", "!=", "Comparison operators", "Greater than"]),
    E("and-or", "AND, OR and NOT",
      [Q("""
SELECT id
FROM orders
WHERE quantity > 1
  AND (product_id = 1 OR product_id = 2);""", expect=[(2,), (4,), (6,)])],
      ["AND is worked out before OR, just as × comes before +. Without the brackets, this would find big orders of teapots, and every order of mugs.",
       "When AND and OR are mixed, use brackets, even where they aren't needed, so the meaning is clear.",
       "NOT reverses a condition: WHERE NOT (city = 'Leeds')."],
      alt=["AND", "OR", "NOT", "Precedence", "Brackets"]),
    E("in", "One of a list: IN",
      [Q("""
SELECT name
FROM customers
WHERE city IN ('Leeds', 'York');""", expect=[("Ann",), ("Bob",), ("Cara",)])],
      ["The same as city = 'Leeds' OR city = 'York'. NOT IN finds the rest, but beware of NULLs. See NOT IN and NULL, under Subqueries."],
      alt=["IN", "NOT IN", "List of values"]),
    E("between", "In a range: BETWEEN",
      [Q("""
SELECT id
FROM orders
WHERE ordered_on BETWEEN '2026-02-01'
                     AND '2026-02-28';""", expect=[(3,), (4,)])],
      ["Includes both ends, so it's the same as >= '2026-02-01' AND <= '2026-02-28'.",
       "With date-and-time values, '2026-02-28' means midnight at the start of that day, so almost all of the 28th is left out. Use a half-open range instead:",
       C("""
SELECT id
FROM orders
WHERE ordered_on >= '2026-02-01'
  AND ordered_on < '2026-03-01';""", expect=[(3,), (4,)]),
       "Standard SQL writes a date as DATE '2026-02-01'. PostgreSQL, MySQL and Oracle accept that. SQL Server and SQLite take the text '2026-02-01', which PostgreSQL and MySQL also accept. In Oracle, the text only works if it matches the session's date format, so use DATE '…' there."],
      alt=["BETWEEN", "Range", "Date range"]),
    E("like", "Text patterns: LIKE",
      [Q("""
SELECT name
FROM customers
WHERE name LIKE 'A%';""", expect=[("Ann",)])],
      ["% matches any run of characters, or none. _ matches exactly one. So '%a' is text ending in a, and 'B_b' matches Bob.",
       "PostgreSQL and Oracle care about case: 'a%' doesn't match Ann. PostgreSQL has ILIKE to ignore case. MySQL and SQL Server usually ignore case, as their default settings do. SQLite ignores case for the letters A to Z.",
       "To look for a real % or _, mark it with an escape character:",
       C("""
SELECT name
FROM products
WHERE name LIKE '%50!%%' ESCAPE '!';""", expect=[]),
       "For full regular expressions: ~ in PostgreSQL, REGEXP in MySQL, and REGEXP_LIKE in Oracle and SQL Server 2025."],
      alt=["LIKE", "Wildcards", "%", "_", "ILIKE", "Pattern matching", "Starts with", "Contains"]),
    E("is-null", "Empty values: IS NULL",
      [Q("""
SELECT name
FROM customers
WHERE email IS NULL;""", expect=[("Bob",)])],
      ["NULL means a value is missing or unknown. It isn't zero, and it isn't empty text.",
       "IS NOT NULL finds the rows that have a value.",
       "Oracle is the odd one out: it stores empty text '' as NULL, so WHERE email = '' never matches there."],
      alt=["IS NULL", "IS NOT NULL", "Missing values", "Blank"]),
    E("equals-null", "Why = NULL never matches",
      ["NULL is unknown, so = NULL is unknown too, never true. Use IS NULL"],
      ["WHERE keeps only rows where the condition is true. Comparing anything with NULL, even NULL itself, gives unknown, so this finds nobody, not even Bob:",
       C("""
SELECT name
FROM customers
WHERE email = NULL;""", expect=[]),
       "The same goes for <> NULL, and for any comparison with a column that's NULL in that row.",
       "To treat two NULLs as equal, use a IS NOT DISTINCT FROM b in PostgreSQL, SQL Server 2022 or later, and SQLite. MySQL writes it a <=> b."],
      alt=["NULL comparison", "Three-valued logic", "IS DISTINCT FROM", "<=>"]),
]),

S("sorting", "Sorting and limiting", [
    E("order-by", "Sort: ORDER BY",
      [Q("""
SELECT name, price
FROM products
ORDER BY price DESC;""", expect=[("Rug", 80), ("Lamp", 35), ("Teapot", 24), ("Mug", 6.5)])],
      ["ASC, smallest first, is the default. DESC is largest first.",
       "Without ORDER BY, rows can come back in any order, even if they seem to come out in id order."],
      alt=["ORDER BY", "Sort", "ASC", "DESC", "Descending"]),
    E("order-by-several", "Sort by more than one column",
      [Q("""
SELECT name, city
FROM customers
ORDER BY city, name;""")],
      ["The second column breaks ties in the first: Ann and Cara both live in Leeds, so they're sorted by name.",
       "Each column has its own direction: ORDER BY city DESC, name.",
       "You can sort by a column you don't select, or by a column alias."],
      alt=["Multiple columns", "Tie-break"]),
    E("nulls-order", "Where NULLs sort",
      [Q("""
SELECT name, city
FROM customers
ORDER BY city NULLS LAST;""")],
      ["By default, PostgreSQL and Oracle sort NULL as if it were the largest value: last when ascending, first when descending. MySQL, SQL Server and SQLite sort it as the smallest.",
       "NULLS FIRST and NULLS LAST work in PostgreSQL, Oracle and SQLite 3.30 or later. In MySQL and SQL Server, sort by whether it's NULL first:",
       C("""
SELECT name, city
FROM customers
ORDER BY
  CASE WHEN city IS NULL THEN 1 ELSE 0 END,
  city;""")],
      alt=["NULLS FIRST", "NULLS LAST", "NULL ordering"]),
    E("limit", "First few rows: LIMIT",
      [Q("""
SELECT name, price
FROM products
ORDER BY price DESC
LIMIT 3;""", expect=[("Rug", 80), ("Lamp", 35), ("Teapot", 24)])],
      ["PostgreSQL, MySQL and SQLite. SQL Server uses TOP, and Oracle uses FETCH FIRST.",
       "Always sort first, or you get 3 rows, but not necessarily the 3 you want."],
      alt=["LIMIT", "Top N", "First rows"]),
    E("top", "First few rows: TOP (SQL Server)",
      [Q("""
SELECT TOP (3) name, price
FROM products
ORDER BY price DESC;""", run=False)],
      ["SQL Server only. TOP (3) WITH TIES also includes rows that tie with the last one.",
       "SQL Server 2012 or later also accepts the standard OFFSET … FETCH. See Skip rows, for pages."],
      alt=["TOP", "SELECT TOP"]),
    E("fetch-first", "First few rows: FETCH FIRST",
      [Q("""
SELECT name, price
FROM products
ORDER BY price DESC
FETCH FIRST 3 ROWS ONLY;""", run=False)],
      ["The standard way. PostgreSQL and Oracle 12c or later accept it.",
       "SQL Server needs OFFSET 0 ROWS before it. MySQL and SQLite don't have it: use LIMIT.",
       "Older Oracle: WHERE ROWNUM <= 3 on a query that's already sorted in a subquery."],
      alt=["FETCH FIRST", "ROWNUM", "Standard limit"]),
    E("offset", "Skip rows, for pages",
      [Q("""
SELECT name
FROM customers
ORDER BY name
LIMIT 2 OFFSET 2;""", expect=[("Cara",), ("Dev",)])],
      ["Skips 2 rows, then returns 2: the second page of two. PostgreSQL, MySQL and SQLite.",
       "The standard form, for PostgreSQL, SQL Server and Oracle:",
       C("""
SELECT name
FROM customers
ORDER BY name
OFFSET 2 ROWS FETCH NEXT 2 ROWS ONLY;""", run=False),
       "Sort by something unique, such as the id, or rows can repeat or go missing between pages.",
       "Large offsets are slow, as the database still reads every row it skips. For deep pages, remember the last id shown and ask for WHERE id > that id instead."],
      alt=["OFFSET", "Paging", "Pagination"]),
]),

S("joins", "Joins", [
    E("join-how", "How a join works",
      ["Each row of one table is paired with each row of the other for which ON is true"],
      ["ON says which rows belong together, usually a foreign key matching a primary key: ON o.customer_id = c.id.",
       "The join types differ in what they do with rows that have no partner: leave them out, or keep them with NULLs in the other table's columns.",
       DIAGRAM_NOTE[STYLE],
       "When both tables name the column the same, USING (column) can replace ON. SQL Server doesn't have it."],
      alt=["JOIN", "ON", "USING"]),
    E("inner-join", "INNER JOIN: only rows that match",
      [I("inner"), Q("""
SELECT c.name, o.id
FROM customers c
JOIN orders o ON o.customer_id = c.id;""", expect=JOINED)],
      ["Returns a row for each customer and order that belong together. Ann appears twice, with each of her orders.",
       "Eve, who has no orders, and order 7, which has no customer, are both left out.",
       "JOIN on its own means INNER JOIN."],
      alt=["JOIN", "INNER JOIN", "Inner join"]),
    E("left-join", "LEFT JOIN: every row of the first table",
      [I("left"), Q("""
SELECT c.name, o.id
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id;""", expect=JOINED + [("Eve", None)])],
      ["Every customer, with their orders. Eve has none, so she gets one row, with NULL for o.id.",
       "LEFT OUTER JOIN means the same."],
      alt=["LEFT JOIN", "LEFT OUTER JOIN", "Left join", "Outer join"]),
    E("right-join", "RIGHT JOIN: every row of the second table",
      [I("right"), Q("""
SELECT c.name, o.id
FROM customers c
RIGHT JOIN orders o ON o.customer_id = c.id;""", expect=JOINED + [(None, 7)])],
      ["Every order, with its customer. Order 7 has no customer, so its name is NULL.",
       "It's a LEFT JOIN with the tables the other way round, which most people find easier to read.",
       "SQLite 3.39 or later."],
      alt=["RIGHT JOIN", "RIGHT OUTER JOIN", "Right join"]),
    E("full-join", "FULL JOIN: every row of both",
      [I("full"), Q("""
SELECT c.name, o.id
FROM customers c
FULL JOIN orders o ON o.customer_id = c.id;""", expect=JOINED + [("Eve", None), (None, 7)])],
      ["Matched pairs, plus Eve with a NULL order, plus order 7 with a NULL name.",
       "SQLite 3.39 or later. MySQL doesn't have it: put a LEFT JOIN and the unmatched rows of a RIGHT JOIN together:",
       C("""
SELECT c.name, o.id
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
UNION ALL
SELECT c.name, o.id
FROM customers c
RIGHT JOIN orders o ON o.customer_id = c.id
WHERE c.id IS NULL;""", expect=JOINED + [("Eve", None), (None, 7)])],
      alt=["FULL JOIN", "FULL OUTER JOIN", "Full outer join"]),
    E("cross-join", "CROSS JOIN: every pair",
      [I("cross"), Q("""
SELECT c.name, p.name
FROM customers c
CROSS JOIN products p;""")],
      ["Every customer with every product: 5 × 4 = 20 rows. There's no ON.",
       "Useful for making every combination, such as each product in each size. Writing FROM customers, products with no WHERE does the same thing, which is why a forgotten join condition gives far too many rows."],
      alt=["CROSS JOIN", "Cartesian product", "Every combination"]),
    E("self-join", "Self join: a table with itself",
      [I("self"), Q("""
SELECT c.name, r.name AS referred_by
FROM customers c
JOIN customers r ON r.id = c.referred_by;""", expect=[("Bob", "Ann"), ("Cara", "Ann"), ("Dev", "Cara")])],
      ["The same table appears twice, with a different alias each time. Here r is the customer who did the referring: Bob and Cara were referred by Ann, and Dev by Cara.",
       "Use LEFT JOIN to keep the customers nobody referred."],
      alt=["Self join", "Join a table to itself", "Hierarchy"]),
    E("join-three", "Join three tables",
      [Q("""
SELECT c.name, p.name
FROM orders o
JOIN customers c ON c.id = o.customer_id
JOIN products p ON p.id = o.product_id;""")],
      ["Each JOIN adds one more table, with its own ON.",
       "Order 7 drops out, as the join to customers is an inner join. Make that one a LEFT JOIN to keep it."],
      alt=["Multiple joins", "Several tables"]),
    E("join-on-or-where", "LEFT JOIN: condition in ON or in WHERE",
      [Q("""
SELECT c.name, o.id
FROM customers c
LEFT JOIN orders o
  ON o.customer_id = c.id
  AND o.quantity > 1;""")],
      ["A condition on the second table changes its meaning depending on where it goes.",
       "In ON, as above, it chooses which orders to match. Every customer still appears, with NULL if they have no big order.",
       "In WHERE, it runs after the join, and throws away the rows with NULLs, so the LEFT JOIN acts like an inner join. This returns only Ann, Cara and Dev:",
       C("""
SELECT c.name, o.id
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.quantity > 1;""", expect=[("Ann", 2), ("Cara", 4), ("Dev", 6)])],
      alt=["ON vs WHERE", "Outer join filter"]),
    E("anti-join", "Rows with no match",
      [I("anti"), Q("""
SELECT c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL;""", expect=[("Eve",)])],
      ["Finds customers who have never ordered: Eve. The LEFT JOIN keeps her, with NULLs for the order, and WHERE keeps only those.",
       "Test a column that's never NULL in a real match, such as the primary key.",
       "NOT EXISTS does the same job. See EXISTS, under Subqueries."],
      alt=["Anti-join", "Unmatched rows", "Missing", "Never ordered", "LEFT JOIN IS NULL"]),
]),

S("grouping", "Grouping", [
    E("count-star", "Count rows: COUNT(*)",
      [C("SELECT COUNT(*) FROM orders;", expect=[(7,)])],
      ["Counts every row, NULLs and all."],
      alt=["COUNT", "How many", "Number of rows"]),
    E("count-column", "COUNT(column) vs COUNT(*)",
      [Q("""
SELECT COUNT(*),
       COUNT(email),
       COUNT(DISTINCT city)
FROM customers;""", expect=[(5, 4, 3)])],
      ["Returns 5, 4 and 3.",
       "COUNT(*) counts rows. COUNT(email) counts only the rows where email isn't NULL, so Bob isn't counted. COUNT(DISTINCT city) counts the different cities, leaving out NULL."],
      alt=["COUNT DISTINCT", "Count non-null"]),
    E("sum-avg", "SUM, AVG, MIN and MAX",
      [Q("""
SELECT SUM(quantity), AVG(quantity),
       MIN(quantity), MAX(quantity)
FROM orders;""", expect=[(16, 16 / 7, 1, 6)])],
      ["Returns 16, about 2.29, 1 and 6. All four ignore NULLs.",
       "SQL Server averages whole numbers as a whole number, so AVG(quantity) gives 2 there. Use AVG(quantity * 1.0).",
       "With no rows, SUM gives NULL, not 0. Use COALESCE(SUM(quantity), 0).",
       "MIN and MAX also work on text and dates."],
      alt=["SUM", "AVG", "Average", "MIN", "MAX", "Total", "Aggregate functions"]),
    E("group-by", "One row per group: GROUP BY",
      [Q("""
SELECT customer_id,
       COUNT(*) AS orders,
       SUM(quantity) AS items
FROM orders
GROUP BY customer_id;""",
         expect=[(None, 1, 1), (1, 2, 5), (2, 1, 1), (3, 2, 3), (4, 1, 6)])],
      ["Rows with the same customer_id are squashed into one, and COUNT and SUM work on each group separately.",
       "All the NULLs form one group, so the guest order gets a row of its own.",
       "GROUP BY can take several columns, giving a group for each combination."],
      alt=["GROUP BY", "Totals per", "Subtotals"]),
    E("group-by-rule", "Selected columns must be grouped",
      ["Each column in SELECT is either in GROUP BY, or inside COUNT, SUM or another aggregate"],
      ["Otherwise there could be several values for the group, and no way to choose. This counts each customer's orders:",
       C("""
SELECT c.id, c.name, COUNT(o.id) AS orders
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
GROUP BY c.id, c.name;"""),
       "COUNT(o.id) gives Eve 0. COUNT(*) would give her 1, counting her row with NULLs.",
       "SQLite doesn't enforce the rule, and picks a value from one of the group's rows. MySQL enforces it by default. PostgreSQL lets you leave out columns that depend on a grouped primary key."],
      alt=["must appear in the GROUP BY clause", "not in GROUP BY error", "ONLY_FULL_GROUP_BY"]),
    E("having", "Filter groups: HAVING",
      [Q("""
SELECT customer_id, SUM(quantity) AS items
FROM orders
GROUP BY customer_id
HAVING SUM(quantity) > 2;""",
         expect=[(1, 5), (3, 3), (4, 6)])],
      ["Keeps only the groups where the condition is true: customers 1, 3 and 4.",
       "Write the aggregate out again in HAVING. MySQL and SQLite also accept its alias (HAVING items > 2), but PostgreSQL and SQL Server don't."],
      alt=["HAVING"]),
    E("having-vs-where", "HAVING vs WHERE",
      ["WHERE filters rows before they're grouped. HAVING filters the groups afterwards"],
      ["This counts each customer's orders from February on, and keeps customers with two or more. Only Cara (3) qualifies.",
       C("""
SELECT customer_id, COUNT(*) AS orders
FROM orders
WHERE ordered_on >= '2026-02-01'
GROUP BY customer_id
HAVING COUNT(*) >= 2;""", expect=[(3, 2)]),
       "COUNT and SUM can't go in WHERE, as the groups don't exist yet. A condition that doesn't need them belongs in WHERE, where it also makes the query faster."],
      alt=["WHERE or HAVING"]),
    E("conditional-count", "Count only some rows",
      [Q("""
SELECT COUNT(CASE WHEN quantity > 1
                  THEN 1 END) AS multi,
       COUNT(*) AS all_orders
FROM orders;""", expect=[(3, 7)])],
      ["CASE gives NULL for the rows it doesn't match, and COUNT skips NULLs. SUM(CASE … THEN quantity ELSE 0 END) adds up only some rows in the same way.",
       "PostgreSQL and SQLite also accept COUNT(*) FILTER (WHERE quantity > 1)."],
      alt=["Conditional aggregation", "FILTER", "Pivot", "COUNT IF", "SUM IF"]),
]),

S("subqueries", "Subqueries and CTEs", [
    E("subquery-in", "Subquery in WHERE",
      [Q("""
SELECT name
FROM customers
WHERE id IN (
  SELECT customer_id
  FROM orders
  WHERE product_id = 1
);""", expect=[("Ann",), ("Cara",)])],
      ["The inner query runs first, giving a list of ids: the customers who ordered a teapot."],
      alt=["Subquery", "Nested query", "IN (SELECT"]),
    E("subquery-scalar", "Compare with one value from a subquery",
      [Q("""
SELECT name, price
FROM products
WHERE price > (
  SELECT AVG(price) FROM products
);""", expect=[("Rug", 80)])],
      ["The subquery returns a single value, here the average price, 36.375.",
       "If it returns more than one row, most databases give an error. SQLite uses the first row."],
      alt=["Scalar subquery", "Above average"]),
    E("subquery-from", "Subquery in FROM",
      [Q("""
SELECT AVG(items)
FROM (
  SELECT customer_id, SUM(quantity) AS items
  FROM orders
  GROUP BY customer_id
) t;""", expect=[(3.2,)])],
      ["The inner query's result is used as a table. Here it gives each customer's items, and the outer query averages them: 3.2.",
       "It needs a name (t here) in MySQL, SQL Server and PostgreSQL before 16. Don't put AS before it, as Oracle won't accept that.",
       "A WITH query does the same job, and is often easier to read."],
      alt=["Derived table", "Inline view"]),
    E("subquery-correlated", "Subquery for each row",
      [Q("""
SELECT name,
       (
         SELECT COUNT(*)
         FROM orders o
         WHERE o.customer_id = c.id
       ) AS orders
FROM customers c;""")],
      ["The subquery refers to the outer row (c.id), so it's worked out again for each customer. This is called a correlated subquery.",
       "Eve gets 0 here. A join with GROUP BY gives the same result, and is often quicker on big tables."],
      alt=["Correlated subquery"]),
    E("exists", "EXISTS and NOT EXISTS",
      [Q("""
SELECT name
FROM customers c
WHERE EXISTS (
  SELECT 1
  FROM orders o
  WHERE o.customer_id = c.id
);""",
         expect=[("Ann",), ("Bob",), ("Cara",), ("Dev",)])],
      ["True if the subquery finds at least one row. What it selects doesn't matter, so SELECT 1 is the habit.",
       "NOT EXISTS finds the customers with no orders, Eve, and is safe with NULLs:",
       C("""
SELECT name
FROM customers c
WHERE NOT EXISTS (
  SELECT 1
  FROM orders o
  WHERE o.customer_id = c.id
);""", expect=[("Eve",)])],
      alt=["EXISTS", "NOT EXISTS", "Semi-join"]),
    E("not-in-null", "NOT IN and NULL",
      ["NOT IN returns no rows at all if the list has a NULL in it. Use NOT EXISTS instead"],
      ["Order 7 has a NULL customer_id, so this finds nobody, not even Eve:",
       C("""
SELECT name
FROM customers
WHERE id NOT IN (
  SELECT customer_id FROM orders
);""", expect=[]),
       "For Eve, the database can't tell whether 5 equals the unknown customer of order 7, so it can't say 5 is not in the list. Adding WHERE customer_id IS NOT NULL to the subquery fixes it too."],
      alt=["NOT IN", "NOT IN returns nothing"]),
    E("cte", "Name a subquery: WITH",
      ["WITH name AS (SELECT …) SELECT … FROM name;"],
      ["A common table expression (CTE) names a query, so the main query can use it like a table. Several can follow one WITH, separated by commas.",
       C("""
WITH totals AS (
  SELECT customer_id, SUM(quantity) AS items
  FROM orders
  GROUP BY customer_id
)
SELECT c.name, t.items
FROM totals t
JOIN customers c ON c.id = t.customer_id
WHERE t.items > 2;""", expect=[("Ann", 5), ("Cara", 3), ("Dev", 6)]),
       "MySQL 8.0 or later."],
      alt=["WITH", "CTE", "Common table expression"]),
    E("cte-recursive", "Recursive CTE",
      ["WITH RECURSIVE: a starting row, then UNION ALL with a query that finds the next rows from the last ones"],
      ["Useful for trees and chains. This follows Dev's chain of referrals back: Dev, then Cara who referred him, then Ann.",
       C("""
WITH RECURSIVE chain (
  id, name, referred_by, depth
) AS (
  SELECT id, name, referred_by, 0
  FROM customers
  WHERE id = 4
  UNION ALL
  SELECT c.id, c.name, c.referred_by,
         chain.depth + 1
  FROM customers c
  JOIN chain ON c.id = chain.referred_by
)
SELECT name, depth FROM chain;""", expect=[("Dev", 0), ("Cara", 1), ("Ann", 2)]),
       "It stops when a round finds no new rows. If the data can loop, add a limit, such as WHERE chain.depth < 10.",
       "SQL Server and Oracle leave out the word RECURSIVE. Oracle needs the list of column names after the CTE's name. MySQL 8.0 or later."],
      alt=["WITH RECURSIVE", "Hierarchy", "Tree", "CONNECT BY"]),
]),

S("windows", "Window functions", [
    E("over", "A total beside every row: OVER",
      [Q("""
SELECT id, quantity,
       SUM(quantity) OVER () AS all_items
FROM orders;""")],
      ["A window function works across rows like an aggregate, but keeps every row instead of squashing them into groups. Here each order shows 16, the total of all orders.",
       "MySQL 8.0 or later, SQLite 3.25 or later."],
      alt=["Window function", "OVER", "Analytic function"]),
    E("partition-by", "Per group: PARTITION BY",
      [Q("""
SELECT id, customer_id, quantity,
       SUM(quantity) OVER (
         PARTITION BY customer_id
       ) AS customer_items
FROM orders;""")],
      ["Works out the sum separately for each customer, and shows it on each of their orders: 5 on both of Ann's.",
       "It's like GROUP BY, but without squashing the rows. Useful for a share of the total: quantity * 1.0 / SUM(quantity) OVER (PARTITION BY customer_id)."],
      alt=["PARTITION BY"]),
    E("row-number", "Number the rows: ROW_NUMBER",
      [Q("""
SELECT name, price,
       ROW_NUMBER() OVER (
         ORDER BY price DESC
       ) AS n
FROM products;""",
         expect=[("Rug", 80, 1), ("Lamp", 35, 2), ("Teapot", 24, 3), ("Mug", 6.5, 4)])],
      ["Numbers rows 1, 2, 3 in the order given in OVER. Ties get different numbers, picked in no particular order.",
       "Add PARTITION BY to start again at 1 for each group."],
      alt=["ROW_NUMBER"]),
    E("rank", "RANK and DENSE_RANK",
      [Q("""
SELECT id, quantity,
       RANK() OVER (ORDER BY quantity) AS r,
       DENSE_RANK() OVER (ORDER BY quantity) AS d
FROM orders;""", expect=[(1, 1, 1, 1), (3, 1, 1, 1), (5, 1, 1, 1), (7, 1, 1, 1), (4, 2, 5, 2), (2, 4, 6, 3), (6, 6, 7, 4)])],
      ["Ties share a rank. Four orders have quantity 1, so they're all ranked 1.",
       "RANK then skips to 5, like a sports table: 1, 1, 1, 1, 5, 6, 7. DENSE_RANK doesn't skip: 1, 1, 1, 1, 2, 3, 4."],
      alt=["RANK", "DENSE_RANK", "Ranking", "Ties"]),
    E("top-per-group", "Top row in each group",
      ["Number the rows in each group in a subquery, then keep number 1"],
      ["Each customer's biggest order:",
       C("""
SELECT customer_id, id, quantity
FROM (
  SELECT o.*,
         ROW_NUMBER() OVER (
           PARTITION BY customer_id
           ORDER BY quantity DESC, id
         ) AS n
  FROM orders o
) t
WHERE n = 1;""", expect=[(None, 7, 1), (1, 2, 4), (2, 3, 1), (3, 4, 2), (4, 6, 6)]),
       "Window functions can't go in WHERE, as they're worked out after it. That's why the numbering happens in a subquery. Use RANK instead to keep ties."],
      alt=["Greatest per group", "Latest per group", "Top N per group", "First row per group"]),
    E("running-total", "Running total",
      [Q("""
SELECT id, ordered_on, quantity,
       SUM(quantity) OVER (
         ORDER BY ordered_on, id
       ) AS running
FROM orders;""", expect=RUNNING)],
      ["With ORDER BY inside OVER, SUM adds up from the first row to this one: 1, 5, 6, 8, 9, 15, 16.",
       "By default, rows that tie on the ORDER BY are added together. Ordered by date alone, orders 1 and 2, both on 5 January, would both show 5. Adding id breaks the tie, or say exactly which rows to add up:",
       C("""
SELECT id, quantity,
       SUM(quantity) OVER (
         ORDER BY ordered_on
         ROWS BETWEEN UNBOUNDED PRECEDING
                  AND CURRENT ROW
       ) AS running
FROM orders;""", expect=[(i, q, r) for i, _, q, r in RUNNING]),
       "ROWS BETWEEN 2 PRECEDING AND CURRENT ROW, with AVG, gives a moving average of three rows."],
      alt=["Cumulative sum", "Running sum", "Moving average", "ROWS BETWEEN"]),
    E("lag-lead", "Previous and next row: LAG and LEAD",
      [Q("""
SELECT id, ordered_on,
       LAG(ordered_on) OVER (
         ORDER BY ordered_on, id
       ) AS previous
FROM orders;""")],
      ["LAG gives a value from the row before, in the order given. LEAD gives one from the row after. The first row has no previous one, so it gets NULL.",
       "LAG(quantity, 2, 0) looks 2 rows back, and gives 0 instead of NULL when there's no such row.",
       "Handy for the change since last time: quantity - LAG(quantity) OVER (ORDER BY ordered_on, id)."],
      alt=["LAG", "LEAD", "Previous row", "Next row"]),
]),

S("sets", "Set operations", [
    E("union", "UNION: rows from either query",
      [Q("""
SELECT customer_id FROM orders
WHERE product_id = 1
UNION
SELECT customer_id FROM orders
WHERE product_id = 2;""", expect=[(1,), (3,), (4,)])],
      ["Customers who bought a teapot or a mug: 1, 3 and 4. UNION removes repeated rows, so 1 and 3 appear once."],
      alt=["UNION", "Combine results"]),
    E("union-all", "UNION ALL: keep repeats",
      [Q("""
SELECT customer_id FROM orders
WHERE product_id = 1
UNION ALL
SELECT customer_id FROM orders
WHERE product_id = 2;""", expect=[(1,), (3,), (1,), (3,), (4,)])],
      ["Returns 1, 3, 1, 3, 4: all five rows.",
       "Use UNION ALL unless you need repeats removed. It's faster, as the database doesn't have to look for them."],
      alt=["UNION ALL"]),
    E("intersect", "INTERSECT: rows in both",
      [Q("""
SELECT customer_id FROM orders
WHERE product_id = 1
INTERSECT
SELECT customer_id FROM orders
WHERE product_id = 2;""", expect=[(1,), (3,)])],
      ["Customers who bought both a teapot and a mug: 1 and 3.",
       "MySQL 8.0.31 or later."],
      alt=["INTERSECT"]),
    E("except", "EXCEPT: in the first but not the second",
      [Q("""
SELECT customer_id FROM orders
WHERE product_id = 2
EXCEPT
SELECT customer_id FROM orders
WHERE product_id = 1;""", expect=[(4,)])],
      ["Customers who bought a mug but never a teapot: 4.",
       "Oracle calls it MINUS, and accepts EXCEPT too from 21c. MySQL 8.0.31 or later."],
      alt=["EXCEPT", "MINUS", "Difference"]),
    E("set-rules", "Rules for set operations",
      ["Each query gives the same number of columns, in the same order, with matching types"],
      ["The result takes its column names from the first query.",
       "ORDER BY goes once, at the very end, and sorts the combined result.",
       "In standard SQL, INTERSECT is worked out before UNION and EXCEPT. SQLite doesn't follow that: it works left to right. When mixing them, use a WITH query for each part to make the order clear."],
      alt=["Column count must match"]),
]),

S("changing", "Changing data", [
    E("insert", "Add a row: INSERT",
      [Q("""
INSERT INTO customers (id, name, city)
VALUES (6, 'Finn', 'Hull');""")],
      ["Columns you leave out get their default, or NULL if they have none.",
       "Always list the columns. Without the list, the values must cover every column, in the table's order, and the insert breaks when a column is added."],
      alt=["INSERT", "INSERT INTO", "Add row"]),
    E("insert-several", "Add several rows at once",
      [Q("""
INSERT INTO products (id, name, category, price)
VALUES (5, 'Vase', 'Home', 18.00),
       (6, 'Jug', 'Kitchen', 12.00);""")],
      ["Every database here accepts several rows after VALUES, except Oracle before 23ai. There, use one INSERT per row, or INSERT ALL."],
      alt=["Multi-row insert", "Bulk insert"]),
    E("insert-select", "Copy rows from a query",
      [Q("""
INSERT INTO archived_orders
SELECT *
FROM orders
WHERE ordered_on < '2026-02-01';""")],
      ["Adds the result of the SELECT. There's no VALUES. Here archived_orders has the same columns as orders. List the columns when they don't match.",
       "To make a new table from a query instead: CREATE TABLE new_table AS SELECT … works in PostgreSQL, MySQL, SQLite and Oracle. SQL Server uses SELECT … INTO new_table FROM …."],
      alt=["INSERT SELECT", "INSERT INTO SELECT", "Copy rows", "CREATE TABLE AS", "SELECT INTO"]),
    E("update", "Change rows: UPDATE",
      [Q("""
UPDATE products
SET price = price * 1.1
WHERE category = 'Kitchen';""")],
      ["Changes every row the WHERE matches. Separate several changes with commas: SET price = 7, name = 'Big mug'.",
       "The right-hand side sees the old values, so SET a = b, b = a swaps two columns, except in MySQL, which works through them in turn."],
      alt=["UPDATE", "Change values", "Edit rows"]),
    E("delete", "Remove rows: DELETE",
      [Q("""
DELETE FROM orders
WHERE ordered_on < '2026-02-01';""")],
      ["Deletes the rows the WHERE matches.",
       "A foreign key can stop it. Deleting Ann fails while her orders refer to her, unless the key says ON DELETE CASCADE.",
       "TRUNCATE TABLE orders empties a table quickly. SQLite doesn't have it: use DELETE FROM orders."],
      alt=["DELETE", "Remove rows", "TRUNCATE"]),
    E("no-where-warning", "Warning: UPDATE or DELETE without WHERE",
      ["It changes or deletes every row in the table, with no question asked"],
      ["UPDATE products SET price = 0; sets every price to 0. DELETE FROM orders; empties the table.",
       "Before running one, run a SELECT with the same WHERE to see which rows it will hit. Or start a transaction first, check, then COMMIT or ROLLBACK.",
       "The MySQL command line's --safe-updates option refuses an UPDATE or DELETE whose WHERE doesn't use a key."],
      alt=["Forgot WHERE", "Deleted everything", "Safe updates"]),
    E("transaction", "All or nothing: transactions",
      ["BEGIN, make the changes, then COMMIT to keep them or ROLLBACK to undo them"],
      ["Either every change in the transaction is saved, or none is. Other users don't see the changes until COMMIT.",
       C("""
BEGIN;
UPDATE products
SET price = price - 5
WHERE id = 4;
INSERT INTO orders (
  id, customer_id, product_id,
  quantity, ordered_on
)
VALUES (8, 5, 4, 1, '2026-04-01');
COMMIT;"""),
       "The standard START TRANSACTION works in PostgreSQL and MySQL. SQL Server: BEGIN TRANSACTION. Oracle has no start command: a transaction begins with your first change.",
       "Without a transaction, most tools commit each statement as soon as it runs.",
       "MySQL and Oracle commit straight away when you CREATE, ALTER or DROP a table, so those can't be rolled back. PostgreSQL, SQL Server and SQLite can roll them back."],
      alt=["BEGIN", "COMMIT", "START TRANSACTION", "BEGIN TRANSACTION", "Transaction"]),
    E("rollback", "Undo: ROLLBACK",
      [C("ROLLBACK;", run=False)],
      ["Undoes every change since BEGIN, and ends the transaction.",
       "SAVEPOINT before_rug; marks a point, and ROLLBACK TO SAVEPOINT before_rug; undoes back to it. SQL Server: SAVE TRANSACTION before_rug and ROLLBACK TRANSACTION before_rug."],
      alt=["ROLLBACK", "SAVEPOINT", "Undo"]),
    E("upsert-on-conflict", "Upsert: PostgreSQL and SQLite",
      ["INSERT … ON CONFLICT (key) DO UPDATE SET …"],
      ["Inserts the row, or updates it if one with the same key is already there. EXCLUDED is the row you tried to insert:",
       C("""
INSERT INTO products (id, name, category, price)
VALUES (2, 'Mug', 'Kitchen', 7.00)
ON CONFLICT (id)
DO UPDATE SET price = excluded.price;"""),
       "The key must have a primary key or UNIQUE constraint. ON CONFLICT DO NOTHING skips the row instead.",
       "PostgreSQL 9.5 or later, SQLite 3.24 or later."],
      alt=["Upsert", "ON CONFLICT", "Insert or update", "DO NOTHING"]),
    E("upsert-mysql", "Upsert: MySQL",
      ["INSERT … ON DUPLICATE KEY UPDATE …"],
      ["Updates instead when the new row clashes with a primary key or UNIQUE column. new names the row you tried to insert:",
       C("""
INSERT INTO products (id, name, category, price)
VALUES (2, 'Mug', 'Kitchen', 7.00) AS new
ON DUPLICATE KEY UPDATE price = new.price;""", run=False),
       "Naming the row (AS new) needs MySQL 8.0.19 or later. Before that, write price = VALUES(price).",
       "INSERT IGNORE skips clashing rows instead, but it also hides other errors."],
      alt=["ON DUPLICATE KEY UPDATE", "INSERT IGNORE", "MySQL upsert"]),
    E("merge", "Upsert: MERGE",
      ["MERGE INTO table USING source ON (match) WHEN MATCHED THEN UPDATE … WHEN NOT MATCHED THEN INSERT …"],
      ["The standard way, in SQL Server, Oracle and PostgreSQL 15 or later. Not in MySQL or SQLite.",
       C("""
MERGE INTO products p
USING (
  SELECT 2 AS id, 'Mug' AS name,
         'Kitchen' AS category,
         7.00 AS price
) s
ON (p.id = s.id)
WHEN MATCHED THEN
  UPDATE SET price = s.price
WHEN NOT MATCHED THEN
  INSERT (id, name, category, price)
  VALUES (s.id, s.name, s.category, s.price);""", run=False),
       "Oracle before 23ai needs FROM DUAL after the SELECT in USING. SQL Server needs the semicolon at the end."],
      alt=["MERGE", "SQL Server upsert", "Oracle upsert"]),
    E("returning", "See what changed: RETURNING",
      [Q("""
UPDATE products
SET price = price * 1.1
WHERE id = 1
RETURNING id, price;""")],
      ["Returns the rows as they are after the change. It works on INSERT, UPDATE and DELETE, and is handy for getting the id a new row was given.",
       "PostgreSQL, and SQLite 3.35 or later. SQL Server uses OUTPUT inserted.id, inserted.price, placed before WHERE. MySQL doesn't have it. Oracle's RETURNING … INTO puts the values into variables, in PL/SQL."],
      alt=["RETURNING", "OUTPUT", "Get new id"]),
]),

S("tables", "Tables", [
    E("create-table", "Create a table",
      ["CREATE TABLE name (column type constraints, …);"],
      ["The sample orders table:",
       C("""
CREATE TABLE orders (
  id          INTEGER PRIMARY KEY,
  customer_id INTEGER,
  product_id  INTEGER NOT NULL,
  quantity    INTEGER NOT NULL DEFAULT 1,
  ordered_on  DATE NOT NULL,
  FOREIGN KEY (customer_id)
    REFERENCES customers (id),
  FOREIGN KEY (product_id)
    REFERENCES products (id)
);""", run=False),
       "Each column has a name, a type, and any rules it must follow, called constraints. Rules about several columns, such as a foreign key, can go at the end.",
       "CREATE TABLE IF NOT EXISTS doesn't fail when the table is already there: PostgreSQL, MySQL, SQLite and Oracle 23ai. SQL Server doesn't have it."],
      alt=["CREATE TABLE", "New table", "Schema"]),
    E("types", "Common column types",
      ["INTEGER, DECIMAL(10, 2), VARCHAR(100), DATE, TIMESTAMP, BOOLEAN"],
      ["DECIMAL(10, 2) holds exact numbers with 2 decimal places, right for money. FLOAT and REAL are approximate.",
       "Long text: TEXT in PostgreSQL, MySQL and SQLite, VARCHAR(MAX) in SQL Server, CLOB in Oracle. Oracle calls VARCHAR VARCHAR2, and its numbers are NUMBER.",
       "Dates: Oracle's DATE includes a time of day. In SQL Server, TIMESTAMP isn't a date at all: use DATETIME2.",
       "BOOLEAN: SQL Server uses BIT, and Oracle has it only from 23ai. In MySQL it's another name for a small number, TINYINT(1).",
       "SQLite treats types as a hint, and lets any column hold any value, unless the table is created STRICT (3.37 or later)."],
      alt=["Data types", "VARCHAR", "INTEGER", "DECIMAL", "BOOLEAN", "Date types"]),
    E("primary-key", "Primary key",
      [C("id INTEGER PRIMARY KEY", run=False)],
      ["The column that identifies each row. It must be unique and can't be NULL. A table has one.",
       "A key made of two columns goes at the end, as a table constraint: PRIMARY KEY (order_id, line_no)."],
      alt=["PRIMARY KEY", "Composite key"]),
    E("identity", "Number new rows automatically",
      [C("id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY", run=False)],
      ["The database gives each new row the next number. This is the standard form, for PostgreSQL 10 or later and Oracle 12c or later. Older PostgreSQL uses SERIAL.",
       "MySQL: id INT AUTO_INCREMENT PRIMARY KEY. SQL Server: id INT IDENTITY(1, 1) PRIMARY KEY. SQLite: id INTEGER PRIMARY KEY is numbered automatically.",
       "GENERATED ALWAYS refuses an id you supply. GENERATED BY DEFAULT lets you supply one."],
      alt=["Auto increment", "AUTO_INCREMENT", "IDENTITY", "SERIAL", "Sequence"]),
    E("foreign-key", "Foreign key",
      [C("FOREIGN KEY (customer_id) REFERENCES customers (id)", run=False)],
      ["Makes sure each order's customer_id is a real customer's id, or NULL.",
       "By default, deleting a customer who has orders fails. Add ON DELETE CASCADE to delete their orders too, or ON DELETE SET NULL to keep them with no customer.",
       "SQLite only checks foreign keys after PRAGMA foreign_keys = ON;, which each connection must run.",
       "Use this separate FOREIGN KEY form in MySQL. Before 9.0, MySQL ignores a REFERENCES written after a column, without saying so."],
      alt=["FOREIGN KEY", "REFERENCES", "ON DELETE CASCADE", "Relationship"]),
    E("not-null", "Must have a value: NOT NULL",
      [C("name VARCHAR(100) NOT NULL", run=False)],
      ["An INSERT or UPDATE that leaves it NULL fails."],
      alt=["NOT NULL", "Required column"]),
    E("unique", "No repeats: UNIQUE",
      [C("email VARCHAR(200) UNIQUE", run=False)],
      ["No two rows can have the same value.",
       "Most databases allow many NULLs in a UNIQUE column, as no NULL equals another. SQL Server allows only one. UNIQUE (a, b) makes the pair unique."],
      alt=["UNIQUE", "Unique constraint"]),
    E("default", "Value when none is given: DEFAULT",
      [C("quantity INTEGER NOT NULL DEFAULT 1", run=False)],
      ["Used when an INSERT leaves the column out.",
       "For today's date: DEFAULT CURRENT_DATE in PostgreSQL and SQLite. MySQL 8.0.13 or later needs brackets: DEFAULT (CURRENT_DATE). SQL Server: DEFAULT GETDATE(). Oracle: DEFAULT SYSDATE."],
      alt=["DEFAULT", "Default value"]),
    E("check", "Rule for a value: CHECK",
      [C("price DECIMAL(10, 2) CHECK (price >= 0)", run=False)],
      ["Refuses any row where the condition is false. A NULL makes the condition unknown, not false, so NULL gets through.",
       "MySQL ignored CHECK before 8.0.16."],
      alt=["CHECK", "Constraint", "Validation"]),
    E("add-column", "Add a column",
      [Q("""
ALTER TABLE customers
ADD COLUMN phone VARCHAR(20);""")],
      ["SQL Server and Oracle leave out the word COLUMN:",
       C("""
ALTER TABLE customers
ADD phone VARCHAR(20);""", run=False),
       "Existing rows get NULL, or the column's DEFAULT."],
      alt=["ALTER TABLE ADD", "New column"]),
    E("rename-column", "Rename or remove a column",
      [Q("""
ALTER TABLE customers
RENAME COLUMN city TO town;""")],
      ["MySQL 8.0 or later, SQLite 3.25 or later. SQL Server uses:",
       C("""
EXEC sp_rename
  'customers.city', 'town', 'COLUMN';""", run=False),
       "To remove one:",
       C("""
ALTER TABLE customers
DROP COLUMN city;"""),
       "SQLite 3.35 or later, and not for a column that's a key, UNIQUE or indexed."],
      alt=["ALTER TABLE", "RENAME COLUMN", "DROP COLUMN", "Remove column"]),
    E("drop-table", "Delete a table",
      [C("DROP TABLE IF EXISTS archived_orders;")],
      ["Removes the table and all its rows. IF EXISTS stops it failing if there's no such table: not in SQL Server before 2016 or Oracle before 23ai.",
       "A table another table's foreign key refers to can't be dropped until that key is gone."],
      alt=["DROP TABLE"]),
    E("index", "Speed up searches: CREATE INDEX",
      [Q("""
CREATE INDEX idx_orders_customer
ON orders (customer_id);""")],
      ["Lets the database find rows by that column without reading the whole table. Worth it on columns used often in WHERE, JOIN or ORDER BY.",
       "Each index slows down INSERT, UPDATE and DELETE a little, and takes space.",
       "Primary keys and UNIQUE columns already have one. Foreign keys don't, except in MySQL, so index them yourself.",
       "CREATE UNIQUE INDEX also stops repeats."],
      alt=["Index", "CREATE INDEX", "Performance", "Slow query"]),
    E("view", "Save a query: CREATE VIEW",
      [Q("""
CREATE VIEW big_orders AS
SELECT *
FROM orders
WHERE quantity > 2;""")],
      ["A view is a saved query you can use like a table: SELECT * FROM big_orders. It holds no data of its own, so it's always up to date."],
      alt=["VIEW", "CREATE VIEW"]),
]),

S("order", "The order a query runs in", [
    E("run-order", "The order the parts of a query run in",
      ["FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT"],
      [{"steps": [
          "FROM and JOIN: put together the rows from the tables.",
          "WHERE: keep the rows that match.",
          "GROUP BY: squash the rows into groups.",
          "HAVING: keep the groups that match.",
          "SELECT: work out the columns, including window functions, then DISTINCT.",
          "ORDER BY: sort.",
          "LIMIT, OFFSET or FETCH: keep only some of the rows."]},
       "It isn't the order you write them in. The database can do the work in any order it likes, as long as the result is the same as this.",
       "Most confusing errors come from using something before it exists. The entries below are the common ones."],
      alt=["Logical query processing", "Order of execution", "Query order"]),
    E("alias-in-where", "Why WHERE can't use a column alias",
      ["WHERE runs before SELECT, so the alias doesn't exist yet. Repeat the expression"],
      ["This fails in most databases:",
       C("""
SELECT name, price * 1.2 AS with_vat
FROM products
WHERE with_vat > 30;""", run=False),
       "Write WHERE price * 1.2 > 30, or put the calculation in a subquery or WITH query and filter outside it.",
       "SQLite accepts the alias, but PostgreSQL, MySQL, SQL Server and Oracle don't."],
      alt=["column does not exist", "Invalid column name", "Unknown column in where clause"]),
    E("aggregate-in-where", "Why WHERE can't use COUNT or SUM",
      ["Rows aren't grouped yet when WHERE runs. Use HAVING"],
      ["WHERE COUNT(*) > 1 fails. See HAVING vs WHERE."],
      alt=["aggregate functions are not allowed in WHERE", "Invalid use of group function"]),
    E("window-in-where", "Why WHERE can't use ROW_NUMBER",
      ["Window functions are worked out with SELECT, after WHERE. Filter in an outer query"],
      ["See Top row in each group, under Window functions.",
       "Some databases, such as Snowflake and DuckDB, add a QUALIFY clause for this. None of the five here has it."],
      alt=["QUALIFY", "window functions are not allowed in WHERE"]),
    E("alias-in-order-by", "ORDER BY can use aliases",
      [Q("""
SELECT name, price * 1.2 AS with_vat
FROM products
ORDER BY with_vat;""")],
      ["ORDER BY runs after SELECT, so the alias exists by then.",
       "In PostgreSQL and SQL Server, the alias must stand on its own: ORDER BY with_vat works, but ORDER BY with_vat + 1 doesn't."],
      alt=["Sort by alias"]),
    E("alias-in-group-by", "GROUP BY with an alias",
      [Q("""
SELECT UPPER(category) AS cat, COUNT(*)
FROM products
GROUP BY cat;""")],
      ["PostgreSQL, MySQL and SQLite accept it, though GROUP BY runs before SELECT. SQL Server doesn't, and Oracle does only from 23ai. Repeat the expression there: GROUP BY UPPER(category)."],
      alt=["Group by alias"]),
]),

S("dialects", "Dates, text and other differences", [
    E("today", "Today's date and time",
      [C("SELECT CURRENT_DATE, CURRENT_TIMESTAMP;")],
      ["Standard, and works in PostgreSQL, MySQL and SQLite. SQLite gives text in UTC.",
       "SQL Server: CAST(GETDATE() AS date), and CURRENT_TIMESTAMP or GETDATE() for the time now.",
       "Oracle: SYSDATE is the database server's date and time. CURRENT_DATE uses your session's time zone. Both include the time of day: TRUNC(SYSDATE) gives midnight. Before 23ai, add FROM DUAL to a SELECT with no table."],
      alt=["Now", "Current date", "GETDATE", "SYSDATE", "NOW()"]),
    E("add-days", "Add days to a date",
      ["Different in each database: see the detail"],
      ["A week after each order:",
       C("ordered_on + 7", title="PostgreSQL and Oracle", run=False),
       C("DATE_ADD(ordered_on, INTERVAL 7 DAY)", title="MySQL", run=False),
       C("DATEADD(day, 7, ordered_on)", title="SQL Server", run=False),
       C("date(ordered_on, '+7 days')", title="SQLite", run=False),
       "PostgreSQL also takes ordered_on + INTERVAL '7 days', and Oracle ordered_on + INTERVAL '7' DAY. Use month or year instead of day for those."],
      alt=["DATEADD", "DATE_ADD", "Date arithmetic", "Add months"]),
    E("days-between", "Days between two dates",
      ["Different in each database: see the detail"],
      ["Days from each order to 1 April 2026:",
       C("DATE '2026-04-01' - ordered_on", title="PostgreSQL and Oracle", run=False),
       C("DATEDIFF('2026-04-01', ordered_on)", title="MySQL", run=False),
       C("DATEDIFF(day, ordered_on, '2026-04-01')", title="SQL Server", run=False),
       C("julianday('2026-04-01') - julianday(ordered_on)", title="SQLite", run=False),
       "Watch the order: MySQL puts the later date first, SQL Server the earlier one. In Oracle, a DATE has a time of day, so the answer can have a fraction."],
      alt=["DATEDIFF", "Date difference", "Age"]),
    E("date-parts", "Year or month of a date",
      [Q("""
SELECT EXTRACT(YEAR FROM ordered_on)
FROM orders;""", run=False)],
      ["Standard, and works in PostgreSQL, MySQL and Oracle. SQL Server: YEAR(ordered_on) or DATEPART(year, ordered_on). SQLite: strftime('%Y', ordered_on), which gives text.",
       "To group by month:",
       C("date_trunc('month', ordered_on)", title="PostgreSQL", run=False),
       C("DATE_FORMAT(ordered_on, '%Y-%m')", title="MySQL", run=False),
       C("DATETRUNC(month, ordered_on)", title="SQL Server 2022 or later", run=False),
       C("strftime('%Y-%m', ordered_on)", title="SQLite", run=False),
       C("TRUNC(ordered_on, 'MM')", title="Oracle", run=False)],
      alt=["EXTRACT", "YEAR", "DATEPART", "Group by month", "date_trunc", "strftime"]),
    E("text-length", "Length of text",
      [Q("""
SELECT name, LENGTH(name)
FROM customers;""")],
      ["PostgreSQL, SQLite and Oracle. SQL Server: LEN(name), which ignores spaces at the end.",
       "In MySQL, LENGTH counts bytes, so é counts as 2. Use CHAR_LENGTH(name) to count characters."],
      alt=["LENGTH", "LEN", "CHAR_LENGTH", "String length"]),
    E("substring", "Part of the text",
      [Q("""
SELECT SUBSTR(name, 1, 3)
FROM customers;""")],
      ["From character 1, 3 characters long. Counting starts at 1.",
       "SUBSTR works in PostgreSQL, MySQL, SQLite and Oracle. SQL Server has only SUBSTRING(name, 1, 3), which all but Oracle accept."],
      alt=["SUBSTRING", "SUBSTR", "Left", "First characters"]),
    E("text-functions", "Text functions that match everywhere",
      [Q("""
SELECT UPPER(name),
       LOWER(name),
       TRIM('  x  '),
       REPLACE(email, '@example.com', '')
FROM customers;""")],
      ["UPPER, LOWER, TRIM and REPLACE work the same in all five. TRIM needs SQL Server 2017 or later.",
       "Finding text inside text differs: POSITION('a' IN name) in PostgreSQL and MySQL, INSTR(name, 'a') in MySQL, SQLite and Oracle, CHARINDEX('a', name) in SQL Server."],
      alt=["UPPER", "LOWER", "TRIM", "REPLACE", "INSTR", "CHARINDEX", "POSITION"]),
    E("select-without-table", "SELECT with no table",
      [C("SELECT 1 + 1;", expect=[(2,)])],
      ["Handy to try out an expression. Oracle before 23ai needs a table, so it has a one-row table called DUAL: SELECT 1 + 1 FROM DUAL."],
      alt=["DUAL", "FROM DUAL"]),
]),
]


def images():
    out = []
    for join in drawings.JOINS:
        what = {"inner": "rows that match in both tables",
                "left": "every row of the first table, with matches from the second",
                "right": "every row of the second table, with matches from the first",
                "full": "every row of both tables, matched where possible",
                "cross": "every row of one table paired with every row of the other",
                "self": "rows of one table linked to other rows of the same table",
                "anti": "rows of the first table with no match in the second"}[join]
        out.append({"id": f"join-{join}", "svg": drawings.draw(STYLE, join),
                    "description": f"Join diagram: {what}",
                    "size": IMAGE_SIZE, "position": IMAGE_POSITION})
    return out


SHEET = {
    "schemaVersion": 1,
    "title": "SQL",
    "description": "Writing SQL: selecting, filtering, sorting, joins, grouping, subqueries, window functions, set operations, changing data and making tables. Every example uses one small sample database, and notes where the main databases differ.",
    "tags": ["database", "queries", "postgresql", "mysql", "sqlite", "sql server", "oracle", "data", "developer"],
}

# What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
PREVIEW = [
    "select-columns", "case", "where", "like", "order-by", "limit", "inner-join", "left-join", "anti-join",
    "group-by", "having", "exists", "cte", "row-number", "running-total", "union", "insert", "update",
    "primary-key", "date-parts",
]

ABOUT = {"group": "Computing", "licence": "CC-BY-4.0", "credits": [], "preview": PREVIEW}


def strip(sections):
    return [{**s, "entries": [{k: v for k, v in e.items() if not k.startswith("_")} for e in s["entries"]]}
            for s in sections]


def main():
    sheet = {**SHEET, "images": images(), "sections": strip(SECTIONS)}
    os.makedirs(SHEET_DIR, exist_ok=True)
    with open(os.path.join(SHEET_DIR, "sheet.json"), "w") as f:
        json.dump(sheet, f, indent=2, ensure_ascii=False)
        f.write("\n")
    with open(os.path.join(SHEET_DIR, "about.json"), "w") as f:
        json.dump(ABOUT, f, indent=2, ensure_ascii=False)
        f.write("\n")
    n = sum(len(s["entries"]) for s in SECTIONS)
    print(f"Wrote {n} entries in {len(SECTIONS)} sections.")


if __name__ == "__main__":
    main()
