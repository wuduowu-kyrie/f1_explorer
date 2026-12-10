# Streamlit

import pandas as pd
import plotly.express as px
import streamlit as st

from database.mongo_queries import (
    get_all_races as get_all_mongo_races,
    get_race_by_id,
    get_races_by_driver_id
)

from database.mysql_queries import (
    get_all_drivers,
    get_driver_history,
    get_lap_times
)


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="F1 Performance Explorer",
    page_icon="🏎️",
    layout="wide"
)


# ---------------------------------------------------------
# Cached data-loading functions
# ---------------------------------------------------------

@st.cache_data(ttl=300)
def load_drivers():
    """
    Load the driver list from MySQL.

    Cache expires after 300 seconds.
    """
    return get_all_drivers()


@st.cache_data(ttl=300)
def load_mongo_races():
    """
    Load the race list from MongoDB.

    Cache expires after 300 seconds.
    """
    return get_all_mongo_races()


@st.cache_data(ttl=300)
def load_driver_history(
    driver_id,
    start_season,
    end_season
):
    return get_driver_history(
        driver_id,
        start_season,
        end_season
    )


@st.cache_data(ttl=300)
def load_lap_times(
    race_id,
    driver_ids
):
    # Streamlit cache requires stable argument types.
    driver_ids = list(driver_ids)

    return get_lap_times(
        race_id,
        driver_ids
    )


@st.cache_data(ttl=300)
def load_mongo_race(race_id):
    return get_race_by_id(race_id)


@st.cache_data(ttl=300)
def load_mongo_driver_results(driver_id):
    return get_races_by_driver_id(driver_id)


# ---------------------------------------------------------
# Shared helper functions
# ---------------------------------------------------------

def build_driver_options(drivers):
    """
    Convert the Drivers DataFrame into:

    {
        "Max Verstappen": 1,
        "Lewis Hamilton": 2
    }
    """
    return {
        row["driver_name"]: int(row["driver_id"])
        for _, row in drivers.iterrows()
    }


def build_race_options(races):
    """
    Convert the MongoDB race list into:

    {
        "2025 Round 1: Australian Grand Prix": 1
    }
    """
    return {
        (
            f'{race["season"]} '
            f'Round {race["round_number"]}: '
            f'{race["race_name"]}'
        ): int(race["race_id"])
        for race in races
    }


def display_database_error(database_name, error):
    st.error(
        f"Could not connect to or query {database_name}."
    )

    with st.expander("Technical details"):
        st.code(str(error))


# ---------------------------------------------------------
# Header and navigation
# ---------------------------------------------------------

st.title("🏎️ F1 Race and Driver Performance Explorer")

st.caption(
    "Explore Formula 1 race results, driver history, "
    "lap times, and MongoDB race documents."
)

page = st.sidebar.selectbox(
    "Select Page",
    [
        "Driver History",
        "Lap Time Explorer",
        "MongoDB Race Explorer",
        "MongoDB Driver Search"
    ]
)

st.sidebar.divider()

if st.sidebar.button("Refresh Cached Data"):
    st.cache_data.clear()
    st.sidebar.success("Cached data cleared.")


# ---------------------------------------------------------
# Page 1: Driver History
# ---------------------------------------------------------

