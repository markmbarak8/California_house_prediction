import streamlit as st

from output_ import get_price

# Approximate geographic bounds of California (degrees)
CA_LAT_MIN, CA_LAT_MAX = 32.5, 42.0
CA_LON_MIN, CA_LON_MAX = -124.5, -114.1

FIELD_LABELS = {
    "med_inc": "Median Income in block",
    "house_age": "Age of House",
    "ave_rooms": "Number of rooms",
    "ave_bedrms": "Number of bedrooms",
    "population": "Population (in block)",
    "ave_occup": "Average number of occupations in houses in block",
    "latitude": "Latitude",
    "longitude": "Longitude",
}


class EmptyFieldError(Exception):
    pass


class CaliforniaLocationError(Exception):
    pass


def _init_session_state():
    for key in FIELD_LABELS:
        if key not in st.session_state:
            st.session_state[key] = ""
    if "coord_error" not in st.session_state:
        st.session_state.coord_error = False

    if st.session_state.get("clear_coords"):
        st.session_state.latitude = ""
        st.session_state.longitude = ""
        st.session_state.clear_coords = False


def _parse_required_float(raw_value: str, field_name: str) -> float:
    text = (raw_value or "").strip()
    if text == "":
        raise EmptyFieldError(f"Please fill in '{field_name}'. All fields are required.")
    try:
        return float(text)
    except ValueError as exc:
        raise EmptyFieldError(
            f"'{field_name}' must be a valid number. Please refill this field."
        ) from exc


def _in_california(latitude: float, longitude: float) -> bool:
    return (
        CA_LAT_MIN <= latitude <= CA_LAT_MAX
        and CA_LON_MIN <= longitude <= CA_LON_MAX
    )


def main():
    st.set_page_config(page_title="California House Price Estimate", layout="centered")
    _init_session_state()

    st.title("California House Price Estimate")
    st.write(
        "Enter details about a house in California. The app returns an estimated price "
        "using the trained regression model."
    )

    if st.session_state.coord_error:
        st.error(
            "Latitude and Longitude must correspond to a location in California. "
            "Those fields have been cleared. Please refill Latitude and Longitude."
        )

    with st.form("house_form"):
        st.text_input("Median Income in block", key="med_inc")
        st.text_input("Age of House", key="house_age")
        st.text_input("Number of rooms", key="ave_rooms")
        st.text_input("Number of bedrooms", key="ave_bedrms")
        st.text_input("Population (in block)", key="population")
        st.text_input(
            "Average number of occupations in houses in your block",
            key="ave_occup",
        )
        st.text_input("Latitude", key="latitude")
        st.text_input("Longitude", key="longitude")
        submitted = st.form_submit_button("Estimate price")

    if not submitted:
        return

    try:
        values = {
            key: _parse_required_float(st.session_state[key], label)
            for key, label in FIELD_LABELS.items()
        }

        if not _in_california(values["latitude"], values["longitude"]):
            raise CaliforniaLocationError(
                "Please only enter houses in California. "
                "Latitude and Longitude have been cleared; refill them with California coordinates."
            )

        price = get_price(
            values["med_inc"],
            values["house_age"],
            values["ave_rooms"],
            values["ave_bedrms"],
            values["population"],
            values["ave_occup"],
            values["latitude"],
            values["longitude"],
        )
    except EmptyFieldError as exc:
        st.session_state.coord_error = False
        st.error(str(exc))
        return
    except CaliforniaLocationError as exc:
        st.session_state.coord_error = True
        st.session_state.clear_coords = True
        st.error(str(exc))
        st.rerun()
        return
    except Exception as exc:
        st.session_state.coord_error = False
        st.error(f"Could not estimate the price: {exc}")
        return

    st.session_state.coord_error = False
    st.success(f"Estimated house price: ${price:,.2f}")


if __name__ == "__main__":
    main()
