"""Builds the US Presidents sheet: sheet.json and about.json.

    python3 tools/us-presidents/build.py

Edit the text here, then run it. The portraits come from traced/ (see trace.py).
After each inauguration, add the new presidency to PRESIDENTS, set the outgoing
one's end year, and update AS_OF.
"""
import datetime, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET_DIR = os.path.join(HERE, "..", "..", "sheets", "us-presidents")
TRACED_DIR = os.path.join(HERE, "traced")
AS_OF = "December 2026"

# How each portrait is shown: the same width for all, at the entry's side.
IMAGE_SIZE = "6em"
IMAGE_POSITION = "align"

# Eras, in order, each with the first presidency number in it.
ERAS = [
    ("founding-era", "The founding era (1789–1829)", 1),
    ("before-civil-war", "The road to the Civil War (1829–1861)", 7),
    ("civil-war", "The Civil War and Reconstruction (1861–1877)", 16),
    ("gilded-age", "The Gilded Age (1877–1901)", 19),
    ("progressive-era", "The Progressive Era and World War I (1901–1921)", 26),
    ("depression-ww2", "The 1920s, the Depression and World War II (1921–1945)", 29),
    ("cold-war", "The Cold War (1945–1993)", 33),
    ("since-1993", "Since the Cold War (1993 on)", 42),
]

# One row per presidency, in order. Dates of birth and death, places of birth and parties
# are checked against the Miller Center (verify.py). Vice presidents and years against the
# House of Representatives' list. `ended` is how the presidency ended, when it's unusual.
#  (number, id, label, person, alt names, start year, end year or None, party,
#   vice presidents, born in, born, died, facts, ended)
P = []


def president(n, pid, label, person, alt, start, end, party, vp, born_in, born, died, facts, ended=None):
    P.append(dict(n=n, id=pid, label=label, person=person, alt=alt, start=start, end=end, party=party,
                  vp=vp, born_in=born_in, born=born, died=died, facts=facts, ended=ended))


president(1, "george-washington", "George Washington", "george-washington", [], 1789, 1797,
          "No party", "John Adams", "Virginia", "1732-02-22", "1799-12-14", [
              "Commanded the Continental Army in the War of Independence, then chaired the convention that wrote the Constitution in 1787.",
              "The only president elected unanimously by the Electoral College, both times. He took office in New York City, the first capital.",
              "Stepped down after two terms, a custom every president kept until Franklin D. Roosevelt. He belonged to no party, and warned against them in his Farewell Address.",
          ])
president(2, "john-adams", "John Adams", "john-adams", [], 1797, 1801,
          "Federalist", "Thomas Jefferson", "Massachusetts", "1735-10-30", "1826-07-04", [
              "Kept the country out of a full war with France during the Quasi-War, an undeclared war at sea.",
              "Signed the Alien and Sedition Acts (1798), which made it a crime to publish false or malicious criticism of the government.",
              "The first president to live in the White House, from November 1800.",
          ], "Lost the 1800 election to his own vice president, Thomas Jefferson.")
president(3, "thomas-jefferson", "Thomas Jefferson", "thomas-jefferson", [], 1801, 1809,
          "Democratic-Republican", "Aaron Burr, then George Clinton", "Virginia", "1743-04-13", "1826-07-04", [
              "Wrote the first draft of the Declaration of Independence (1776).",
              "Bought the Louisiana Territory from France in 1803, roughly doubling the country's size, and sent Lewis and Clark to explore the West.",
              "Signed the law ending the import of enslaved people, from 1808.",
          ])
president(4, "james-madison", "James Madison", "james-madison", [], 1809, 1817,
          "Democratic-Republican", "George Clinton (died 1812), then Elbridge Gerry (died 1814)", "Virginia", "1751-03-16", "1836-06-28", [
              "Called the Father of the Constitution, he also drafted the Bill of Rights.",
              "Led the country in the War of 1812 against Britain. British troops burned the White House and the Capitol in 1814.",
              "Both his vice presidents died in office.",
          ])
president(5, "james-monroe", "James Monroe", "james-monroe", [], 1817, 1825,
          "Democratic-Republican", "Daniel D. Tompkins", "Virginia", "1758-04-28", "1831-07-04", [
              "His presidency is known as the Era of Good Feelings: the Federalists faded away, and he was re-elected in 1820 with no serious opponent.",
              "Signed the Missouri Compromise (1820), admitting Missouri as a slave state and Maine as a free one.",
              "Set out the Monroe Doctrine (1823): Europe should start no new colonies in the Americas. Spain gave up Florida under a treaty of 1819.",
          ])
president(6, "john-quincy-adams", "John Quincy Adams", "john-quincy-adams", [], 1825, 1829,
          "Democratic-Republican", "John C. Calhoun", "Massachusetts", "1767-07-11", "1848-02-23", [
              "Son of John Adams, the 2nd president.",
              "No candidate won a majority of electoral votes in 1824, so the House of Representatives chose him, although Andrew Jackson had won more votes.",
              "After losing in 1828, he served 17 years in the House of Representatives, where he argued against slavery.",
          ])