if page == "Driver History":
    st.header("Driver History")

    st.write(
        "Select a driver and season range to view "
        "the driver's race results stored in MySQL."
    )

    try:
        drivers = load_drivers()

    except Exception as error:
        display_database_error("MySQL", error)
        st.stop()

    if drivers.empty:
        st.warning(
            "The Drivers table contains no data."
        )
        st.stop()

    driver_options = build_driver_options(drivers)

    left_column, middle_column, right_column = st.columns(3)

    with left_column:
        selected_driver_name = st.selectbox(
            "Driver",
            options=list(driver_options.keys())
        )

    with middle_column:
        start_season = st.number_input(
            "Start Season",
            min_value=2015,
            max_value=2025,
            value=2020,
            step=1
        )

    with right_column:
        end_season = st.number_input(
            "End Season",
            min_value=2015,
            max_value=2025,
            value=2025,
            step=1
        )

    if st.button(
        "Run Driver History Query",
        type="primary"
    ):
        if start_season > end_season:
            st.error(
                "Start season cannot be later than "
                "end season."
            )

        else:
            selected_driver_id = driver_options[
                selected_driver_name
            ]

            try:
                history = load_driver_history(
                    selected_driver_id,
                    int(start_season),
                    int(end_season)
                )

            except Exception as error:
                display_database_error("MySQL", error)
                st.stop()

            if history.empty:
                st.warning(
                    "No race results were found for "
                    "this driver and season range."
                )

            else:
                metric_column_1, metric_column_2, \
                    metric_column_3 = st.columns(3)

                total_races = len(history)

                total_points = pd.to_numeric(
                    history["points"],
                    errors="coerce"
                ).fillna(0).sum()

                finish_count = pd.to_numeric(
                    history["is_finisher"],
                    errors="coerce"
                ).fillna(0).sum()

                with metric_column_1:
                    st.metric(
                        "Races",
                        int(total_races)
                    )

                with metric_column_2:
                    st.metric(
                        "Total Points",
                        f"{float(total_points):.1f}"
                    )

                with metric_column_3:
                    st.metric(
                        "Finishes",
                        int(finish_count)
                    )

                st.subheader("Race Results")

                st.dataframe(
                    history,
                    use_container_width=True,
                    hide_index=True
                )

                chart_data = history.copy()

                chart_data["result_order"] = pd.to_numeric(
                    chart_data["result_order"],
                    errors="coerce"
                )

                chart_data = chart_data.dropna(
                    subset=["result_order"]
                )

                if not chart_data.empty:
                    chart_data["race_label"] = (
                        chart_data["season"].astype(str)
                        + " R"
                        + chart_data[
                            "round_number"
                        ].astype(str)
                    )

                    figure = px.line(
                        chart_data,
                        x="race_label",
                        y="result_order",
                        markers=True,
                        title=(
                            f"Finishing Position: "
                            f"{selected_driver_name}"
                        ),
                        labels={
                            "race_label": "Race",
                            "result_order": (
                                "Finishing Position"
                            )
                        }
                    )

                    figure.update_yaxes(
                        autorange="reversed",
                        dtick=1
                    )

                    st.plotly_chart(
                        figure,
                        use_container_width=True
                    )


# ---------------------------------------------------------
# Page 2: Lap Time Explorer
# ---------------------------------------------------------

elif page == "Lap Time Explorer":
    st.header("Lap Time Explorer")

    st.write(
        "Select a race and one or more drivers to "
        "compare lap times stored in MySQL."
    )

    try:
        drivers = load_drivers()
        mongo_races = load_mongo_races()

    except Exception as error:
        display_database_error(
            "MySQL or MongoDB",
            error
        )
        st.stop()

    if drivers.empty:
        st.warning(
            "The Drivers table contains no data."
        )
        st.stop()

    if not mongo_races:
        st.warning(
            "MongoDB contains no race documents. "
            "Run the MongoDB import script first."
        )
        st.stop()

    driver_options = build_driver_options(drivers)
    race_options = build_race_options(mongo_races)

    selected_race_label = st.selectbox(
        "Race",
        options=list(race_options.keys())
    )

    selected_driver_names = st.multiselect(
        "Drivers",
        options=list(driver_options.keys())
    )

    if st.button(
        "Load Lap Times",
        type="primary"
    ):
        if not selected_driver_names:
            st.warning(
                "Please select at least one driver."
            )

        else:
            selected_race_id = race_options[
                selected_race_label
            ]

            selected_driver_ids = tuple(
                driver_options[driver_name]
                for driver_name
                in selected_driver_names
            )

            try:
                lap_times = load_lap_times(
                    selected_race_id,
                    selected_driver_ids
                )

            except Exception as error:
                display_database_error("MySQL", error)
                st.stop()

            if lap_times.empty:
                st.warning(
                    "No lap-time records were found. "
                    "The selected drivers may not have "
                    "participated in this race."
                )

            else:
                lap_times = lap_times.copy()

                lap_times["lap_time_seconds"] = (
                    pd.to_numeric(
                        lap_times["lap_time_ms"],
                        errors="coerce"
                    ) / 1000
                )

                lap_times = lap_times.dropna(
                    subset=[
                        "lap_number",
                        "lap_time_seconds"
                    ]
                )

                st.subheader("Lap-Time Chart")

                figure = px.line(
                    lap_times,
                    x="lap_number",
                    y="lap_time_seconds",
                    color="driver_name",
                    markers=True,
                    title=selected_race_label,
                    labels={
                        "lap_number": "Lap Number",
                        "lap_time_seconds": (
                            "Lap Time (seconds)"
                        ),
                        "driver_name": "Driver"
                    }
                )

                st.plotly_chart(
                    figure,
                    use_container_width=True
                )

                st.subheader("Lap-Time Records")

                display_columns = [
                    "driver_name",
                    "lap_number",
                    "position",
                    "lap_time_ms",
                    "lap_time_seconds"
                ]

                available_columns = [
                    column
                    for column in display_columns
                    if column in lap_times.columns
                ]

                st.dataframe(
                    lap_times[available_columns],
                    use_container_width=True,
                    hide_index=True
                )


# ---------------------------------------------------------
# Page 3: MongoDB Race Explorer
# ---------------------------------------------------------

