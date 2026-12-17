# Callbacks: page_packet_21

Сторінка: `pages/page_packet_21.py`, маршрут `/portfolio/page-packet_21`.

## update_area
```python
def get_area_df(area_list):
    # Aggregate metrics per residence area for the given list of areas
    return (
        base_lf.filter(  # LazyFrame loaded at the start of the script
            pl.col("residence_area").is_in(area_list)
        )
        .group_by("residence_area")
        .agg(
            pl.col("edrpou").n_unique().alias("edrpou_count"),
            pl.col("patient_id").n_unique().alias("patient_count"),
            pl.col("event_id").count().alias("event_count"),
        )
        .sort("residence_area")
        .collect()
    )

@callback(
    Output("value_dropdown", "children"),
    Output("tabl-area", "rowData"),
    Output("tabl-area", "selectedRows"),
    Input("areas", "value"),
)
def update_area(selected_areas):
    """Rebuild the table data and the default selection for the chosen areas.

    Args:
        selected_areas: Values of the areas dropdown; empty means all areas.

    Returns:
        Tuple of (areas text, table rows, default selected row).
    """
    area_list = selected_areas or area
    df = get_area_df(area_list)

    return (
        ", ".join(name.title() for name in area_list),
        df.to_dicts(),  # Data for building the table
        df.sort("patient_count", descending=True)
        .head(1)
        .to_dicts(),  # default selection
    )
```

**Призначення:** оновлює таблицю областей і вибирає в ній рядок за замовчуванням, коли користувач змінює список областей у випадаючому меню.

| Поле | Значення |
|------|----------|
| Функція | `update_area` |
| Input | `areas.value` |
| State | немає |
| Output 1 | `value_dropdown.children` |
| Output 2 | `tabl-area.rowData` |
| Output 3 | `tabl-area.selectedRows` |
| Допоміжні функції | `get_area_df()` |
| Запуск при завантаженні | так (`prevent_initial_call` не задано) |

**Що отримує на вході:** список назв областей із мультивибору `areas`. Початково в ньому вибрані всі області.

**Що повертає:** кортеж із трьох значень у порядку Output:

1. Текст з назвами вибраних областей через кому (для `value_dropdown`).
2. Список словників з агрегованими даними по областях (для `rowData` таблиці).
3. Список із одним словником, рядок області з найбільшою кількістю пацієнтів (для `selectedRows`).

**Логіка:**

1. Якщо `selected_areas` порожній (`None` або `[]`), береться повний список `area`, тобто всі області.
2. Функція `get_area_df(area_list)` фільтрує `base_lf` за областями, групує за `residence_area` і рахує для кожної області:
    - `edrpou_count`: кількість унікальних медичних закладів;
    - `patient_count`: кількість унікальних пацієнтів;
    - `event_count`: кількість взаємодій (подій).
3. Назви областей з'єднуються через `", "` і приводяться до формату `.title()`. Це текст під випадаючим списком.
4. Датафрейм перетворюється на `list[dict]` через `df.to_dicts()`. Це дані для таблиці.
5. Датафрейм сортується за `patient_count` за спаданням, береться перший рядок (`head(1)`). Він стає виділеним рядком у таблиці.

**Граничні випадки:**

- Користувач очистив список (`clearable=True`): `update_area` показує всі області, а не порожню таблицю.
- Якщо датафрейм порожній, `head(1)` повертає `[]`, тобто виділення зникає. На практиці це неможливо, бо `area` не порожній.

**Важливо:** `tabl-area.selectedRows` змінюється ще одним callback. Це `sync_table_selection_from_chart`, який використовує `allow_duplicate=True` і спрацьовує при кліку по бульбашці на графіку.

**Хто залежить від результату:** `update_chart`, `update_sub_chart` та `detail_region` реагують на зміну `selectedRows`. Тому після вибору областей усі три графіки перемальовуються автоматично.
