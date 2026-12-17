from prompt_eval import load_prompt

ticket = "I was charged twice"

p1 = load_prompt("classifier", "v1", ticket=ticket)
p2 = load_prompt("classifier", "v2", ticket=ticket)

print("V1 loaded:", len(p1) > 0)
print("V2 loaded:", len(p2) > 0)
print("V1 ticket replaced:", ticket in p1)
print("V2 ticket replaced:", ticket in p2)
print(
    "V2 JSON example preserved:",
    '{"category": "Billing"}' in p2
)
