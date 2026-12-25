
def estimate_lookup_feasibility(curve, max_lookup_bits=4):
    width = (curve.order-1).bit_length()

    return {
        "curve": curve.name,
        "register_width": width,
        "lookup_entries": 2**(2*width),
        "lookup_supported": width <= max_lookup_bits,
        "reason": (
            "Within educational lookup limit."
            if width <= max_lookup_bits
            else "Requires scalable reversible arithmetic."
        )
    }