president(7, "andrew-jackson", "Andrew Jackson", "andrew-jackson", [], 1829, 1837,
          "Democratic", "John C. Calhoun (resigned 1832), then Martin Van Buren",
          "the Waxhaws, on the North Carolina–South Carolina border", "1767-03-15", "1845-06-08", [
              "A general, famous for winning the Battle of New Orleans (1815). The first Democratic president.",
              "Signed the Indian Removal Act (1830), under which Native American nations were forced west of the Mississippi. Thousands died on the journeys, known as the Trail of Tears.",
              "Vetoed renewing the Second Bank of the United States, and faced down South Carolina when it tried to cancel federal tariffs within its borders (the Nullification Crisis).",
          ])
president(8, "martin-van-buren", "Martin Van Buren", "martin-van-buren", [], 1837, 1841,
          "Democratic", "Richard M. Johnson", "New York", "1782-12-05", "1862-07-24", [
              "The first president born a citizen of the United States. Those before him were born British subjects.",
              "A financial crash, the Panic of 1837, began weeks after he took office, and was followed by years of depression.",
          ], "Lost the 1840 election to William Henry Harrison.")
president(9, "william-henry-harrison", "William Henry Harrison", "william-henry-harrison", [], 1841, 1841,
          "Whig", "John Tyler", "Virginia", "1773-02-09", "1841-04-04", [
              "A general, known for the Battle of Tippecanoe (1811). The first Whig president.",
          ], "Died of an illness on 4 April 1841, a month after taking office: the shortest presidency, and the first to end in death.")
president(10, "john-tyler", "John Tyler", "john-tyler", [], 1841, 1845,
          "Whig, expelled by the party in 1841", "None", "Virginia", "1790-03-29", "1862-01-18", [
              "The first vice president to take over on a president's death. He insisted he was fully president, not just acting, and every successor since has followed him.",
              "Vetoed his own party's bills, so the Whigs threw him out.",
              "Signed the resolution to annex Texas, days before he left office in 1845.",
          ])
president(11, "james-k-polk", "James K. Polk", "james-k-polk", [], 1845, 1849,
          "Democratic", "George M. Dallas", "North Carolina", "1795-11-02", "1849-06-15", [
              "Led the Mexican–American War (1846–1848), after which Mexico gave up California and most of the Southwest.",
              "Settled the Oregon border with Britain at the 49th parallel (1846).",
              "Promised to serve only one term, and kept to it. He died three months after leaving office.",
          ])
president(12, "zachary-taylor", "Zachary Taylor", "zachary-taylor", [], 1849, 1850,
          "Whig", "Millard Fillmore", "Virginia", "1784-11-24", "1850-07-09", [
              "A career army general and hero of the Mexican–American War, with no experience in politics.",
              "Although he owned slaves, he wanted California admitted as a free state.",
          ], "Died of a stomach illness on 9 July 1850, 16 months into his term.")
president(13, "millard-fillmore", "Millard Fillmore", "millard-fillmore", [], 1850, 1853,
          "Whig", "None", "New York", "1800-01-07", "1874-03-08", [
              "Took over on Taylor's death, and signed the Compromise of 1850, which included a stricter Fugitive Slave Act.",
              "Sent Commodore Perry's expedition to Japan, which opened it to American trade.",
              "The last Whig president. His party didn't choose him to run in 1852.",
          ])
president(14, "franklin-pierce", "Franklin Pierce", "franklin-pierce", [], 1853, 1857,
          "Democratic", "William R. King (died 1853)", "New Hampshire", "1804-11-23", "1869-10-08", [
              "Signed the Kansas–Nebraska Act (1854), which let settlers vote on whether to allow slavery. Fighting broke out in what became known as Bleeding Kansas.",
              "Bought southern Arizona and New Mexico from Mexico in the Gadsden Purchase (1853–1854).",
              "His party didn't choose him to run again in 1856.",
          ])
president(15, "james-buchanan", "James Buchanan", "james-buchanan", [], 1857, 1861,
          "Democratic", "John C. Breckinridge", "Pennsylvania", "1791-04-23", "1868-06-01", [
              "The Supreme Court's Dred Scott decision (1857), which said Black Americans couldn't be citizens, came two days after he took office.",
              "Seven Southern states left the Union between Lincoln's election and Buchanan's last day.",
              "The only president who never married.",
          ])
president(16, "abraham-lincoln", "Abraham Lincoln", "abraham-lincoln", ["Honest Abe"], 1861, 1865,
          "Republican (National Union in 1864)", "Hannibal Hamlin, then Andrew Johnson", "Kentucky", "1809-02-12", "1865-04-15", [
              "Led the Union through the Civil War (1861–1865). The first Republican president.",
              "Issued the Emancipation Proclamation (1863), declaring enslaved people in the rebel states free, and pushed the 13th Amendment, which ended slavery, through Congress.",
              "Gave the Gettysburg Address (1863), one of the best-known speeches in American history.",
          ], "Shot by John Wilkes Booth at Ford's Theatre in Washington on 14 April 1865, days after the main Confederate army surrendered. He died the next morning: the first president to be assassinated.")
