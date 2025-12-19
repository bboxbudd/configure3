import sys
import argparse
from dataclasses import dataclass, asdict
from typing import List, Any, Dict
import yaml


@dataclass
class UVMInstruction:
    """Внутреннее представление одной команды УВМ."""
    opcode: str
    a: int
    b: int
    c: int
    d: int


def parse_yaml_program(yaml_obj: Any) -> List[UVMInstruction]:
    """
    Ожидаемый человеко-читаемый формат (пример):

    program:
      - opcode: LOAD
        a: 161
        b: 0
        c: 0
        d: 0
      - opcode: STORE
        a: 187
        b: 1
        c: 0
        d: 0
    """
    if not isinstance(yaml_obj, dict) or "program" not in yaml_obj:
        raise ValueError("Ожидается корневой объект с ключом 'program'")

    prog = yaml_obj["program"]
    if not isinstance(prog, list):
        raise ValueError("Поле 'program' должно быть списком команд")

    instructions: List[UVMInstruction] = []
    for idx, item in enumerate(prog):
        if not isinstance(item, dict):
            raise ValueError(f"Команда #{idx} должна быть объектом YAML")
        try:
            opcode = str(item["opcode"])
            a = int(item.get("a", 0))
            b = int(item.get("b", 0))
            c = int(item.get("c", 0))
            d = int(item.get("d", 0))
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError(f"Некорректное описание команды #{idx}: {exc}") from exc
        instructions.append(UVMInstruction(opcode=opcode, a=a, b=b, c=c, d=d))
    return instructions


def to_intermediate_representation(instructions: List[UVMInstruction]) -> Dict[str, Any]:
    """
    Промежуточное представление – список словарей с декодированными полями.
    На последующих этапах сюда можно добавить вычисление битовых полей.
    """
    return {
        "ir": [asdict(instr) for instr in instructions],
    }


def test_mode_output(ir: Dict[str, Any]) -> None:
    """
    Тестовый режим: печатаем человеко-читаемое внутреннее представление
    (пока просто YAML c полями инструкций).
    """
    print("# Внутреннее представление программы УВМ")
    print(yaml.safe_dump(ir, allow_unicode=True, sort_keys=False))


def save_binary_stub(ir: Dict[str, Any], path: str) -> None:
    """
    Для этапа 1 методичка требует только перевод в промежуточное представление.
    Здесь сохраняем IR в бинарный файл как YAML‑строку в байтах,
    чтобы иметь детерминированный результат.
    """
    data = yaml.safe_dump(ir, allow_unicode=True, sort_keys=False).encode("utf-8")
    with open(path, "wb") as f:
        f.write(data)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="uvm-asm",
        description="Ассемблер для учебной виртуальной машины (этап 1: YAML -> промежуточное представление)",
    )
    parser.add_argument("source", help="Путь к исходному YAML‑файлу с текстом программы")
    parser.add_argument(
        "output",
        help="Путь к бинарному файлу‑результату (для этапа 1 – сериализованное промежуточное представление)",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Режим тестирования: вывод внутреннего представления на экран",
    )

    args = parser.parse_args(argv)

    with open(args.source, "r", encoding="utf-8") as f:
        yaml_obj = yaml.safe_load(f)

    instructions = parse_yaml_program(yaml_obj)
    ir = to_intermediate_representation(instructions)

    if args.test:
        test_mode_output(ir)

    save_binary_stub(ir, args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())


