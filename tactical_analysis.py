def generate_tactical_conclusion(
    m,
    threshold,
    hits,
    saturation
):

    if m < threshold * 0.7:

        return """
        INDIA maintains strong interception dominance.
        Pakistan's missile salvo is effectively contained.
        """

    elif m <= threshold:

        return """
        India remains operationally stable,
        but interceptor stress is increasing.
        """

    elif saturation > 0:

        return """
        WARNING:
        Pakistani missile salvo has saturated
        the defence battery.

        Unengaged missiles are penetrating
        the defensive layer.
        """

    else:

        return """
        Defence system is operating normally.
        """