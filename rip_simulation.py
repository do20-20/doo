# ==========================================================
#  RIP (Router Information Protocol) - simple simulation
#  Same network as the lecture: routers A, B, C, D, E
# ==========================================================

INF = 99          # we use 99 to mean infinity (faulty link)

# link number : (router, router)
links = {
    1: ("A", "B"),
    2: ("B", "C"),
    3: ("A", "D"),
    4: ("B", "E"),
    5: ("C", "E"),
    6: ("D", "E"),
}

routers = ["A", "B", "C", "D", "E"]
faulty_links = []

# Routing table of each router:
# tables["A"]["D"] = [link, cost]  -> to reach D, A uses this link with this cost
tables = {}
for r in routers:
    tables[r] = {r: ["local", 0]}


def neighbours(router):
    """Return a list of (neighbour, link) through non-faulty links."""
    result = []
    for link in links:
        if link in faulty_links:
            continue
        x, y = links[link]
        if x == router:
            result.append((y, link))
        elif y == router:
            result.append((x, link))
    return result


def receive(router, neighbour_table, link):
    """Update the router's table using a copy of a neighbour's table."""
    for dest in neighbour_table:
        new_cost = neighbour_table[dest][1] + 1
        if new_cost > INF:
            new_cost = INF

        if dest not in tables[router]:
            # new destination -> add it
            tables[router][dest] = [link, new_cost]
        elif tables[router][dest][0] == link:
            # my route already passes through this neighbour -> accept its news
            tables[router][dest] = [link, new_cost]
        elif new_cost < tables[router][dest][1]:
            # shorter path found -> update my table
            tables[router][dest] = [link, new_cost]


def rip_update():
    """Every 30 seconds: each router sends a copy of its table to its neighbours."""
    copies = {}
    for r in routers:
        copies[r] = {}
        for dest in tables[r]:
            copies[r][dest] = list(tables[r][dest])

    for r in routers:
        for neighbour, link in neighbours(r):
            receive(r, copies[neighbour], link)


def link_down(link):
    """A link fails: every route that uses it gets cost infinity."""
    faulty_links.append(link)
    for r in routers:
        for dest in tables[r]:
            if tables[r][dest][0] == link:
                tables[r][dest][1] = INF


def print_table(router):
    print("Routings from " + router)
    print("To\tLink\tCost")
    for dest in routers:
        if dest in tables[router]:
            link, cost = tables[router][dest]
            if cost == INF:
                cost = "inf"
            print(dest + "\t" + str(link) + "\t" + str(cost))
    print()


# ---------------- 1) Build the routing tables ----------------
for i in range(3):
    rip_update()

print("========== Routing tables (all links working) ==========")
for r in routers:
    print_table(r)

# ---------------- 2) Link 3 (A - D) is down ----------------
link_down(3)
print("========== Link 3 is down: routes through it = inf ==========")
print_table("A")
print_table("D")

# ---------------- 3) RIP updates find new paths ----------------
for i in range(1, 3):
    rip_update()
    print("---------- After update", i, "(30 seconds) ----------")
    print_table("A")
    print_table("B")
    print_table("D")