president(17, "andrew-johnson", "Andrew Johnson", "andrew-johnson", [], 1865, 1869,
          "National Union (a Democrat)", "None", "North Carolina", "1808-12-29", "1875-07-31", [
              "A Southern Democrat who stayed loyal to the Union, chosen as Lincoln's running mate in 1864.",
              "Clashed with Congress over Reconstruction, vetoing civil rights laws, which Congress passed anyway. The 13th Amendment, ending slavery, came into force in his first year.",
              "The first president to be impeached (1868). The Senate fell one vote short of removing him.",
              "Bought Alaska from Russia (1867).",
          ])
president(18, "ulysses-s-grant", "Ulysses S. Grant", "ulysses-s-grant", [], 1869, 1877,
          "Republican", "Schuyler Colfax, then Henry Wilson (died 1875)", "Ohio", "1822-04-27", "1885-07-23", [
              "Commanded the Union armies that won the Civil War.",
              "Used federal troops and the courts against the Ku Klux Klan. The 15th Amendment (1870) barred denying the vote because of race.",
              "Several of his appointees were caught up in corruption scandals.",
              "Signed the law creating Yellowstone, the world's first national park (1872).",
          ])
president(19, "rutherford-b-hayes", "Rutherford B. Hayes", "rutherford-b-hayes", [], 1877, 1881,
          "Republican", "William A. Wheeler", "Ohio", "1822-10-04", "1893-01-17", [
              "Won the disputed 1876 election by one electoral vote, after a special commission gave him all the contested votes.",
              "Withdrew the last federal troops from the South (1877), ending Reconstruction.",
              "Promised to serve only one term, and kept to it.",
          ])
president(20, "james-a-garfield", "James A. Garfield", "james-a-garfield", [], 1881, 1881,
          "Republican", "Chester A. Arthur", "Ohio", "1831-11-19", "1881-09-19", [
              "A Civil War general and long-serving member of Congress.",
          ], "Shot at a Washington railway station on 2 July 1881 by Charles Guiteau, who had wanted a government job. He died of his wounds on 19 September.")
president(21, "chester-a-arthur", "Chester A. Arthur", "chester-a-arthur", [], 1881, 1885,
          "Republican", "None", "Vermont", "1829-10-05", "1886-11-18", [
              "Took over on Garfield's death.",
              "Signed the Pendleton Act (1883), so that many government jobs went to those who passed exams, not to political supporters.",
              "Signed the Chinese Exclusion Act (1882), which barred Chinese workers from coming to the US.",
              "His party didn't choose him to run in 1884.",
          ])
president(22, "grover-cleveland-22", "Grover Cleveland (first term)", "grover-cleveland", ["22nd president"], 1885, 1889,
          "Democratic", "Thomas A. Hendricks (died 1885)", "New Jersey", "1837-03-18", "1908-06-24", [
              "The first Democrat elected after the Civil War.",
              "Signed the Interstate Commerce Act (1887), the first federal law to regulate railways.",
              "Married Frances Folsom in the White House (1886), the only president to wed there.",
          ], "Lost the 1888 election to Benjamin Harrison, although he won more votes, then beat Harrison in 1892.")
president(23, "benjamin-harrison", "Benjamin Harrison", "benjamin-harrison", [], 1889, 1893,
          "Republican", "Levi P. Morton", "Ohio", "1833-08-20", "1901-03-13", [
              "Grandson of William Henry Harrison, the 9th president.",
              "Signed the Sherman Antitrust Act (1890), the first federal law against monopolies.",
              "Six states joined: North Dakota, South Dakota, Montana, Washington, Idaho and Wyoming.",
          ], "Lost the 1892 election to Grover Cleveland, the man he'd beaten in 1888.")
president(24, "grover-cleveland-24", "Grover Cleveland (second term)", "grover-cleveland", ["24th president"], 1893, 1897,
          "Democratic", "Adlai E. Stevenson", "New Jersey", "1837-03-18", "1908-06-24", [
              "The first president to serve two terms that weren't one after the other, so he's counted as both the 22nd and the 24th.",
              "The Panic of 1893 began early in his term, followed by a deep depression.",
              "Sent federal troops to Chicago to end the Pullman railway strike (1894).",
          ])
president(25, "william-mckinley", "William McKinley", "william-mckinley", [], 1897, 1901,
          "Republican", "Garret A. Hobart (died 1899), then Theodore Roosevelt", "Ohio", "1843-01-29", "1901-09-14", [
              "Led the Spanish–American War (1898), after which the US took Puerto Rico, Guam and the Philippines.",
              "Annexed Hawaii (1898).",
          ], "Shot by Leon Czolgosz at the Pan-American Exposition in Buffalo, New York, on 6 September 1901. He died on 14 September.")
