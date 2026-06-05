# =====================================================
# IMPORTS
# =====================================================

import streamlit as st
import plotly.graph_objects as go
import numpy as np

from deterministic_model import (
    calculate_hits_per_salvo,
    calculate_total_loss,
    calculate_threshold
)

from stochastic_model import monte_carlo_simulation

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="IRON DOME MODELLING SIMULATION",
    layout="wide"
)

# =====================================================
# SESSION STATES
# =====================================================

if "battery_count" not in st.session_state:
    st.session_state.battery_count = 0

if "simulation_started" not in st.session_state:
    st.session_state.simulation_started = False

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>

.main {
    background-color: #0E1117;
}

/* ================================================= */
/* STATUS BOXES */
/* ================================================= */

.alert-box {
    padding: 20px;
    background-color: red;
    color: white;
    font-size: 30px;
    font-weight: bold;
    text-align: center;
    border-radius: 10px;
    animation: blink 1s infinite;
    margin-bottom: 20px;
}

.safe-box {
    padding: 20px;
    background-color: green;
    color: white;
    font-size: 28px;
    font-weight: bold;
    text-align: center;
    border-radius: 10px;
    margin-bottom: 20px;
}

.warning-box {
    padding: 20px;
    background-color: orange;
    color: black;
    font-size: 28px;
    font-weight: bold;
    text-align: center;
    border-radius: 10px;
    margin-bottom: 20px;
}

.metric-card {
    background-color: #1B263B;
    padding: 20px;
    border-radius: 15px;
    margin-bottom: 20px;
}

.metric-title {
    color: #FFD166;
    font-size: 22px;
    font-weight: bold;
}

.metric-explain {
    color: #E0E0E0;
    font-size: 14px;
}

.threshold-box {
    background-color: #132238;
    padding: 20px;
    border-radius: 15px;
    margin-top: 20px;
}

@keyframes blink {
    50% {
        opacity: 0;
    }
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# TITLE
# =====================================================

st.title("IRON DOME MODELLING SIMULATION")

st.markdown("""
Interactive Air Defence Saturation & Battle Management Simulator
""")

# =====================================================
# SIDEBAR CONTROLS
# =====================================================

st.sidebar.header("Simulation Controls")

m = st.sidebar.slider(
    "Missiles Fired in One Attack (m)",
    1,
    100,
    20
)

pm = st.sidebar.slider(
    "Missile Accuracy Probability (pm)",
    0.1,
    1.0,
    0.5
)

pn = st.sidebar.slider(
    "Interception Success Probability (pn)",
    0.1,
    1.0,
    0.8
)

n = st.sidebar.slider(
    "Maximum Missiles Defence Can Intercept (n)",
    1,
    50,
    10
)

A = st.sidebar.slider(
    "Total Missile Stockpile (A)",
    100,
    10000,
    1000
)

v = st.sidebar.slider(
    "Damage Caused by One Successful Missile (v)",
    1,
    100,
    10
)

h = st.sidebar.slider(
    "Defence Hardening Factor (h)",
    1,
    10,
    2
)

# =====================================================
# LIVE THRESHOLD CALCULATION
# =====================================================

live_threshold = calculate_threshold(
    n,
    pm
)

st.sidebar.markdown("---")

st.sidebar.subheader("Live Threshold Analysis")

st.sidebar.success(f"""
Current Threshold = {live_threshold:.2f}
""")

# =====================================================
# RELATION EXPLANATION
# =====================================================

if pm < 0.4:

    st.sidebar.info("""
    Low missile accuracy means enemy missiles
    are less effective.

    Defence can handle larger salvos.

    Threshold becomes HIGH.
    """)

elif pm < 0.7:

    st.sidebar.warning("""
    Medium missile accuracy increases
    operational pressure on defence.

    Threshold gradually reduces.
    """)

else:

    st.sidebar.error("""
    High missile accuracy means enemy missiles
    become highly dangerous.

    Defence saturates much faster.

    Threshold becomes LOW.
    """)

# =====================================================
# START BUTTON
# =====================================================

if st.sidebar.button("START SIMULATION"):

    st.session_state.simulation_started = True

# =====================================================
# WAIT SCREEN
# =====================================================

if not st.session_state.simulation_started:

    st.info("""
    Adjust parameters from the sidebar
    and press START SIMULATION.
    """)

    st.stop()

# =====================================================
# BATTERY SUPPORT
# =====================================================

effective_n = n + (
    st.session_state.battery_count * 10
)

effective_pn = pn

# =====================================================
# MAIN CALCULATIONS
# =====================================================

threshold = calculate_threshold(
    effective_n,
    pm
)

hits, baseline, saturation = calculate_hits_per_salvo(
    m,
    pm,
    effective_pn,
    effective_n
)

loss = calculate_total_loss(
    A,
    m,
    hits,
    v,
    h
)

# =====================================================
# TABS
# =====================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Deterministic Model",
    "Stochastic Model",
    "Learn Concepts",
    "Visual Analytics",
    "Threshold Analysis"
])

