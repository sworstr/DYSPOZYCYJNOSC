import calendar
import streamlit as st

st.set_page_config(page_title="Dyspozycyjność", layout="wide")

# -----------------------------
# Stałe
# -----------------------------
DNI_TYGODNIA_SKROCONE = ["PON", "WT", "ŚR", "CZW", "PT", "SOB", "NIEDZ"]
MIESIACE = [
    "Styczeń", "Luty", "Marzec", "Kwiecień", "Maj", "Czerwiec",
    "Lipiec", "Sierpień", "Wrzesień", "Październik", "Listopad", "Grudzień"
]

KODY_ZMIAN = {
    "00": {"label": "Brak zmian", "color": "⚪"},
    "10": {"label": "1. zmiana", "color": "🟢"},
    "01": {"label": "2. zmiana", "color": "🔵"},
    "11": {"label": "Cały dzień", "color": "🔴"},
}


# -----------------------------
# Pomocnicze
# -----------------------------
def init_session_state():
    if "generated" not in st.session_state:
        st.session_state.generated = False
    if "year" not in st.session_state:
        st.session_state.year = 2026
    if "month" not in st.session_state:
        st.session_state.month = 1
    if "name" not in st.session_state:
        st.session_state.name = ""
    if "surname" not in st.session_state:
        st.session_state.surname = ""
    if "num_days" not in st.session_state:
        st.session_state.num_days = 0
    if "first_day" not in st.session_state:
        st.session_state.first_day = 0
    if "changes" not in st.session_state:
        st.session_state.changes = []
    if "show_summary" not in st.session_state:
        st.session_state.show_summary = False


def validate_inputs(year, month, name, surname):
    errors = []

    if not isinstance(year, int):
        errors.append("Rok musi być liczbą całkowitą.")
    if not isinstance(month, int):
        errors.append("Miesiąc musi być liczbą całkowitą.")

    if year < 1000 or year > 9999:
        errors.append("Rok musi mieć 4 cyfry.")
    if month < 1 or month > 12:
        errors.append("Miesiąc musi być w zakresie 1–12.")
    if not name.strip():
        errors.append("Imię nie może być puste.")
    if not surname.strip():
        errors.append("Nazwisko nie może być puste.")

    return errors


def generate_calendar_data(year, month):
    first_day, num_days = calendar.monthrange(year, month)
    return first_day, num_days


def build_changes_string(changes):
    return " ".join(" ".join(code) for code in changes)


def build_filename(name, surname, month, year):
    imie_caps = name.strip().upper()
    nazwisko_caps = surname.strip().upper()
    return f"{nazwisko_caps}_{imie_caps}_{month:02d}_{year}_OD.txt"


def cycle_code(current_code):
    order = ["00", "10", "01", "11"]
    idx = order.index(current_code)
    return order[(idx + 1) % len(order)]


def render_day_cell(day_index):
    code = st.session_state.changes[day_index]
    meta = KODY_ZMIAN[code]
    button_text = f"{day_index + 1}\n{meta['color']} {meta['label']}"

    if st.button(button_text, key=f"day_{day_index}", use_container_width=True):
        st.session_state.changes[day_index] = cycle_code(code)
        st.rerun()


# -----------------------------
# Aplikacja
# -----------------------------
init_session_state()

st.title("Dyspozycyjność")
st.caption("Wybierz rok, miesiąc i oznacz dyspozycyjność dla każdego dnia.")

with st.form("input_form"):
    col1, col2 = st.columns(2)

    with col1:
        year = st.number_input("Wpisz rok", min_value=1000, max_value=9999, step=1, value=st.session_state.year)
        month = st.number_input("Wpisz miesiąc", min_value=1, max_value=12, step=1, value=st.session_state.month)

    with col2:
        name = st.text_input("Wpisz imię", value=st.session_state.name)
        surname = st.text_input("Wpisz nazwisko", value=st.session_state.surname)

    submitted = st.form_submit_button("Generuj kalendarz")

if submitted:
    errors = validate_inputs(year, month, name, surname)

    if errors:
        for err in errors:
            st.error(err)
    else:
        first_day, num_days = generate_calendar_data(year, month)

        st.session_state.year = year
        st.session_state.month = month
        st.session_state.name = name.strip()
        st.session_state.surname = surname.strip()
        st.session_state.first_day = first_day
        st.session_state.num_days = num_days
        st.session_state.changes = ["00"] * num_days
        st.session_state.generated = True
        st.session_state.show_summary = False

if st.session_state.generated:
    month_name = MIESIACE[st.session_state.month - 1]
    st.subheader(f"{month_name} {st.session_state.year}")
    st.write(f"**Pracownik:** {st.session_state.name} {st.session_state.surname}")

    legend_cols = st.columns(4)
    legend_items = [
        ("⚪", "00", "Brak zmian"),
        ("🟢", "10", "1. zmiana"),
        ("🔵", "01", "2. zmiana"),
        ("🔴", "11", "Cały dzień"),
    ]
    for col, (icon, code, label) in zip(legend_cols, legend_items):
        with col:
            st.markdown(f"**{icon} {code}** — {label}")

    st.markdown("---")

    header_cols = st.columns(7)
    for i, day_name in enumerate(DNI_TYGODNIA_SKROCONE):
        header_cols[i].markdown(f"**{day_name}**")

    first_day = st.session_state.first_day
    num_days = st.session_state.num_days

    total_cells = ((first_day + num_days + 6) // 7) * 7

    for week_start in range(0, total_cells, 7):
        cols = st.columns(7)
        for weekday in range(7):
            cell_index = week_start + weekday
            with cols[weekday]:
                day_num = cell_index - first_day
                if 0 <= day_num < num_days:
                    render_day_cell(day_num)
                else:
                    st.write("")

    st.markdown("---")

    col_a, col_b = st.columns([1, 1])

    with col_a:
        if st.button("Podsumuj", use_container_width=True):
            st.session_state.show_summary = True

    with col_b:
        if st.button("Wyczyść zaznaczenia", use_container_width=True):
            st.session_state.changes = ["00"] * st.session_state.num_days
            st.session_state.show_summary = False
            st.rerun()

    if st.session_state.show_summary:
        changes_string = build_changes_string(st.session_state.changes)
        filename = build_filename(
            st.session_state.name,
            st.session_state.surname,
            st.session_state.month,
            st.session_state.year
        )

        st.subheader("Podsumowanie")
        st.text_area("Ciąg zmian", value=changes_string, height=120)

        st.download_button(
            label="Pobierz plik TXT",
            data=changes_string.encode("utf-8"),
            file_name=filename,
            mime="text/plain"
        )