president(26, "theodore-roosevelt", "Theodore Roosevelt", "theodore-roosevelt", ["Teddy Roosevelt", "TR"], 1901, 1909,
          "Republican", "None, then Charles W. Fairbanks", "New York", "1858-10-27", "1919-01-06", [
              "Took over on McKinley's death, and at 42 is still the youngest person to become president.",
              "Broke up big business monopolies (trust-busting), and signed the first federal food and drug safety laws (1906).",
              "Set aside about 230 million acres as national forests, parks, monuments and wildlife refuges.",
              "Began the building of the Panama Canal, and won the Nobel Peace Prize (1906) for helping end the Russo-Japanese War.",
          ])
president(27, "william-howard-taft", "William Howard Taft", "william-howard-taft", [], 1909, 1913,
          "Republican", "James S. Sherman (died 1912)", "Ohio", "1857-09-15", "1930-03-08", [
              "Congress passed the 16th Amendment, allowing a federal income tax, during his term. It came into force in 1913.",
              "Later Chief Justice of the United States (1921–1930), the only person to hold both offices.",
          ], "Came third in the 1912 election, after Theodore Roosevelt split the Republican vote by running for a new Progressive Party.")
president(28, "woodrow-wilson", "Woodrow Wilson", "woodrow-wilson", [], 1913, 1921,
          "Democratic", "Thomas R. Marshall", "Virginia", "1856-12-28", "1924-02-03", [
              "Created the Federal Reserve (1913), the US central bank. His government also segregated many federal offices.",
              "Took the US into World War I in 1917.",
              "Proposed the League of Nations and won the Nobel Peace Prize for it, but the Senate refused to let the US join.",
              "Women won the vote nationwide with the 19th Amendment (1920). A stroke in 1919 left him seriously ill for the rest of his term.",
          ])
president(29, "warren-g-harding", "Warren G. Harding", "warren-g-harding", [], 1921, 1923,
          "Republican", "Calvin Coolidge", "Ohio", "1865-11-02", "1923-08-02", [
              "Promised a \"return to normalcy\" after World War I.",
              "Hosted the Washington Naval Conference (1921–1922), at which the great powers agreed to limit their navies.",
              "The Teapot Dome scandal, in which a member of his cabinet took bribes for leases on government oil fields, came fully to light after his death.",
          ], "Died suddenly in San Francisco on 2 August 1923, probably of a heart attack.")
president(30, "calvin-coolidge", "Calvin Coolidge", "calvin-coolidge", [], 1923, 1929,
          "Republican", "None, then Charles G. Dawes", "Vermont", "1872-07-04", "1933-01-05", [
              "Took over on Harding's death. He was sworn in by his father, a notary public, at the family home in Vermont.",
              "Cut taxes and government spending during the boom years of the Roaring Twenties.",
              "Signed the Indian Citizenship Act (1924), making all Native Americans born in the US citizens.",
              "Chose not to run in 1928.",
          ])
president(31, "herbert-hoover", "Herbert Hoover", "herbert-hoover", [], 1929, 1933,
          "Republican", "Charles Curtis", "Iowa", "1874-08-10", "1964-10-20", [
              "A mining engineer who ran famine relief in Europe during and after World War I.",
              "The Wall Street Crash of October 1929, seven months into his term, began the Great Depression.",
          ], "Lost the 1932 election to Franklin D. Roosevelt.")
president(32, "franklin-d-roosevelt", "Franklin D. Roosevelt", "franklin-d-roosevelt", ["FDR"], 1933, 1945,
          "Democratic", "John Nance Garner, then Henry A. Wallace, then Harry S. Truman", "New York", "1882-01-30", "1945-04-12", [
              "The only president elected more than twice: in 1932, 1936, 1940 and 1944.",
              "Fought the Great Depression with the New Deal, including Social Security (1935).",
              "Led the country in World War II, after Japan attacked Pearl Harbor in December 1941.",
              "An illness in 1921, diagnosed as polio, left him unable to walk unaided.",
          ], "Died of a stroke on 12 April 1945, weeks before Germany surrendered.")
president(33, "harry-s-truman", "Harry S. Truman", "harry-s-truman", [], 1945, 1953,
          "Democratic", "None, then Alben W. Barkley", "Missouri", "1884-05-08", "1972-12-26", [
              "Took over on Roosevelt's death, and ordered atomic bombs dropped on Hiroshima and Nagasaki (August 1945). Japan surrendered days later.",
              "Launched the Marshall Plan to rebuild Western Europe, and helped found NATO (1949).",
              "Ordered an end to segregation in the armed forces (1948), and sent US troops into the Korean War (1950).",
          ])
president(34, "dwight-d-eisenhower", "Dwight D. Eisenhower", "dwight-d-eisenhower", ["Ike"], 1953, 1961,
          "Republican", "Richard Nixon", "Texas", "1890-10-14", "1969-03-28", [
              "Supreme Allied Commander in Europe in World War II, who led the D-Day landings.",
              "Agreed the armistice that stopped the fighting in Korea (1953).",
              "Sent troops to Little Rock, Arkansas, so that Black students could attend a desegregated school (1957).",
              "Began the Interstate Highway System (1956) and set up NASA (1958). Alaska and Hawaii became states in 1959.",
          ])