elif page == "MongoDB Race Explorer":
    st.header("MongoDB Race Explorer")

    st.write(
        "Retrieve one complete race document from "
        "MongoDB, including its circuit and results."
    )

    try:
        races = load_mongo_races()

    except Exception as error:
        display_database_error("MongoDB", error)
        st.stop()

    if not races:
        st.warning(
            "MongoDB contains no race documents. "
            "Run the following command first:"
        )

        st.code(
            "python -m mongodb.import_to_mongodb",
            language="bash"
        )

        st.stop()

    race_options = build_race_options(races)

    selected_race_label = st.selectbox(
        "Race",
        options=list(race_options.keys())
    )

    if st.button(
        "Get Race Results",
        type="primary"
    ):
        selected_race_id = race_options[
            selected_race_label
        ]

        try:
            race = load_mongo_race(
                selected_race_id
            )

        except Exception as error:
            display_database_error("MongoDB", error)
            st.stop()

        if race is None:
            st.warning("Race document not found.")

        else:
            st.subheader(race["race_name"])

            information_column, circuit_column = (
                st.columns(2)
            )

            with information_column:
                st.markdown("#### Race Information")

                st.write(
                    f'**Season:** {race["season"]}'
                )

                st.write(
                    "**Round:** "
                    f'{race["round_number"]}'
                )

                st.write(
                    "**Date:** "
                    f'{race.get("race_date", "Unknown")}'
                )

            circuit = race.get("circuit", {})

            with circuit_column:
                st.markdown("#### Circuit")

                st.write(
                    "**Name:** "
                    f'{circuit.get("name", "Unknown")}'
                )

                st.write(
                    "**Location:** "
                    f'{circuit.get("locality", "Unknown")}, '
                    f'{circuit.get("country", "Unknown")}'
                )

            results = pd.DataFrame(
                race.get("results", [])
            )

            if results.empty:
                st.warning(
                    "This race document contains "
                    "no result records."
                )

            else:
                st.subheader("Race Results")

                preferred_columns = [
                    "result_order",
                    "driver_name",
                    "constructor_name",
                    "grid_position",
                    "points",
                    "laps_completed",
                    "status_text",
                    "status_category",
                    "is_classified",
                    "is_finisher"
                ]

                available_columns = [
                    column
                    for column in preferred_columns
                    if column in results.columns
                ]

                st.dataframe(
                    results[available_columns],
                    use_container_width=True,
                    hide_index=True
                )


# ---------------------------------------------------------
# Page 4: MongoDB Driver Search
# ---------------------------------------------------------

elif page == "MongoDB Driver Search":
    st.header("MongoDB Driver Search")

    st.write(
        "Find all MongoDB race documents containing "
        "a selected driver."
    )

    try:
        drivers = load_drivers()

    except Exception as error:
        display_database_error("MySQL", error)
        st.stop()

    if drivers.empty:
        st.warning(
            "The Drivers table contains no data."
        )
        st.stop()

    driver_options = build_driver_options(drivers)

    selected_driver_name = st.selectbox(
        "Driver",
        options=list(driver_options.keys())
    )

    if st.button(
        "Search MongoDB",
        type="primary"
    ):
        selected_driver_id = driver_options[
            selected_driver_name
        ]

        try:
            race_results = (
                load_mongo_driver_results(
                    selected_driver_id
                )
            )

        except Exception as error:
            display_database_error("MongoDB", error)
            st.stop()

        if not race_results:
            st.warning(
                "No MongoDB race documents were "
                "found for this driver."
            )

        else:
            rows = []

            for race in race_results:
                driver_result = race.get(
                    "driver_result",
                    {}
                )

                circuit = race.get(
                    "circuit",
                    {}
                )

                rows.append({
                    "season": race.get("season"),
                    "round_number": race.get(
                        "round_number"
                    ),
                    "race_name": race.get(
                        "race_name"
                    ),
                    "race_date": race.get(
                        "race_date"
                    ),
                    "circuit": circuit.get("name"),
                    "constructor": driver_result.get(
                        "constructor_name"
                    ),
                    "grid_position": driver_result.get(
                        "grid_position"
                    ),
                    "result_order": driver_result.get(
                        "result_order"
                    ),
                    "points": driver_result.get(
                        "points"
                    ),
                    "status": driver_result.get(
                        "status_text"
                    )
                })

            result_table = pd.DataFrame(rows)

            metric_column_1, metric_column_2 = (
                st.columns(2)
            )

            with metric_column_1:
                st.metric(
                    "Matching Races",
                    len(result_table)
                )

            with metric_column_2:
                total_points = pd.to_numeric(
                    result_table["points"],
                    errors="coerce"
                ).fillna(0).sum()

                st.metric(
                    "Total Points",
                    f"{float(total_points):.1f}"
                )

            st.subheader(
                f"Race History: {selected_driver_name}"
            )

            st.dataframe(
                result_table,
                use_container_width=True,
                hide_index=True
            )