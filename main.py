import argparse
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Drill:
    name: str
    minutes: int
    experience: int


@dataclass(frozen=True)
class Plan:
    experience: int
    indices: tuple[int, ...]


def minutes(text: str) -> int:
    try:
        value = int(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError("нужно целое число минут") from error
    if not 1 <= value <= 1440:
        raise argparse.ArgumentTypeError("допустимо от 1 до 1440 минут")
    return value


def drill(text: str) -> Drill:
    match = re.fullmatch(r"([^=]+)=([0-9]{1,4}),([0-9]{1,7})", text)
    if not match:
        raise argparse.ArgumentTypeError("формат упражнения — название=минуты,опыт")
    name, duration, points = match.groups()
    if not name.strip() or not 1 <= int(points) <= 1_000_000:
        raise argparse.ArgumentTypeError("нужны название и от 1 до 1000000 очков опыта")
    return Drill(name.strip(), minutes(duration), int(points))


def choose(drills: list[Drill], budget: int) -> tuple[int, Plan]:
    plans: dict[int, Plan] = {0: Plan(0, ())}
    for index, item in enumerate(drills):
        for used, partial in list(plans.items()):
            total = used + item.minutes
            if total > budget:
                continue
            points = partial.experience + item.experience
            current = plans.get(total)
            if current is None or points > current.experience:
                plans[total] = Plan(points, (*partial.indices, index))

    time = max(plans, key=lambda used: (plans[used].experience, -used))
    return time, plans[time]


def main() -> int:
    parser = argparse.ArgumentParser(description="Наруто — расчёт тренировочного дня.")
    parser.add_argument("minutes", type=minutes, help="доступное время")
    parser.add_argument("--drill", required=True, action="append", type=drill, metavar="ИМЯ=МИНУТЫ,ОПЫТ")
    args = parser.parse_args()

    drills = args.drill
    if len(drills) > 100 or len({item.name.casefold() for item in drills}) != len(drills):
        parser.error("допустимо до 100 упражнений с уникальными названиями")

    used, plan = choose(drills, args.minutes)
    if not plan.indices:
        print("Ни одно упражнение не помещается в доступное время.")
    for index in plan.indices:
        item = drills[index]
        print(f"{item.name} — {item.minutes} мин., {item.experience} опыта.")
    print(f"Опыт — {plan.experience}. Время — {used} из {args.minutes} мин.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
