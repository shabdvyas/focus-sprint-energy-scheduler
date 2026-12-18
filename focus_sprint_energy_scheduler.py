"""Focus Sprint Energy Scheduler - stdlib only."""
from dataclasses import dataclass

# Typical energy by hour (0-10), adjustable per person.
DEFAULT_ENERGY = {6: 5, 7: 7, 8: 8, 9: 9, 10: 10, 11: 9, 12: 6, 13: 5,
                  14: 6, 15: 7, 16: 8, 17: 7, 18: 6, 19: 7, 20: 8, 21: 6, 22: 4}

@dataclass
class Task:
    name: str
    difficulty: int      # 1-10
    minutes: int

@dataclass
class Block:
    start_hour: int
    task: str
    minutes: int
    energy: int
    match_score: int

def schedule(tasks, energy=DEFAULT_ENERGY, start=8, end=21):
    """Greedy: hardest task into highest-energy free slot."""
    slots = sorted(range(start, end), key=lambda h: -energy.get(h, 5))
    used = {}
    blocks = []
    for task in sorted(tasks, key=lambda t: -t.difficulty):
        needed_slots = max(1, round(task.minutes / 60))
        chosen = [h for h in slots if h not in used][:needed_slots]
        for h in chosen:
            used[h] = task.name
            match = 10 - abs(energy.get(h, 5) - task.difficulty)
            blocks.append(Block(h, task.name, min(60, task.minutes), energy.get(h, 5), match))
    return sorted(blocks, key=lambda b: b.start_hour)

def with_breaks(blocks, sprint_min=50, break_min=10):
    plan = []
    for b in blocks:
        plan.append(f"{b.start_hour:02d}:00 focus {sprint_min}m - {b.task} (energy {b.energy}/10)")
        plan.append(f"      break {break_min}m - walk, water, no phone")
    return plan

def focus_score(blocks):
    if not blocks:
        return 0
    return round(sum(b.match_score for b in blocks) / len(blocks) * 10, 1)

def peak_hours(energy=DEFAULT_ENERGY, top=3):
    return sorted(energy, key=lambda h: -energy[h])[:top]

def demo():
    tasks = [Task("Maths problem set", 9, 120), Task("Write application essay", 10, 60),
             Task("Code Python project", 8, 120), Task("Reply emails", 3, 60),
             Task("Revise history notes", 6, 60), Task("Organise files", 2, 60)]
    blocks = schedule(tasks)
    print("Peak energy hours:", [f"{h}:00" for h in peak_hours()])
    print("\nSchedule:")
    for line in with_breaks(blocks):
        print(" ", line)
    print(f"\nFocus match score: {focus_score(blocks)}/100")
    hard = [b for b in blocks if b.energy >= 8]
    print(f"Deep-work blocks in peak energy: {len(hard)} of {len(blocks)}")


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()