president(35, "john-f-kennedy", "John F. Kennedy", "john-f-kennedy", ["JFK"], 1961, 1963,
          "Democratic", "Lyndon B. Johnson", "Massachusetts", "1917-05-29", "1963-11-22", [
              "At 43, the youngest person elected president, and the first Catholic.",
              "Faced the failed Bay of Pigs invasion of Cuba (1961), and the Cuban Missile Crisis (1962), when the US and the Soviet Union came close to nuclear war.",
              "Set the goal of landing astronauts on the Moon by the end of the 1960s.",
          ], "Shot dead in Dallas on 22 November 1963. Lee Harvey Oswald was arrested for it, and was himself shot dead two days later.")
president(36, "lyndon-b-johnson", "Lyndon B. Johnson", "lyndon-b-johnson", ["LBJ"], 1963, 1969,
          "Democratic", "None, then Hubert H. Humphrey", "Texas", "1908-08-27", "1973-01-22", [
              "Sworn in aboard Air Force One after Kennedy's death.",
              "Signed the Civil Rights Act (1964) and the Voting Rights Act (1965).",
              "His Great Society programmes created Medicare and Medicaid (1965).",
              "Greatly increased the number of US troops fighting in the Vietnam War.",
              "Chose not to run in 1968.",
          ])
president(37, "richard-nixon", "Richard Nixon", "richard-nixon", [], 1969, 1974,
          "Republican", "Spiro Agnew (resigned 1973), then Gerald Ford", "California", "1913-01-09", "1994-04-22", [
              "Astronauts first landed on the Moon in July 1969, six months into his term.",
              "Visited China (1972), and signed the SALT I arms limits with the Soviet Union (1972).",
              "Set up the Environmental Protection Agency (1970), and withdrew US troops from Vietnam (1973).",
          ], "Resigned on 9 August 1974 over the Watergate scandal, when he was likely to be impeached and removed: the only president to resign.")
president(38, "gerald-ford", "Gerald Ford", "gerald-ford", [], 1974, 1977,
          "Republican", "None, then Nelson Rockefeller", "Nebraska", "1913-07-14", "2006-12-26", [
              "The only president who was never elected president or vice president. Nixon chose him as vice president when Agnew resigned, under the 25th Amendment.",
              "Pardoned Nixon a month after taking over (1974).",
              "South Vietnam fell in 1975. He survived two attempts on his life that year.",
          ], "Lost the 1976 election to Jimmy Carter.")
president(39, "jimmy-carter", "Jimmy Carter", "jimmy-carter", [], 1977, 1981,
          "Democratic", "Walter Mondale", "Georgia", "1924-10-01", "2024-12-29", [
              "Brought Egypt and Israel to peace at Camp David (1978), and signed treaties to hand the Panama Canal to Panama.",
              "Faced high inflation, fuel shortages and the Iran hostage crisis (1979–1981), in which 52 Americans were held for 444 days.",
              "Won the Nobel Peace Prize in 2002, and lived to 100, longer than any other president.",
          ], "Lost the 1980 election to Ronald Reagan.")
president(40, "ronald-reagan", "Ronald Reagan", "ronald-reagan", [], 1981, 1989,
          "Republican", "George H. W. Bush", "Illinois", "1911-02-06", "2004-06-05", [
              "A former film actor and Governor of California.",
              "Survived being shot in an attempt on his life in March 1981.",
              "Cut income taxes and increased military spending.",
              "Signed the INF Treaty (1987) with the Soviet leader Mikhail Gorbachev, scrapping a whole class of nuclear missiles.",
              "His government was shaken by the Iran–Contra affair (1986), over secret arms sales to Iran.",
          ])
president(41, "george-h-w-bush", "George H. W. Bush", "george-h-w-bush", ["George Bush senior"], 1989, 1993,
          "Republican", "Dan Quayle", "Massachusetts", "1924-06-12", "2018-11-30", [
              "The Berlin Wall fell (1989), Germany reunited (1990) and the Soviet Union broke up (1991) while he was president.",
              "Led the coalition that drove Iraq out of Kuwait in the Gulf War (1991).",
              "Signed the Americans with Disabilities Act (1990).",
              "Father of George W. Bush, the 43rd president.",
          ], "Lost the 1992 election to Bill Clinton.")
president(42, "bill-clinton", "Bill Clinton", "bill-clinton", [], 1993, 2001,
          "Democratic", "Al Gore", "Arkansas", "1946-08-19", None, [
              "Signed the North American Free Trade Agreement (NAFTA) with Canada and Mexico, which came into force in 1994.",
              "The federal budget was in surplus from 1998 to 2001, for the first time since 1969.",
              "Impeached by the House (1998) over his testimony about a relationship with a White House intern. The Senate acquitted him (1999).",
          ])