# =====================================================
# TAB 1
# =====================================================

with tab1:

    st.header("Deterministic Defence Model")

    # =================================================
    # METRICS
    # =================================================

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(f"""
        <div class="metric-card">

        <div class="metric-title">
        Hits per Salvo = {hits:.2f}
        </div>

        <br>

        <div class="metric-explain">
        Expected missiles penetrating defence
        in one attack wave.
        </div>

        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown(f"""
        <div class="metric-card">

        <div class="metric-title">
        Total Loss = {loss:.2f}
        </div>

        <br>

        <div class="metric-explain">
        Estimated operational damage caused
        by missile penetration.
        </div>

        </div>
        """, unsafe_allow_html=True)

    with col3:

        st.markdown(f"""
        <div class="metric-card">

        <div class="metric-title">
        Saturation Threshold = {threshold:.2f}
        </div>

        <br>

        <div class="metric-explain">
        Maximum attack size manageable before
        defence overload begins.
        </div>

        </div>
        """, unsafe_allow_html=True)

    # =================================================
    # STATUS
    # =================================================

    st.subheader("Operational Status")

    if m < threshold * 0.7:

        st.markdown("""
        <div class="safe-box">
        🟢 DEFENCE SYSTEM STABLE
        </div>
        """, unsafe_allow_html=True)

    elif m < threshold:

        st.markdown("""
        <div class="warning-box">
        🟡 DEFENCE SYSTEM UNDER STRESS
        </div>
        """, unsafe_allow_html=True)

    else:

        st.markdown("""
        <div class="alert-box">
        🚨 DEFENCE SYSTEM SATURATED 🚨
        </div>
        """, unsafe_allow_html=True)

    # =================================================
    # RECOMMENDATIONS
    # =================================================

    st.subheader("Battle Management Recommendations")

    # =================================================
    # UNDER STRESS
    # =================================================

    if m >= threshold * 0.7 and m < threshold:

        st.markdown("""
        <div class="warning-box">
        ⚠ RECOMMENDED ACTION AVAILABLE
        </div>
        """, unsafe_allow_html=True)

        with st.expander("View Tactical Recommendation"):

            battery_selection = st.slider(
                "Select Number of Backup Batteries",
                1,
                5,
                1,
                key="stress_battery_slider"
            )

            projected_n = n + (
                battery_selection * 10
            )

            projected_threshold = calculate_threshold(
                projected_n,
                pm
            )

            st.info(f"""
            Current Defence Capacity:
            {n}

            Projected Defence Capacity:
            {projected_n}

            Current Threshold:
            {threshold:.2f}

            Projected Threshold:
            {projected_threshold:.2f}
            """)

            # =========================================
            # PROJECTED STATUS
            # =========================================

            if m < projected_threshold * 0.7:

                st.markdown("""
                <div class="safe-box">
                🟢 PROJECTED STATUS : STABLE
                </div>
                """, unsafe_allow_html=True)

            elif m < projected_threshold:

                st.markdown("""
                <div class="warning-box">
                🟡 PROJECTED STATUS : UNDER STRESS
                </div>
                """, unsafe_allow_html=True)

            else:

                st.markdown("""
                <div class="alert-box">
                🚨 PROJECTED STATUS : SATURATED
                </div>
                """, unsafe_allow_html=True)

            # =========================================
            # DEPLOY
            # =========================================

            if st.button("Deploy Selected Batteries"):

                st.session_state.battery_count = (
                    battery_selection
                )

                st.success(f"""
                {battery_selection} batteries deployed.
                Defence network updated.
                """)

                st.rerun()

    # =================================================
    # SATURATED
    # =================================================

    elif m >= threshold:

        st.markdown("""
        <div class="alert-box">
        🚨 EMERGENCY RESPONSE REQUIRED 🚨
        </div>
        """, unsafe_allow_html=True)

        with st.expander(
            "View Emergency Tactical Recommendation"
        ):

            battery_selection = st.slider(
                "Select Number of Emergency Batteries",
                1,
                10,
                3,
                key="danger_battery_slider"
            )

            projected_n = n + (
                battery_selection * 10
            )

            projected_threshold = calculate_threshold(
                projected_n,
                pm
            )

            st.info(f"""
            Current Defence Capacity:
            {n}

            Projected Defence Capacity:
            {projected_n}

            Current Threshold:
            {threshold:.2f}

            Projected Threshold:
            {projected_threshold:.2f}
            """)

            # =========================================
            # LIVE STATUS
            # =========================================

            if m < projected_threshold * 0.7:

                st.markdown("""
                <div class="safe-box">
                🟢 PROJECTED STATUS : STABLE
                </div>
                """, unsafe_allow_html=True)

            elif m < projected_threshold:

                st.markdown("""
                <div class="warning-box">
                🟡 PROJECTED STATUS : UNDER STRESS
                </div>
                """, unsafe_allow_html=True)

            else:

                st.markdown("""
                <div class="alert-box">
                🚨 PROJECTED STATUS : STILL SATURATED
                </div>
                """, unsafe_allow_html=True)

            # =========================================
            # DEPLOY
            # =========================================

            if st.button("Deploy Emergency Batteries"):

                st.session_state.battery_count = (
                    battery_selection
                )

                st.success(f"""
                {battery_selection} emergency batteries
                deployed successfully.
                """)

                st.rerun()

    # =================================================
    # CURRENT NETWORK
    # =================================================

    st.subheader("Current Defence Network")

    if st.session_state.battery_count > 0:

        st.success(f"""
        Active Backup Batteries:
        {st.session_state.battery_count}

        Total Defence Capacity:
        {effective_n}
        """)

    else:

        st.info("""
        No backup batteries currently deployed.
        """)

    # =================================================
    # LEAKAGE
    # =================================================

    st.subheader("Leakage Analysis")

    st.info(f"""
    Baseline Leakage = {baseline:.2f}

    Leakage caused by imperfect interception.
    """)

    st.info(f"""
    Saturation Leakage = {saturation:.2f}

    Additional leakage caused by defence overload.
    """)

# =====================================================
# TAB 2
# =====================================================

with tab2:

    st.header("Stochastic Defence Model")

    result = monte_carlo_simulation(
        m,
        pm,
        effective_pn,
        effective_n,
        A,
        v,
        h
    )

# =================================================
# STOCHASTIC RESULTS
# =================================================

hits_distribution = result["hits_distribution"]

# Convert Hits → Damage
damage_distribution = [
    x * v for x in hits_distribution
]

# Key Damage Metrics
avg_damage = np.mean(damage_distribution)

best_damage = np.min(damage_distribution)

worst_damage = np.max(damage_distribution)

# =================================================
# DAMAGE COMPARISON GRAPH
# =================================================

categories = [
    "Best Case",
    "Average",
    "Worst Case"
]

values = [
    best_damage,
    avg_damage,
    worst_damage
]

fig = go.Figure()

fig.add_trace(

    go.Bar(

        x=categories,
        y=values,

        text=[
            f"{x:.1f}"
            for x in values
        ],

        textposition='outside'

    )

)

fig.update_layout(

    title="Operational Damage Assessment",

    xaxis_title="Scenario",

    yaxis_title="Expected Damage",

    template="plotly_dark",

    height=650,

    showlegend=False

)

st.plotly_chart(
    fig,
    use_container_width=True
)

# =================================================
# INTERPRETATION
# =================================================

st.info(f"""
Operational Interpretation:

• Best Case Damage  = {best_damage:.2f}

• Average Damage = {avg_damage:.2f}

• Worst Case Damage = {worst_damage:.2f}

The deterministic model provides a single estimate,
whereas the stochastic model shows the range of
possible operational outcomes under battlefield
uncertainty.
""")

# =====================================================
# TAB 3
# =====================================================

with tab3:
    st.header("Learn Missile Defence Concepts")

    concepts = {

        "Hits per Salvo": {
            "formula": r"""
            \text{Hits/salvo}
            =
            mp_m(1-p_n)
            +
            \left[
            mp_mp_n
            -
            np_n
            \right]^+
            """,

            "explanation": """
Expected number of missiles penetrating the defence.

The first term represents baseline leakage due to interceptor failures.

The second term represents saturation leakage caused by defence overload.
""",
            "variables": """
m      = Missiles fired in a salvo

p_m    = Missile accuracy fraction

p_n    = Interception success probability

n      = Maximum interception attempts

[x]^+  = max(x,0)
""",
            "operational": """
Measures how many missiles successfully
penetrate the defensive screen and strike
defended assets.
"""
        },

        "Total Loss": {
            "formula": r"""
Loss
=
\frac{A}{m}
\cdot
Hits/salvo
\cdot
\frac{v}{h}
""",
            "explanation": """
Aggregate operational damage caused by
missile penetration.
""",
            "variables": """
A     = Attacker stockpile

m     = Missiles per salvo

v     = Damage per successful hit

h     = Civil defence hardening factor
""",
            "operational": """
Higher hardening reduces damage.

Higher penetration increases loss.
"""
        },
        "Stochastic Damage Model": {

    "formula": r"""
Damage_i
=
Hits_i \times v
""",

    "explanation": """
The stochastic model performs thousands of simulated
engagements. Each simulation generates a different
number of successful missile penetrations due to
battlefield uncertainty.

For each simulation:

Damage = Successful Hits × Damage per Missile

The collection of all simulations forms a damage
distribution from which Best Case, Average and
Worst Case outcomes are obtained.
""",

    "variables": """
Hits_i   = Successful missile hits in simulation i

v        = Damage caused by one successful missile

Damage_i = Damage observed in simulation i

N        = Total Monte Carlo simulations
""",

    "operational": """
Best Case Damage   = Minimum damage observed

Average Damage     = Mean damage across all simulations

Worst Case Damage  = Maximum damage observed

This allows planners to evaluate battlefield risk
instead of relying on a single deterministic outcome.
"""
        },

        "Saturation Threshold": {
            "formula": r"""
m^{*}
=
\frac{n}{p_m}
""",
            "explanation": """
Critical threshold where incoming accurate
threats equal defender engagement capacity.
""",
            "variables": """
m*    = Saturation threshold

n     = Interceptor capacity

p_m   = Missile accuracy fraction
""",
            "operational": """
If m < m*

Small Salvo Regime

If m > m*

Large Salvo Regime

Battery saturation begins.
"""
        },

        "Baseline Leakage":
        "Leakage caused by imperfect interception probability.",

        "Saturation Leakage":
        "Leakage caused by defence overload.",

        "Decision Rule": {
            "formula": r"""
P(hit\ D)
\cdot
V_{damage}
>
C_{interceptor}
""",
            "explanation": """
Cost-benefit rule used by the
Battle Management System.
""",
            "variables": """
P(hit D)      = Probability of Impact

V_damage      = Expected Damage Value

C_interceptor = Cost of Interception
""",
            "operational": """
Engage only when expected damage exceeds
the interceptor expenditure.
"""
        }


    }

    selected = st.selectbox(
        "Choose a Concept",
        list(concepts.keys())
    )

    item = concepts[selected]

    st.subheader(selected)

    st.markdown("### Mathematical Formula")
    st.latex(item["formula"])

    st.markdown("### Explanation")
    st.info(item["explanation"])

    st.markdown("### Variables")
    st.code(item["variables"])

    st.markdown("### Operational Significance")
    st.success(item["operational"])

    if selected == "Stochastic Damage Model":
        st.markdown("### Calculation Flow")

    st.latex(r'''
Hits_i
\rightarrow
Damage_i = Hits_i \times v
''')

    st.latex(r'''
Average\ Damage
=
\frac{1}{N}
\sum_{i=1}^{N}
Damage_i
''')

    st.latex(r'''
Best\ Case
=
\min(Damage_i)
''')

    st.latex(r'''
Worst\ Case
=
\max(Damage_i)
''')

    st.info(f"""
Current Simulation Results

Best Case Damage  = {best_damage:.2f}

Average Damage    = {avg_damage:.2f}

Worst Case Damage = {worst_damage:.2f}
""")

with tab4:

    st.header("Interactive Defence Saturation Analysis")

    # =================================================
    # GENERATE CURVE
    # =================================================

    m_values = np.arange(1, 101)

    hits_values = []

    for missile in m_values:

        h_temp, _, _ = calculate_hits_per_salvo(
            missile,
            pm,
            effective_pn,
            effective_n
        )

        hits_values.append(h_temp)

    # =================================================
    # CURRENT ATTACK
    # =================================================

    current_hits = hits

    # =================================================
    # PLOTLY FIGURE
    # =================================================

    fig2 = go.Figure()

    # =================================================
    # MAIN CURVE
    # =================================================

    fig2.add_trace(go.Scatter(

        x=m_values,
        y=hits_values,

        mode='lines+markers',

        line=dict(
            width=5,
            color='cyan'
        ),

        name="Defence Behaviour",

        hovertemplate=
        '<b>Missiles Fired:</b> %{x}<br>' +
        '<b>Successful Missile Hits:</b> %{y:.2f}<extra></extra>'

    ))

    # =================================================
    # SAFE REGION
    # =================================================

    fig2.add_vrect(

        x0=0,
        x1=threshold,

        fillcolor="green",
        opacity=0.12,

        line_width=0

    )

    # =================================================
    # SATURATED REGION
    # =================================================

    fig2.add_vrect(

        x0=threshold,
        x1=100,

        fillcolor="red",
        opacity=0.12,

        line_width=0

    )

    # =================================================
    # THRESHOLD LINE
    # =================================================

    fig2.add_vline(

        x=threshold,

        line_dash="dash",
        line_width=4,
        line_color="yellow",

        annotation_text="SATURATION THRESHOLD",
        annotation_position="top"

    )

    # =================================================
    # CURRENT ATTACK MARKER
    # =================================================

    fig2.add_trace(go.Scatter(

        x=[m],
        y=[current_hits],

        mode='markers+text',

        marker=dict(
            size=18,
            color='orange'
        ),

        text=["CURRENT ATTACK"],

        textposition="top center",

        name="Current Attack",

        hovertemplate=
        '<b>Current Attack:</b><br>' +
        'Missiles Fired = %{x}<br>' +
        'Expected Hits = %{y:.2f}<extra></extra>'

    ))

    # =================================================
    # GRAPH LAYOUT
    # =================================================

    fig2.update_layout(

        title="Missile Saturation Visualization",

        xaxis_title="Missiles Fired per Attack (m)",

        yaxis_title="Successful Missile Hits",

        template="plotly_dark",

        height=750,

        font=dict(
            size=15
        )
    )

    # =================================================
    # SHOW GRAPH
    # =================================================

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

    # =================================================
    # LIVE STATUS BELOW GRAPH
    # =================================================

    if m < threshold * 0.7:

        st.markdown("""
        <div class="safe-box">
        🟢 CURRENT ATTACK IS BELOW SATURATION
        </div>
        """, unsafe_allow_html=True)

    elif m < threshold:

        st.markdown("""
        <div class="warning-box">
        🟡 CURRENT ATTACK IS APPROACHING SATURATION
        </div>
        """, unsafe_allow_html=True)

    else:

        st.markdown("""
        <div class="alert-box">
        🚨 DEFENCE SYSTEM HAS ENTERED SATURATION
        </div>
        """, unsafe_allow_html=True)

    # =================================================
    # GRAPH EXPLANATION
    # =================================================

    st.info(f"""
    HOW TO READ THIS GRAPH:

    • GREEN REGION:
      Defence comfortably handles attacks.

    • YELLOW DASHED LINE:
      Saturation Threshold = {threshold:.2f}

    • RED REGION:
      Defence overload begins here.

    • ORANGE MARKER:
      Current selected attack scenario.

    • Current Attack Size (m):
      {m}

    • Current Expected Missile Hits:
      {current_hits:.2f}
    """)
# =====================================================
# TAB 5
# =====================================================

with tab5:

    st.header("Threshold Analysis")

    st.markdown(f"""
    <div class="threshold-box">

    Threshold Formula:

    threshold = n / pm

    <br><br>

    Current Calculation:

    threshold = {effective_n} / {pm}

    <br><br>

    Calculated Threshold:

    = {threshold:.2f}

    </div>
    """, unsafe_allow_html=True)

    pm_values = np.linspace(0.1, 1.0, 50)

    threshold_values = []

    for p in pm_values:

        threshold_values.append(
            calculate_threshold(
                effective_n,
                p
            )
        )

    fig3 = go.Figure()

    fig3.add_trace(go.Scatter(
        x=pm_values,
        y=threshold_values,
        mode='lines+markers',
        line=dict(width=5, color='orange')
    ))

    fig3.update_layout(
        title="Relation Between Missile Accuracy and Threshold",
        xaxis_title="Missile Accuracy Probability (pm)",
        yaxis_title="Threshold",
        template="plotly_dark",
        height=650
    )

    st.plotly_chart(fig3, use_container_width=True)
