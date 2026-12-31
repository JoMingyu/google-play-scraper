def nested_lookup(source, indexes):
    try:
        index = indexes[0]
        # Google Play may collapse trailing fields into a dict keyed by index + 1.
        if (
            isinstance(source, list)
            and source
            and isinstance(source[-1], dict)
            and index >= len(source) - 1
        ):
            value = source[-1].get(str(index + 1))
        else:
            value = source[index]

        if len(indexes) == 1:
            return value

        return nested_lookup(value, indexes[1:])
    except TypeError:
        return None