president(43, "george-w-bush", "George W. Bush", "george-w-bush", ["George Bush junior"], 2001, 2009,
          "Republican", "Dick Cheney", "Connecticut", "1946-07-06", None, [
              "Won the 2000 election after a disputed recount in Florida, which the Supreme Court ended in Bush v. Gore.",
              "After the attacks of 11 September 2001, began wars in Afghanistan (2001) and Iraq (2003), and set up the Department of Homeland Security.",
              "The 2008 financial crisis struck in his last months.",
              "Son of George H. W. Bush, the 41st president.",
          ])
president(44, "barack-obama", "Barack Obama", "barack-obama", [], 2009, 2017,
          "Democratic", "Joe Biden", "Hawaii", "1961-08-04", None, [
              "The first African American president.",
              "Took office during the Great Recession, and signed the Affordable Care Act (2010), which extended health insurance.",
              "Ordered the raid that killed Osama bin Laden (2011).",
              "Won the Nobel Peace Prize (2009).",
          ])
president(45, "donald-trump-45", "Donald Trump (first term)", "donald-trump", ["45th president"], 2017, 2021,
          "Republican", "Mike Pence", "New York", "1946-06-14", None, [
              "A businessman and television personality, the first president who had never held government or military office.",
              "Signed the Tax Cuts and Jobs Act (2017).",
              "The COVID-19 pandemic struck in his last year.",
              "Impeached twice by the House (2019 and 2021), and acquitted both times by the Senate.",
          ], "Lost the 2020 election to Joe Biden.")
president(46, "joe-biden", "Joe Biden", "joe-biden", [], 2021, 2025,
          "Democratic", "Kamala Harris", "Pennsylvania", "1942-11-20", None, [
              "Vice president under Obama, and a senator for 36 years before that.",
              "Took office during the COVID-19 pandemic, and signed the Infrastructure Investment and Jobs Act (2021).",
              "Withdrew the last US troops from Afghanistan (2021).",
          ], "Withdrew from the 2024 race in July 2024. Vice President Kamala Harris ran instead.")
president(47, "donald-trump-47", "Donald Trump (second term)", "donald-trump", ["47th president"], 2025, None,
          "Republican", "JD Vance", "New York", "1946-06-14", None, [
              "Won the 2024 election, and became the second president, after Grover Cleveland, to serve two terms that weren't one after the other. That's why there have been 47 presidencies but 45 presidents.",
          ])

# Ages at inauguration, worked out, not typed in. Checked by verify.py.
TOOK_OFFICE = {1: "1789-04-30", 26: "1901-09-14", 35: "1961-01-20", 46: "2021-01-20", 47: "2025-01-20"}


def age_on(born, day):
    b, d = datetime.date.fromisoformat(born), datetime.date.fromisoformat(day)
    return d.year - b.year - ((d.month, d.day) < (b.month, b.day))


assert age_on(P[25]["born"], TOOK_OFFICE[26]) == 42
assert age_on(P[34]["born"], TOOK_OFFICE[35]) == 43
assert age_on(P[45]["born"], TOOK_OFFICE[46]) == 78
assert age_on(P[46]["born"], TOOK_OFFICE[47]) == 78
P[45]["facts"].insert(0, "At 78, the oldest person to take office until then.")
P[46]["facts"].append(f"At 78, the oldest person to take office. His term began on 20 January 2025. The sheet is up to date as of {AS_OF}.")


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def years(p):
    if p["end"] is None:
        return f"{p['start']}–"
    return str(p["start"]) if p["start"] == p["end"] else f"{p['start']}–{p['end']}"


def lived(p):
    b = p["born"][:4]
    return f"Lived {b}–{p['died'][:4]}." if p["died"] else f"Born {b}."


def presidency(p):
    detail = [{"text": t} for t in p["facts"]]
    if p["ended"]:
        detail.append({"text": p["ended"]})
    detail.append({"text": lived(p)})
    alt = [f"{ordinal(p['n'])} president"] if f"{ordinal(p['n'])} president" not in p["alt"] else []
    alt += p["alt"]
    return {
        "id": p["id"],
        "label": p["label"],
        "alt": alt,
        "answer": [
            {"image": f"portrait-{p['person']}"},
            {"text": f"{ordinal(p['n'])} president, {years(p)}"},
            {"text": p["party"]},
            {"text": f"Vice president: {p['vp']}"},
            {"text": f"Born in {p['born_in']}"},
        ],
        "detail": detail,
    }


def entry(eid, label, alt, answer, detail):
    def parts(items):
        return [{"steps": i} if isinstance(i, list) else {"text": i} for i in items]
    e = {"id": eid, "label": label}
    if alt:
        e["alt"] = alt
    e["answer"] = parts(answer)
    e["detail"] = parts(detail)
    return e


