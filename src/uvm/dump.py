"""Дамп памяти данных УВМ в формате XML."""

import xml.etree.ElementTree as element_tree

from uvm.errors import VmError

RANGE_SEPARATOR = ":"


def parse_range(text, memory_size):
    """Разбирает диапазон ``START:END`` (END не включается)."""
    try:
        start_text, end_text = text.split(RANGE_SEPARATOR)
        start, end = int(start_text, 0), int(end_text, 0)
    except ValueError as err:
        raise VmError(
            f"диапазон '{text}' должен иметь вид START:END"
        ) from err
    if not 0 <= start < end <= memory_size:
        raise VmError(
            f"диапазон {start}:{end} вне памяти 0:{memory_size}"
        )
    return range(start, end)


def build_dump(data, addresses):
    """Строит XML-дерево ``<memory>`` с ячейками из ``addresses``.

    Значение ячейки записано в тексте элемента в десятичном виде
    и продублировано в атрибуте ``hex``.
    """
    root = element_tree.Element(
        "memory", start=str(addresses.start), end=str(addresses.stop),
    )
    for address in addresses:
        value = data[address]
        cell = element_tree.SubElement(
            root, "cell", address=str(address), hex=f"0x{value:08X}",
        )
        cell.text = str(value)
    element_tree.indent(root)
    return element_tree.ElementTree(root)


def write_dump(data, addresses, path):
    """Сохраняет дамп ячеек ``addresses`` памяти ``data`` в ``path``."""
    tree = build_dump(data, addresses)
    tree.write(path, encoding="utf-8", xml_declaration=True)