ODDITIES = [
    entry("why-47", "Why 47 presidencies but 45 presidents", ["Non-consecutive terms", "Counting presidents"], [
        "Grover Cleveland and Donald Trump each served two terms that weren't one after the other",
    ], [
        "Each is counted twice: Cleveland as the 22nd and 24th president, Trump as the 45th and 47th.",
        "A president who serves two terms in a row, such as Obama, is counted once.",
    ]),
    entry("washington-no-party", "Why Washington has no party", ["Washington's party"], [
        "Parties didn't exist when he was first elected, and he never joined one",
    ], [
        "The first two parties grew out of arguments within his own government: the Federalists, round Alexander Hamilton, and the Democratic-Republicans, round Thomas Jefferson and James Madison.",
        "He leaned towards the Federalists, but warned against the \"spirit of party\" in his Farewell Address (1796).",
    ]),
    entry("lost-parties", "Parties that no longer exist", ["Federalist", "Democratic-Republican", "Whig"], [
        "Federalist, Democratic-Republican and Whig",
    ], [
        "Federalist (1790s to about 1816): for a strong national government and close ties with Britain. One president, John Adams.",
        "Democratic-Republican (1790s to the 1820s): for states' rights and farmers. It split in the 1820s, and Andrew Jackson's wing became today's Democratic Party.",
        "Whig (1830s to the 1850s): formed against Jackson, and split over slavery. Four presidents: Harrison, Tyler, Taylor and Fillmore.",
        "Today's two parties: the Democratic Party, which dates from the late 1820s, and the Republican Party, founded in 1854 to oppose the spread of slavery.",
    ]),
    entry("national-union", "The National Union ticket of 1864", ["Lincoln and Andrew Johnson", "Union Party"], [
        "In 1864 Lincoln ran for re-election as the National Union candidate, with Andrew Johnson",
    ], [
        "The Republicans took the name for the wartime election, to draw in Democrats who backed the war. Johnson, a Democrat from Tennessee, was the only senator from a seceded state who stayed loyal to the Union.",
        "So Johnson is usually listed as National Union, not Republican or Democratic. He never joined the Republicans, and clashed with them as president.",
    ]),
    entry("died-in-office", "Presidents who died in office", ["Assassinated presidents"], [
        "Eight: four from illness and four assassinated",
    ], [
        ["Illness: William Henry Harrison (1841), Zachary Taylor (1850), Warren G. Harding (1923), Franklin D. Roosevelt (1945)",
         "Assassinated: Abraham Lincoln (1865), James A. Garfield (1881), William McKinley (1901), John F. Kennedy (1963)"],
        "Each time, the vice president took over. Richard Nixon is the only president to have resigned.",
    ]),
    entry("vice-presidents-took-over", "Vice presidents who took over", ["Succession by death or resignation"], [
        "Nine took over during a term: eight on a death and one on a resignation",
    ], [
        ["John Tyler (1841)", "Millard Fillmore (1850)", "Andrew Johnson (1865)", "Chester A. Arthur (1881)",
         "Theodore Roosevelt (1901)", "Calvin Coolidge (1923)", "Harry S. Truman (1945)", "Lyndon B. Johnson (1963)",
         "Gerald Ford (1974, on Nixon's resignation)"],
        "Theodore Roosevelt, Coolidge, Truman and Lyndon B. Johnson were then elected to a term of their own.",
    ]),
    entry("families", "Presidents in the same family", ["Father and son presidents", "Related presidents"], [
        "Two fathers and sons, a grandfather and grandson, and two cousins",
    ], [
        ["John Adams (2nd) and his son John Quincy Adams (6th)",
         "William Henry Harrison (9th) and his grandson Benjamin Harrison (23rd)",
         "Theodore Roosevelt (26th) and Franklin D. Roosevelt (32nd), distant cousins. FDR's wife, Eleanor, was Theodore's niece.",
         "George H. W. Bush (41st) and his son George W. Bush (43rd)"],
    ]),
    entry("impeachments", "Impeachments", ["Impeached presidents"], [
        "Three presidents have been impeached, Trump twice. None was removed",
    ], [
        "The House of Representatives impeaches, by a simple majority. The Senate then holds a trial, and needs two-thirds to remove the president.",
        ["Andrew Johnson (1868): acquitted by one vote",
         "Bill Clinton (1998): acquitted in 1999",
         "Donald Trump (2019 and 2021): acquitted both times"],
        "Richard Nixon resigned in 1974 before the full House voted on impeachment.",
    ]),
]

HOW_IT_WORKS = [
    entry("electoral-college", "How a president is elected", ["Electoral College", "Electoral votes"], [
        "By the Electoral College: 538 electors, so 270 votes are needed to win",
    ], [
        "Each state has as many electors as it has members of Congress: its seats in the House of Representatives, plus its two senators. Washington, DC, has 3 more, under the 23rd Amendment (1961).",
        "In every state except Maine and Nebraska, whoever wins the most votes takes all its electors. Those two give some electors to the winner in each congressional district.",
        "If no one has a majority, the House of Representatives chooses, with one vote per state delegation. That last happened in 1824.",
        "So a candidate can win with fewer votes nationwide. That has happened five times: in 1824, 1876, 1888, 2000 and 2016.",
    ]),
    entry("election-and-inauguration", "When elections and inaugurations happen", ["Election Day", "Inauguration Day"], [
        "Elected in November every four years, and sworn in on 20 January",
    ], [
        "Election Day is the Tuesday after the first Monday in November, in years divisible by four, such as 2024 and 2028.",
        "The new term begins at noon on 20 January, under the 20th Amendment. Until 1937, terms began on 4 March, so the gap after the election was much longer.",
    ]),
    entry("who-can-be-president", "Who can be president", ["Qualifications"], [
        "A natural-born citizen, at least 35 years old, who has lived in the US for 14 years",
    ], [
        "These are set by the Constitution (Article II).",
        "The youngest to take office was Theodore Roosevelt, at 42. The youngest elected was John F. Kennedy, at 43.",
    ]),
    entry("two-term-limit", "The two-term limit", ["22nd Amendment", "Term limits"], [
        "No one can be elected president more than twice (22nd Amendment, 1951)",
    ], [
        "Someone who has served more than two years of another president's term can be elected only once, so the most anyone can serve is about ten years.",
        "Washington set the custom of serving only two terms. Franklin D. Roosevelt broke it, winning four elections, and the amendment followed.",
    ]),
    entry("succession", "The order of succession", ["Line of succession", "Who takes over"], [
        "Vice president, then Speaker of the House, then the Senate's president pro tempore",
    ], [
        "Then the members of the Cabinet, in the order their departments were created:",
        ["Secretary of State", "Secretary of the Treasury", "Secretary of Defense", "Attorney General",
         "Secretary of the Interior", "Secretary of Agriculture", "Secretary of Commerce", "Secretary of Labor",
         "Secretary of Health and Human Services", "Secretary of Housing and Urban Development",
         "Secretary of Transportation", "Secretary of Energy"],
        "Then the Secretaries of Education, Veterans Affairs and Homeland Security. Anyone not eligible to be president is skipped.",
        "This order is set by the Presidential Succession Act of 1947. Only vice presidents have ever taken over.",
    ]),
    entry("25th-amendment", "The 25th Amendment", ["Presidential disability", "Vice president vacancy"], [
        "Says who takes over, how an empty vice presidency is filled, and what happens if the president can't do the job",
    ], [
        "Ratified in 1967, after Kennedy's assassination. It makes clear that the vice president becomes president, not just acting president.",
        "If the vice presidency is empty, the president picks a new one, who must be approved by both houses of Congress. That's how Gerald Ford and then Nelson Rockefeller became vice president.",
        "A president can hand power to the vice president for a while, for instance under anaesthetic, and the vice president and Cabinet can do the same if the president is unable to.",
    ]),
]


def portrait(person, name):
    svg = open(os.path.join(TRACED_DIR, f"{person}.svg")).read().strip()
    return {"id": f"portrait-{person}", "svg": svg, "description": f"Portrait of {name}",
            "size": IMAGE_SIZE, "position": IMAGE_POSITION}


def build():
    sections = []
    starts = [s for _, _, s in ERAS] + [10 ** 6]
    for i, (sid, title, start) in enumerate(ERAS):
        entries = [presidency(p) for p in P if start <= p["n"] < starts[i + 1]]
        sections.append({"id": sid, "title": title, "entries": entries})
    sections.append({"id": "oddities", "title": "Counting, parties and other oddities", "entries": ODDITIES})
    sections.append({"id": "how-it-works", "title": "Elections, terms and succession", "entries": HOW_IT_WORKS})

    images, seen = [], set()
    for p in P:
        if p["person"] not in seen:
            seen.add(p["person"])
            name = re.sub(r" \((first|second) term\)", "", p["label"])
            images.append(portrait(p["person"], name))

    sheet = {
        "schemaVersion": 1,
        "title": "US Presidents",
        "description": "Every president from Washington to Trump, by era, each with a portrait, number, years, party, vice presidents, state of birth and a few facts, then the oddities of counting them, and how presidents are elected, limited to two terms and succeeded.",
        "tags": ["history", "politics", "america", "usa", "white house", "government"],
        "images": images,
        "sections": sections,
    }
    return sheet


# What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
PREVIEW = [
    "george-washington", "thomas-jefferson", "andrew-jackson", "james-k-polk", "abraham-lincoln",
    "ulysses-s-grant", "grover-cleveland-22", "theodore-roosevelt", "franklin-d-roosevelt", "john-f-kennedy",
    "richard-nixon", "george-w-bush", "barack-obama", "died-in-office", "electoral-college",
]


def about():
    credits = json.load(open(os.path.join(HERE, "portraits.json")))
    return {
        "group": "History",
        "licence": "CC-BY-4.0",
        "credits": [
            {"text": f"Portrait of {c['name']}, traced from {c['what']}: {c['licence']}", "url": c["url"]}
            for c in credits
        ],
        "preview": PREVIEW,
    }


if __name__ == "__main__":
    os.makedirs(SHEET_DIR, exist_ok=True)
    for name, data in [("sheet.json", build()), ("about.json", about())]:
        with open(os.path.join(SHEET_DIR, name), "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("wrote", os.path.normpath(os.path.join(SHEET_DIR, name)))
